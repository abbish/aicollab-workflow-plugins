#!/usr/bin/env python3
"""六个命令，在项目目录里运行；id 省略时用当前工作项。

check [id]   work.json 不合结构处，与结束前要处理的几件事；有就以 1 退出
resume [id]  接手时要知道的
pr [id]      PR 描述
record [id]  一页工作记录；工作项已完成或放弃时同时写进 record.md
show <域>    一屏看一个业务域：规则、验收标注、代定、待确认、缺口
audit <起> <止> [--json]  这段日期里全部工作项的经过与异常；--json 是完整数据
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, Any

sys.dont_write_bytecode = True  # 不往安装目录写缓存：客户端按插件内容认信任。

from workitem import (  # noqa: E402
    RECORDS,
    STEPS,
    Work,
    current,
    git,
    is_repo,
    listed,
    project_root,
    records,
    resume,
)

if sys.version_info >= (3, 11):  # noqa: UP036  插件支持 3.9；之前的版本读不了功能地图。
    import tomllib

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    Change = tuple[str, str, dict[str, Any], dict[str, Any]]

RESULTS = {"pass": "通过", "fail": "没通过", "unverified": "没有完全验证", "todo": "还没验"}
STATES = {
    "planned": "还没写",
    "written": "未同步：代码没做",
    "built": "已同步",
    "removed": "已删除",
    "later": "这次不做",
}
KINDS = {"not_done": "没做", "unverified": "未验证", "risk": "风险"}
STATUSES = {"active": "进行中", "paused": "暂停", "done": "已完成", "dropped": "已放弃"}
VERDICTS = {"pass": "通过", "changes": "要求修改", "to_human": "转人工"}
REVIEWED = {"plan": "计划", "code": "代码", "acceptance": "独立验收"}
FEATURES = "docs/architecture/feature-map.toml"
SHOWN = 10
WIDTH = 90  # 一屏里一条最多这么长，全文在文档里。
MERGED = {"reviewed": "评审后合入", "user_confirmed": "用户确认后合入", "direct": "直接提交"}


def table(head: str, rows: Iterable[tuple[object, ...]]) -> str:
    names = head.split("、")
    lines = [names, ["---"] * len(names), *rows]
    cells = ([str(c or "").replace("|", "\\|").replace("\n", " ") for c in line] for line in lines)
    return "\n".join(f"| {' | '.join(line)} |" for line in cells)


def section(title: str, body: str, empty: str = "") -> str:
    return f"\n## {title}\n\n{body or empty}\n" if body or empty else ""


def bullets(items: Iterable[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def evidence(row: dict[str, Any]) -> str:
    return str(row.get("how", "")) + (f"（{row['commit']}）" if row.get("commit") else "")


def gaps(work: Work) -> str:
    left = [f"{KINDS[row['kind']]}：{row['what']}" for row in work.rows("gaps")]
    made = {n: s for n, s in work.stages().items() if n in ("business", "ui")}
    unconfirmed = [
        n for n, s in made.items() if s["state"] == "done" and s.get("user") != "confirmed"
    ]
    left += [f"没有用户确认：{'、'.join(unconfirmed)}"] if unconfirmed else []
    scope = work.stages().get("scope", {"state": "done", "user": "confirmed"})
    if scope["state"] == "skipped":
        left.append(f"没有让用户定这次做到哪：{scope['why']}")
    elif scope.get("user") != "confirmed":
        left.append("这次做到哪还没有经用户同意")
    return bullets([*left, *map(excluded, work.data.get("not_doing", []))])


def excluded(item: str | dict[str, Any]) -> str:
    if isinstance(item, str):
        return f"不做：{item}（没有记录是谁定的）"
    return f"不做：{item['what']}（用户：「{item['said']}」）"


def pr(work: Work) -> str:
    data, trial = work.data, work.data.get("try")
    steps = trial and f"从 {trial['open']} 打开" + (f"，用 {trial['as']}" if "as" in trial else "")
    chosen = [
        f"{row['what']}。{row['why']}；另一种：{row['instead']}"
        for row in work.rows("decisions")
        if row["by"] == "agent"
    ]
    changes = [(r.get("what"), r["at"], STATES[r["state"]]) for r in work.rows("changes")]
    checks = [(r["what"], RESULTS[r["result"]], evidence(r)) for r in work.rows("acceptance")]
    return (
        section("工作项", f"{work.name} · {data['tier']}").lstrip()
        + section("改了什么", data["goal"])
        + section("可以试了", f"{steps}：\n\n{bullets(trial['steps'])}" if trial else "")
        + section("代定清单", bullets(chosen), "无")
        + section("设计影响", table("改动、对应文档、结论", changes) if changes else "")
        + section("验证", table("验收、结果、凭什么", checks))
        + section("没做的、未验证的与风险", gaps(work), "无")
    )


def record(work: Work) -> str:
    data = work.data
    story = [
        (time, "；".join(found), who)
        for time, found, who in history(versions(work.root, work.file))
    ]
    decided = [
        (
            row["what"],
            "用户" if row["by"] == "user" else "AI 代定",
            f"「{row['said']}」" if "said" in row else row.get("why"),
            row.get("instead"),
        )
        for row in work.rows("decisions")
    ]
    allowed = [
        f"{r['what']}。批准：「{r['said']}」（{r['date']}，{r['ref']}）；恢复办法：{r['undo']}"
        for r in work.rows("allowed")
    ]
    checks = [(r["what"], RESULTS[r["result"]], evidence(r)) for r in work.rows("acceptance")]
    reviews = [
        (r["date"], REVIEWED[r["of"]], VERDICTS[r["verdict"]], r["by"], r["ref"])
        for r in work.rows("reviews")
    ]
    ends = [row[0][:10] for row in (*story[:1], *story[-1:])]
    days = " 至 ".join(dict.fromkeys(ends)) or work.name[:10]
    return (
        f"# {data['title']}\n\n**负责人** {data.get('owner', '没有记录')} · **时间** {days}"
        f" · **结果** {STATUSES[data['status']]}\n\n**为什么做**：{data['goal']}\n"
        + section("做成了什么", table("验收、结果、凭什么", checks))
        + section(
            "谁决定了什么", table("决定、谁、依据、另一种", decided) if decided else "", "没有记录"
        )
        + f"\n不可逆动作：{'没有记录。' if not allowed else ''}\n{bullets(allowed)}".rstrip()
        + "\n"
        + section("经过", table("时间、发生了什么、谁", story) if story else "", "没有提交历史")
        + section(
            "评审",
            table("日期、评什么、结论、评审者、出处", reviews) if reviews else "",
            "没有记录",
        )
        + section("没做的与风险", gaps(work), "无")
    )


def signed(root: Path, name: str, *options: str) -> Iterator[tuple[str, str, str]]:
    """改过这个文件的每个提交：（提交号，时间，AI 署名，没有就是提交人）。"""
    form = "%H%x1f%aI%x1f%an%x1f%(trailers:key=Co-Authored-By,valueonly,separator=%x2C)"
    log = git(root, "log", "--reverse", "--no-merges", f"--format={form}", *options, "--", name)
    for line in (log or "").splitlines():
        commit, time, author, agents = line.split("\x1f")
        who = "、".join(re.findall(r"([^<,]+?)\s*<", agents)) or author
        yield commit, time[:16].replace("T", " "), who


def versions(root: Path, file: Path, *span: str) -> Iterator[Change]:
    """逐个提交读出（时间，谁，提交前的内容，提交后的内容）；和父提交比，别的分支交错的不算变化。"""
    name = file.relative_to(root).as_posix()
    for commit, time, who in signed(root, name, *span):
        old, new = (parsed(git(root, "show", f"{at}:{name}")) for at in (f"{commit}^", commit))
        if new is not None:
            yield time, who, old or {}, new


def parsed(text: str | None) -> dict[str, Any] | None:
    """一版 work.json，或旧格式 brief.md 开头的字段；没有这一版、不是合法 JSON 的是 None。"""
    if text and text.startswith("---"):
        head = text.split("\n---", 1)[0]
        return dict(re.findall(r"^(title|tier|status):\s*[\"']?(.*?)[\"']?\s*$", head, re.M))
    try:
        data = json.loads(text or "")
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def history(changes: Iterable[Change]) -> list[tuple[str, list[str], str]]:
    """逐版比较，得出（时间，发生了什么，谁）。"""
    story = []
    for time, who, old, new in changes:
        before = events(old) if old else {}
        # 值为空是还没做：从别的状态变成它，才是退回。
        found = [f"{k}{v or '退回重做'}" for k, v in events(new).items() if before.get(k, "") != v]
        if found:
            story.append((time, found, who))
    return story


def events(data: dict[str, Any]) -> dict[str, str]:
    """一版 work.json 里值得记进经过的事 → 当时的状态；状态变了，就是发生了一件事。"""

    def rows(field: str) -> list[dict[str, Any]]:
        return [row for row in listed(data.get(field)) if isinstance(row, dict)]

    found = {"工作项": STATUSES.get(str(data.get("status")), "状态不明")}
    for row in rows("stages"):
        done = {"done": "做完", "skipped": "跳过"}.get(str(row.get("state")), "")
        step = "定范围" if row.get("name") == "scope" else STEPS.get(str(row.get("name")), "")
        found[f"{step} 这一步"] = done
    for row in rows("acceptance"):
        result = str(row.get("result"))
        found[f"验收「{row.get('what')}」"] = "" if result == "todo" else RESULTS.get(result, "")
    for row in rows("decisions"):
        found[f"{'用户' if row.get('by') == 'user' else 'AI '}定下「{row.get('what')}"] = "」"
    for row in rows("allowed"):
        found[f"用户批准「{row.get('what')}"] = "」"
    for index, row in enumerate(rows("reviews"), 1):
        verdict = VERDICTS.get(str(row.get("verdict")), "")
        found[f"第 {index} 轮评审（{REVIEWED.get(str(row.get('of')), '')}）"] = verdict
    for index, row in enumerate(rows("merges"), 1):
        number = f"（#{row['pr']}）" if "pr" in row else ""
        found[f"第 {index} 次合入："] = f"{MERGED.get(str(row.get('how')), '')}{number}"
    return found


def part(page: str, title: str) -> str:
    """一个二级标题下的内容；没有这一节是空。"""
    found = re.search(rf"^## {title}\s*\n(.*?)(?=^## |\Z)", page, re.MULTILINE | re.DOTALL)
    return found[1] if found else ""


def annotated(root: Path, domain: str) -> set[str] | None:
    """验收用例标注到的规则；没有这种标注的项目是 None。多个用例标同一条只算一次。"""
    marks: dict[str, set[str]] = {}
    names = (git(root, "ls-files", "*.py") or "").splitlines()
    files = [root / name for name in names if "acceptance" in name.split("/")]
    texts = {file: file.read_text() for file in files if file.is_file()}
    # 标注写成 rules("业务域", "R1", "R2")，或用同目录里定义的 DOC 代替业务域。
    constants = ((file, re.search(r'^DOC = "(.+)"', text, re.M)) for file, text in texts.items())
    shared = {file.parent: found[1] for file, found in constants if found}
    for file, text in texts.items():
        for name, numbers in re.findall(r'\brules\(\s*(DOC|"[^"]+")((?:\s*,\s*"R\w+")+)', text):
            document = shared.get(file.parent, "") if name == "DOC" else name.strip('"')
            marks.setdefault(document, set()).update(re.findall(r"R\w+", numbers))
    return marks.get(domain, set()) if marks else None


def shortfalls(root: Path, page: Path) -> list[str]:
    """还不能用的：功能地图里以这篇为首要文档的条目，与动过这个业务域的进行中工作项。"""
    found = []
    file = root / FEATURES
    if sys.version_info >= (3, 11) and file.is_file():
        for group in tomllib.loads(file.read_text()).values():
            for entry in group if isinstance(group, list) else []:
                if (entry.get("docs") or [""])[0] == page.relative_to(root).as_posix():
                    gaps = entry.get("gaps", [])
                    found += [g["what"] if isinstance(g, dict) else str(g) for g in gaps]
    here = re.compile(rf"business/{re.escape(page.stem)}[ 「]")
    for work in records(root)[0]:
        touched = any(here.match(str(row.get("at"))) for row in work.rows("changes"))
        if touched and work.status == "active":
            left = [row for row in work.rows("gaps") if row.get("kind") != "risk"]
            found += [str(row.get("what")) for row in left]
    return found


def show(root: Path, domain: str) -> str:
    pages = {p.stem: p for p in (root / "docs").glob("**/business/*.md") if p.stem != "README"}
    if domain not in pages:
        raise SystemExit(f"找不到业务域 {domain}，有的是：{'、'.join(sorted(pages)) or '没有'}")
    page = pages[domain].read_text()
    numbers = set(re.findall(r"^\|\s*(R\w+)\s*\|", part(page, "业务规则"), re.M))
    rules = sorted(numbers, key=lambda rule: (len(rule), rule))
    marked = annotated(root, domain)
    missing = [rule for rule in rules if marked is not None and rule not in marked]
    cases = f"{len(rules) - len(missing)} 条有，{len(missing)} 条没有"
    if marked is None:
        cases = "没有" if is_repo(root) else "没有读，不是 git 仓库"
    rows = re.findall(r"^\|.*代定.*", part(page, "决定"), re.M)
    chosen = [row for row in rows if not re.search(r"用户(确认| [\d-]+ 确认)", row)]
    chosen.sort(key=lambda row: max(re.findall(r"\d{4}-\d\d-\d\d", row), default=""), reverse=True)
    recent = [short(re.split(r"(?<!\\)\|", row)[1]) for row in chosen[:5]]
    asked = re.findall(r"^- (.+)", part(page, "待确认"), re.M)
    lacking = shortfalls(root, pages[domain])
    count = f"登记的缺口 {len(lacking)} 条"
    if sys.version_info < (3, 11) and (root / FEATURES).is_file():
        count = f"工作项里的缺口 {len(lacking)} 条，功能地图没有读，要 Python 3.11"
    return (
        f"# {(page.splitlines() or [domain])[0].lstrip('# ')}\n\n"
        f"规则 {len(rules)} 条；验收用例标注：{cases}；没有用户确认的代定 {len(chosen)} 条；"
        f"等你定的 {len(asked)} 条；{count}。\n"
        + section("没有验收用例标注的规则（不等于没有测试）", "、".join(missing))
        + section(f"没有用户确认的代定，最近 {len(recent)} 条", bullets(recent))
        + section("等你定的", bullets(map(short, asked)))
        + section("登记的缺口", bullets(map(short, lacking)))
    )


def short(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text).strip()
    return text if len(text) <= WIDTH else f"{text[:WIDTH]}…"


def audit(root: Path, start: str, end: str) -> dict[str, Any]:
    """这段日期里的事实；只读固定字段与提交，读不到的不推断。"""
    if git(root, "rev-parse", "-q", "--verify", "HEAD") is None:
        raise SystemExit("不是 git 仓库，或还没有提交：没有提交历史，审计不了")
    span = (f"--since={start}T00:00:00", f"--until={end}T23:59:59")
    # 旧格式看 journal.md 有没有写过：brief.md 批量改过字段，不代表有进展。
    files = [f":(glob){base}/*/{n}" for base in RECORDS for n in ("work.json", "journal.md")]
    touched = git(root, "log", *span, "--no-merges", "--name-only", "--format=", "--", *files) or ""
    form = "--format=%h %(trailers:key=Co-Authored-By,valueonly,separator=%x2C)"
    commits = (git(root, "log", *span, "--no-merges", form) or "").splitlines()
    merged = git(root, "log", *span, "--merges", "--reverse", "--format=%s") or ""
    pulls = [int(n) for n in re.findall(r"^Merge pull request #(\d+) from ", merged, re.MULTILINE)]
    branch = (git(root, "branch", "--show-current") or "").strip().split("/")
    items = []
    for folder in sorted({(root / name).parent for name in touched.splitlines() if name}):
        file = next((f for f in (folder / "work.json", folder / "brief.md") if f.is_file()), None)
        if file is None:
            continue  # 已经删掉的工作项。
        changes = list(versions(root, file, *span))
        found = [
            ("完成后又重开", time)
            for time, _, old, new in changes
            if (old.get("status"), new.get("status")) == ("done", "active")
        ]
        work = Work(root, folder) if file.suffix == ".json" else None
        data = work.data if work else parsed(file.read_text()) or {}
        if work:
            found += issues(work, ongoing=folder.name in branch and work.status == "active")
        items.append(
            {
                "id": folder.name,
                **{key: data.get(key) for key in ("title", "tier", "status")},
                "events": history(changes),
                "issues": found,
                "work": data if work else None,
            }
        )
    unsigned = [line.strip() for line in commits if " " not in line.strip()]
    counts = {"commits": len(commits), "unsigned": unsigned, "pulls": pulls}
    return {"from": start, "to": end, **counts, "items": items}


def issues(work: Work, *, ongoing: bool) -> list[tuple[str, str]]:
    """只列事实；为什么这样、要不要紧，由看的人判断。"""
    if work.problems():
        return [("work.json 不合结构，以下几项没有查", "")]
    found = []
    if work.rows("merges") and not work.rows("reviews"):
        how = "、".join(MERGED[row["how"]] for row in work.rows("merges"))
        found.append(("没有评审就合入", how))
    name = work.file.relative_to(work.root).as_posix()
    authors = {one for *_, who in signed(work.root, name) for one in who.split("、")}
    same = [row for row in work.rows("reviews") if row["by"] in authors]
    found += [("评审与作者是同一个模型", f"{row['by']}，{row['date']}") for row in same]
    if work.data["tier"] == "critical" and not work.rows("allowed"):
        found.append(("critical 档，没有不可逆动作的批准记录", ""))
    # 合入后的提交分不清是谁的改动，所以只看当前分支上还在做的；合入前由 check 查。
    stale = work.expired() if ongoing else []
    return found + [("证据过期，或提交找不到", item) for item in stale]


def digest(data: dict[str, Any]) -> str:
    """给人读的一份：结论、异常、最近没做完的；其余见完整数据。"""
    items, unsigned = data["items"], len(data["unsigned"])
    states = Counter(STATUSES.get(str(item["status"]), "没有记录") for item in items)
    old = sum(item["work"] is None for item in items)
    kinds: dict[str, list[str]] = {}
    for item in items:
        for kind, detail in item["issues"]:
            kinds.setdefault(kind, []).append(item["id"] + (f"（{detail}）" if detail else ""))
    left = [
        (item["id"], item["title"], STATUSES.get(str(item["status"]), "没有记录"))
        for item in items
        if item["status"] not in ("done", "dropped")
    ]
    text = (
        f"# 工作审计：{data['from']} 至 {data['to']}\n\n"
        f"- {len(items)} 个工作项有进展，现在"
        f"{'、'.join(f'{name} {count} 个' for name, count in states.most_common()) or '没有'}。\n"
        f"- 带标准合并信息的 PR {len(data['pulls'])} 个，其他方式合入的认不出、不在内。\n"
        f"- {data['commits']} 个提交，{unsigned} 个没有 AI 署名。\n"
        f"- 异常 {sum(map(len, kinds.values()))} 处。状态与异常按运行时的记录核对。\n"
        "- 合入后的证据过期没有核对，合入前由 check 查。\n"
    )
    if old:
        text += f"- {old} 个是旧格式，决定、验收、评审与怎么合入没有记录，不算异常。\n"
    text += "".join(section(f"{k}：{len(v)} 处", bullets(v)) for k, v in kinds.items())
    title = f"没做完的 {len(left)} 个"
    if left[SHOWN:]:
        title += f"，列最近的 {SHOWN} 个，其余见 --json"
    return text + section(title, table("工作项、标题、现在", left[-SHOWN:]) if left else "")


def find(root: Path, name: str | None) -> Work:
    if name is None:
        work = current(root, set())
    else:
        folders = (root / base / name for base in RECORDS)
        work = next((Work(root, f) for f in folders if (f / "work.json").is_file()), None)
    if work is None:
        raise SystemExit(f"找不到工作项 {name}" if name else "对不上当前工作项，请写明 id")
    return work


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("command", choices=("check", "resume", "pr", "record", "show", "audit"))
    parser.add_argument("target", nargs="*", help="工作项 id、业务域，或起止日期")
    parser.add_argument("--json", action="store_true", help="audit 输出完整数据")
    args = parser.parse_args()
    root, count = project_root(Path.cwd()), len(args.target)
    if args.command == "audit":
        if not re.fullmatch(r"\d{4}-\d\d-\d\d \d{4}-\d\d-\d\d", " ".join(args.target)):
            parser.error("audit 要两个日期，如 audit 2026-01-01 2026-01-14")
        data = audit(root, *args.target)
        sys.stdout.write(
            json.dumps(data, ensure_ascii=False, indent=1) if args.json else digest(data)
        )
        return 0
    if count > 1 or (args.command == "show" and not count):
        parser.error("show 要一个业务域，其余命令最多一个 id")
    if args.command == "show":
        sys.stdout.write(show(root, args.target[0]))
        return 0
    work = find(root, args.target[0] if count else None)
    if args.command == "resume":
        sys.stdout.write(f"{resume(work)}\n")
        return 0
    if args.command == "check":
        found = work.unfinished()
        sys.stdout.write("\n".join(found or ["没有要处理的"]) + "\n")
        return 1 if found else 0
    if wrong := work.problems():
        sys.stderr.write("work.json 不合结构，先改好：\n" + "\n".join(wrong) + "\n")
        return 1
    text = pr(work) if args.command == "pr" else record(work)
    if args.command == "record" and work.status in ("done", "dropped"):
        (work.folder / "record.md").write_text(text)
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
