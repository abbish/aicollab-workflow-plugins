"""工作项 work.json 的读取与判断，钩子与命令共用。

只看枚举字段、条目位置、提交号、文件时间与 git，不判断内容写得好不好。
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

SKILLS = Path(__file__).resolve().parents[1] / "skills"
ENTRY = "discuss-design-or-build-software-features-and-systems"
SCHEMA = json.loads((SKILLS / ENTRY / "references/work.schema.json").read_text())
RECORDS = (".agents/work", "docs/work")
STEPS = {
    "research": "flow-research",
    "business": "arch-business",
    "scope": ENTRY,
    "application": "arch-application",
    "data": "arch-data",
    "technology": "arch-technology",
    "ui": "arch-ui",
    "plan": "flow-plan",
    "build": "flow-implement",
    "verify": "qa-verify",
    "ship": "flow-ship",
}
DESIGN = ("business", "scope", "application", "data", "technology", "ui", "plan")
DELIVER = ("build", "verify", "ship")
REQUIRED = {"inquiry": ("research",), "change": DELIVER}  # 其余档位是 DESIGN 加 DELIVER。
CODE = re.compile(
    r"\.(c|cc|cpp|cs|css|dart|go|h|html|java|js|jsx|kt|mjs|php|proto|py|rb|rs|scala|sh|sql"
    r"|svelte|swift|ts|tsx|vue)$"
)
GENERATED = {".git", ".venv", "venv", "node_modules", "vendor", "dist", "build", "target"}
GENERATED |= {".next", "__pycache__", "scratch"}
MERGING = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")


def run(root: Path, *command: str) -> str:
    # 固定的本地只读命令，不经 shell。
    return subprocess.run(  # noqa: S603
        command, cwd=root, check=True, capture_output=True, text=True
    ).stdout


def is_repo(root: Path) -> bool:
    # Codex 沙箱会在可写目录里短暂留下空的 .git 目录，不算仓库；worktree 里它是文件。
    return (root / ".git").is_file() or (root / ".git/HEAD").exists()


def git(root: Path, *args: str) -> str | None:
    """没有 git、没有提交或找不到对象时是 None。"""
    try:
        # quotepath 关掉，中文路径才原样输出，不变成带引号的转义。
        return run(root, "git", "-c", "core.quotepath=off", *args) if is_repo(root) else None
    except subprocess.CalledProcessError:
        return None


def project_root(cwd: Path) -> Path:
    return next((path for path in (cwd, *cwd.parents) if is_repo(path)), cwd)


def is_code(path: Path) -> bool:
    # 简化：只认常见的源码后缀，配置文件不算；漏掉的由评审看。
    own = path.parts[0] != "docs" and GENERATED.isdisjoint(path.parts)
    return own and bool(CODE.search(path.name))


def changed(root: Path, since: Path | None = None) -> dict[Path, float]:
    """还没提交的代码与文档（给了 since 时只要它之后改过的）→ 修改时间。"""
    if is_repo(root):
        # 切换分支、拉取与合并带来的文件不在 git status 里；合并没完成时
        # 别人的文件也算未提交，不收集。
        state = Path(run(root, "git", "rev-parse", "--absolute-git-dir").strip())
        if any((state / name).exists() for name in MERGING):
            return {}
        listed = run(root, "git", "status", "--porcelain", "-z", "-uall", "--no-renames")
        names = [entry[3:] for entry in listed.split("\0") if entry]
    else:
        find = ("find", ".", "-name", "node_modules", "-prune", "-o", "-type", "f")
        names = run(root, *find, "-newer", str(since or root), "-print").splitlines()
    start, found = since.stat().st_mtime if since else 0.0, {}
    for path in map(Path, names):
        kept = is_code(path) or path.suffix == ".md" or path.name == "work.json"
        if kept and GENERATED.isdisjoint(path.parts) and (root / path).is_file():
            time = (root / path).stat().st_mtime
            if time > start:
                found[path] = time
    return found


def listed(value: object) -> list[Any]:
    return value if isinstance(value, list) else []


class Work:
    """一个工作项；字段写错时按没有处理，由 problems 指出。"""

    def __init__(self, root: Path, folder: Path) -> None:
        self.root, self.folder, self.name = root, folder, folder.name
        self.file = folder / "work.json"
        self.error = ""
        try:
            data = json.loads(self.file.read_text())
        except ValueError as error:
            data, self.error = {}, f"不是合法的 JSON：{error}"
        self.data: dict[str, Any] = data if isinstance(data, dict) else {}
        self.status = "active" if self.error else self.data.get("status")

    def rows(self, field: str) -> list[dict[str, Any]]:
        return [row for row in listed(self.data.get(field)) if isinstance(row, dict)]

    def stages(self) -> dict[str, dict[str, Any]]:
        """必须列出的步骤加上写了的；没列等于 todo。"""
        tier = self.data.get("tier")
        needed = REQUIRED.get(tier, (*DESIGN, *DELIVER)) if isinstance(tier, str) else ()
        written = {str(row.get("name")): row for row in self.rows("stages")}
        return {**{name: {"state": "todo"} for name in needed}, **written}

    def unwritten(self) -> dict[str, str]:
        """写代码之前该有、现在还没有的步骤 → 情况。"""
        found = {}
        for name in DESIGN if self.data.get("tier") in ("feature", "critical") else ():
            stage = self.stages()[name]
            out = [str(path) for path in listed(stage.get("out"))]
            places = (self.root, self.folder)
            lost = [path for path in out if not any((p / path).exists() for p in places)]
            if name == "scope" and stage.get("state") in ("todo", "doing"):
                found[name] = "用户还没定这次做到哪，先问他，答了再写代码"
            elif stage.get("state") == "todo":
                found[name] = "还没做"
            elif stage.get("state") == "done" and lost:
                found[name] = "写了 done，但 out 里的文件不存在"
        return found

    def problems(self) -> list[str]:
        if self.error:
            return [self.error]
        found = violations(self.data, SCHEMA, "")
        if self.data.get("id") not in (None, self.name):
            found.append(f"id：应与目录名相同，是 {self.name}")
        return list(dict.fromkeys(found))

    def unfinished(self) -> list[str]:
        """与「结束前」对应的几种情况；结构不对时先改结构。"""
        if wrong := self.problems():
            return [f"work.json 不合结构：{problem}" for problem in wrong]
        found = []
        if self.stages().get("ship", {}).get("state") in ("doing", "done"):
            found = self.expired() + self.loose_changes()
        if self.rows("merges"):
            found += [
                f"已经合入，但验收「{row['what']}」没有写提交号：补上验证时的提交，说不清就重跑"
                for row in self.rows("acceptance")
                if row["result"] == "pass" and "commit" not in row
            ]
        if self.status == "done":
            left = [f"步骤 {n} 是 {s['state']}" for n, s in self.stages().items()]
            left += [f"验收「{row['what']}」是 {row['result']}" for row in self.rows("acceptance")]
            left += [f"批次「{row['what']}」是 {row['state']}" for row in self.rows("batches")]
            left = [item for item in left if item.endswith((" todo", " doing", " fail"))]
            left += [f"问题「{row['ask']}」还没有回答" for row in self.rows("questions")]
            left += [f"now.next 还有「{item}」" for item in self.data["now"]["next"]]
            found += [f"status 是 done，但{item}" for item in left]
        return found

    def expired(self) -> list[str]:
        if not is_repo(self.root):
            return []
        dirty = any(map(is_code, changed(self.root)))
        found = []
        for row in self.rows("acceptance"):
            commit = row.get("commit")
            if row["result"] != "pass" or not commit:
                continue
            # 只看这条分支自己的提交：合并主分支带来的别人的改动不算。
            log = ("log", "--first-parent", "--no-merges", "--format=", "--name-only")
            later = git(self.root, *log, f"{commit}..HEAD")
            if later is None:
                found.append(f"验收「{row['what']}」的提交 {commit} 在仓库里找不到")
                continue
            if dirty or any(is_code(Path(name)) for name in later.splitlines() if name):
                found.append(f"验收「{row['what']}」在 {commit} 通过之后又改过代码")
        return found

    def loose_changes(self) -> list[str]:
        covered = {at for row in self.rows("acceptance") for at in row.get("covers", [])}
        found = []
        for row in self.rows("changes"):
            at, state = row["at"], row["state"]
            if state == "removed":
                if located(self.root, at):
                    found.append(f"改动 {at}：写了 removed，文档里还在")
                continue
            why = {"planned": "还没写进文档", "written": "文档写了、代码没做"}.get(state, "")
            if state == "built" and not located(self.root, at):
                why = "在 docs/ 对应的文档里找不到"
            whys = [why, "" if at in covered else "没有一条验收的 covers 指到它"]
            if state != "later" and any(whys):
                found.append(f"改动 {at}：{'；'.join(filter(None, whys))}")
        return found


def located(root: Path, at: str) -> bool:
    """at 形如 business/orders R3 或 application/modules「依赖」。"""
    view, name, number, title = re.fullmatch(  # type: ignore[union-attr]
        r"(\w+)/([\w-]+)(?: (R\w+)|「(.+)」)", at
    ).groups()
    line = rf"\|\s*{number}\s*\|" if number else rf"#+\s*{re.escape(title)}\s*$"
    pages = (root / "docs").glob(f"**/{view}/{name}.md")
    return any(re.search(f"^{line}", page.read_text(), re.MULTILINE) for page in pages)


def records(root: Path) -> tuple[list[Work], set[str]]:
    """（全部 work.json，只有旧格式 brief.md 的目录名）。"""
    folders = {path.parent for base in RECORDS for path in (root / base).glob("*/work.json")}
    briefs = {path.parent for base in RECORDS for path in (root / base).glob("*/brief.md")}
    return [Work(root, path) for path in sorted(folders)], {p.name for p in briefs - folders}


def current(root: Path, touched: set[str]) -> Work | None:
    """分支名里有一段就是它的 id，其次本次会话写过的，再次主分支上唯一进行中的；对不上就不猜。"""
    works, old = records(root)
    branch = (git(root, "branch", "--show-current") or "").strip()
    for names in ({*branch.split("/")}, touched):
        group = [work for work in works if work.name in names]
        group = [work for work in group if work.status == "active"] or group
        if group or names & old:
            return group[0] if len(group) == 1 else None
    active = [work for work in works if work.status == "active"]
    return active[0] if branch in {"", "main", "master"} and len(active) == 1 else None


def resume(work: Work) -> str:
    """接手时要知道的，纯文本。"""
    data, now = work.data, work.data.get("now")
    now = now if isinstance(now, dict) else {}
    doing = [n for n, s in work.stages().items() if s.get("state") == "doing"]
    parts: dict[str, list[Any]] = {
        "目标": [data["goal"]] if data.get("goal") else [],
        "正在做": [f"{name}（{STEPS.get(name, name)}）" for name in doing],
        "没通过的验收": [
            f"{r.get('what')}：{r.get('result')}{'，' + str(r['how']) if r.get('how') else ''}"
            for r in work.rows("acceptance")
            if r.get("result") != "pass"
        ],
        "等用户回答": [r.get("ask") for r in work.rows("questions")],
        "要知道的": listed(data.get("facts")),
        "接下来": listed(now.get("next")),
        "在等": [now["waiting"]] if now.get("waiting") else [],
    }
    name = work.error or data.get("title", "没有标题")
    lines = [f"工作项 {work.file.relative_to(work.root)}（{name}）"]
    for title, items in parts.items():
        if items:
            lines += [f"{title}：", *(f"- {item}" for item in items)]
    return "\n".join(lines)


def violations(value: object, schema: dict[str, Any], at: str) -> list[str]:
    """按 schema 列出不合处；只实现 work.schema.json 用到的关键字。"""
    if "$ref" in schema:
        schema = {**SCHEMA["$defs"][schema["$ref"].rsplit("/", 1)[-1]], **schema}
    where = at or "最外层"
    types = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
    if "type" in schema and type(value) is not types[schema["type"]]:
        return [f"{where}：应是 {schema['type']}"]
    allowed = schema.get("enum", [schema["const"]] if "const" in schema else [value])
    found = []
    if not any(value == item and type(value) is type(item) for item in allowed):
        found = [f"{where}：应是 {'、'.join(map(str, allowed))}，现在是 {value!r}"]
    if isinstance(value, str):
        found += _text(value, schema, where)
    if isinstance(value, list):
        low, high = schema.get("minItems", 0), schema.get("maxItems", len(value))
        if not low <= len(value) <= high:
            most = schema.get("maxItems", "多")
            found.append(f"{where}：要有 {low} 至 {most} 项，现在有 {len(value)} 项")
        for index, item in enumerate(value):
            found += violations(item, schema.get("items", {}), f"{at}[{index}]")
    if isinstance(value, dict):
        found += _object(value, schema, at)
    return found + _combined(value, schema, at)


def _text(value: str, schema: dict[str, Any], where: str) -> list[str]:
    pattern = r"^\d{4}-\d{2}-\d{2}$" if schema.get("format") == "date" else schema.get("pattern")
    if len(value) < schema.get("minLength", 0):
        return [f"{where}：不能为空"]
    if pattern and not re.search(pattern, value):
        return [f"{where}：{value!r} 写法不对，应是 {schema.get('description', pattern)}"]
    return []


def _object(value: dict[str, Any], schema: dict[str, Any], at: str) -> list[str]:
    where, known = at or "最外层", schema.get("properties", {})
    needed = [*schema.get("required", [])]
    for key, extra in schema.get("dependentRequired", {}).items():
        needed += extra if key in value else []
    found = [f"{where}：缺 {key}" for key in needed if key not in value]
    for key, item in value.items():
        if key in known:
            found += violations(item, known[key], f"{at}.{key}".lstrip("."))
        elif schema.get("additionalProperties") is False:
            found.append(f"{where}：没有 {key} 这个字段，可用的是 {'、'.join(known)}")
    return found


def _combined(value: object, schema: dict[str, Any], at: str) -> list[str]:
    parts = [*schema.get("allOf", [])]
    if "if" in schema:
        branch = "else" if violations(value, schema["if"], at) else "then"
        parts.append(schema.get(branch, {}))
    found = [item for part in parts for item in violations(value, part, at)]
    options = [violations(value, part, at) for part in schema.get("anyOf", [])]
    if options and [] not in options:
        found.append(" 或 ".join(option[0] for option in options))
    return found
