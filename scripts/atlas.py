#!/usr/bin/env python3
"""Spark Atlas 词库工具。只用 Python 标准库。

用法：
  atlas.py ingest <库目录> <视角名> <原始输出.md>   按 <库>/fields.txt 的栏目，把盲采子代理的输出拆成 cards/<id>.md
  atlas.py merge <库目录> <保留id> <并入id>...      同一机理的卡合成一张，记异名和全部来源；并入卡的七栏留在「其他版本」
  atlas.py drop <库目录> <id>...                      删卡
  atlas.py domain <库目录> <id> <领域>                给一张卡设领域（可重复调用）
  atlas.py domains <库目录> <映射.tsv>                批量设领域，每行「id<TAB>领域」
  atlas.py index <库目录>                             检查全部卡并重建 index.md
  atlas.py draw <库目录> [张数] [领域]                随机抽卡，打印索引行
  atlas.py show <库目录> <id>...                      打印全卡
  atlas.py search <库目录> <关键词>...                在全卡和 notes.md 里找同时含全部关键词的卡和记录

库目录一般是 ~/.local/share/spark-atlas/<项目>。
"""
import random
import re
import sys
from pathlib import Path

OLD_FIELDS = ["出处", "核心机理", "实验靶点", "变量与做法", "观测信号与阈值", "常见误区", "可碰撞"]
FIELDS, FIELD = [], None
HEAD = re.compile(r"^####\s+`([^`]+)`\s+[—-]+\s+(.+?)\s*$")
EXTRA = "\n## 其他版本\n"


def load_fields(lib):
    """库的栏目来自 <库>/fields.txt，每行「栏名：这一栏写什么」；没有这个文件的旧库用原来的七栏。"""
    global FIELDS, FIELD
    f = Path(lib) / "fields.txt"
    if f.exists():
        FIELDS = [re.split(r"[:：]", l, 1)[0].strip() for l in f.read_text().splitlines() if l.strip()]
    else:
        FIELDS = OLD_FIELDS
    FIELD = re.compile(r"^-\s+\**(" + "|".join(map(re.escape, FIELDS)) + r")\**\s*[:：]\s*\**\s*(.+)$")


def die(msg):
    print(f"错误：{msg}", file=sys.stderr)
    sys.exit(1)


def norm_id(cid):
    return re.sub(r"[\s_]+", "-", cid.strip().lower())


def field_lines(fields):
    return [f"- {k}：{fields.get(k, '')}" for k in FIELDS]


def parse_raw(text):
    cards, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        m = HEAD.match(s)
        if m:
            if cur:
                cards.append(cur)
            cur = {"id": norm_id(m.group(1)), "title": m.group(2).strip(), "fields": {}}
            continue
        f = FIELD.match(s)
        if f and cur:
            val = f.group(2).strip()
            if f.group(1) == "可碰撞":
                val = re.sub(r"`([^`]+)`", lambda m: f"`{norm_id(m.group(1))}`", val)
            cur["fields"][f.group(1)] = val
    if cur:
        cards.append(cur)
    return cards


def read_card(path):
    full = path.read_text()
    text, _, extra = full.partition(EXTRA)
    title = re.search(r"^# (.+)$", text, re.M)
    meta = dict(re.findall(r"^- (领域|来源视角|异名|并入)：(.*)$", text, re.M))
    fields = dict(re.findall(r"^- (" + "|".join(map(re.escape, FIELDS)) + r")：(.*)$", text, re.M))
    return {"title": title.group(1) if title else "", "meta": meta, "fields": fields, "extra": extra.strip("\n"), "text": full}


def write_card(path, title, fields, view, domain="", alias="", extra="", merged=""):
    lines = [f"# {title}", "", f"- 领域：{domain}", f"- 来源视角：{view}"]
    if alias:
        lines.append(f"- 异名：{alias}")
    if merged:
        lines.append(f"- 并入：{merged}")
    lines.append("")
    lines += field_lines(fields)
    text = "\n".join(lines) + "\n"
    if extra:
        text += EXTRA + "\n" + extra.strip("\n") + "\n"
    path.write_text(text)


def ingest(lib, view, raw):
    cards = parse_raw(Path(raw).read_text())
    if not cards:
        die(f"{raw} 里没有找到「#### `id` — 名称」格式的卡")
    out = Path(lib) / "cards"
    out.mkdir(parents=True, exist_ok=True)
    owner = {m: q.stem for q in out.glob("*.md") for m in read_card(q)["meta"].get("并入", "").split("、") if m}
    for c in cards:
        missing = [k for k in FIELDS if not c["fields"].get(k)]
        p = out / f"{owner.get(c['id'], c['id'])}.md"
        if p.exists():
            old = read_card(p)
            tele = old["meta"].get("来源视角", "")
            if view not in tele:
                tele = f"{tele}、{view}" if tele else view
            extra = "\n\n".join(x for x in [old["extra"], "\n".join([f"### {c['title']}（{view}）"] + field_lines(c["fields"]))] if x)
            write_card(p, old["title"], old["fields"], tele, old["meta"].get("领域", ""), old["meta"].get("异名", ""), extra, old["meta"].get("并入", ""))
            print(f"重复  {c['id']}→{p.stem}：已有这张卡，新内容存进它的「其他版本」；需要时把更好的栏挪进正文")
            continue
        write_card(p, c["title"], c["fields"], view)
        print(f"{'缺栏' if missing else '入库'}  {c['id']}" + (f"：缺 {'、'.join(missing)}" if missing else ""))
    print(f"共 {len(cards)} 张。下一步：按内容给每张卡设领域（domain/domains），再运行 index。")


def merge(lib, keep, drops):
    d = Path(lib) / "cards"
    kp = d / f"{keep}.md"
    if not kp.exists():
        die(f"没有卡 {keep}")
    k = read_card(kp)
    teles = [t for t in k["meta"].get("来源视角", "").split("、") if t]
    aliases = [a for a in k["meta"].get("异名", "").split("、") if a]
    extras = [k["extra"]] if k["extra"] else []
    merged = [m for m in k["meta"].get("并入", "").split("、") if m]
    for cid in drops:
        p = d / f"{cid}.md"
        if not p.exists():
            die(f"没有卡 {cid}")
        c = read_card(p)
        teles += [t for t in c["meta"].get("来源视角", "").split("、") if t and t not in teles]
        if c["title"] not in aliases and c["title"] != k["title"]:
            aliases.append(c["title"])
        merged += [m for m in [cid] + c["meta"].get("并入", "").split("、") if m and m not in merged]
        extras.append("\n".join([f"### {c['title']}（{c['meta'].get('来源视角', '')}）"] + field_lines(c["fields"])))
        if c["extra"]:
            extras.append(c["extra"])
    write_card(kp, k["title"], k["fields"], "、".join(teles), k["meta"].get("领域", ""), "、".join(aliases), "\n\n".join(extras), "、".join(merged))
    for cid in drops:
        (d / f"{cid}.md").unlink()
    pat = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, drops)) + r")(?![\w-])")
    for p in d.glob("*.md"):
        text = p.read_text()
        new = re.sub(r"^(- 可碰撞：.*)$", lambda m: pat.sub(keep, m.group(1)), text, flags=re.M)
        if new != text:
            p.write_text(new)
    print(f"已并入 {keep}：删除 {'、'.join(drops)}；来源 {len(teles)} 路")


def drop(lib, ids):
    for cid in ids:
        p = Path(lib) / "cards" / f"{cid}.md"
        if not p.exists():
            die(f"没有卡 {cid}")
        p.unlink()
    pat = re.compile(r"[、，,]?\s*`(" + "|".join(map(re.escape, ids)) + r")`")
    for p in (Path(lib) / "cards").glob("*.md"):
        text = p.read_text()
        new = re.sub(r"^(- 可碰撞：.*)$", lambda m: pat.sub("", m.group(1)).replace("：、", "："), text, flags=re.M)
        if new != text:
            p.write_text(new)
    print(f"已删除 {'、'.join(ids)}，并从其他卡的可碰撞里去掉了对它们的引用。")


def set_domain(lib, cid, domain):
    p = Path(lib) / "cards" / f"{cid}.md"
    if not p.exists():
        die(f"没有卡 {cid}")
    text = re.sub(r"^- 领域：.*$", f"- 领域：{domain}", p.read_text(), count=1, flags=re.M)
    p.write_text(text)


def set_domains(lib, tsv):
    for n, line in enumerate(Path(tsv).read_text().splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            die(f"{tsv} 第 {n} 行不是「id<TAB>领域」")
        cid = norm_id(parts[0])
        if not (Path(lib) / "cards" / f"{cid}.md").exists():
            print(f"跳过  {cid}：没有这张卡")
            continue
        set_domain(lib, cid, parts[1].strip())


def index(lib):
    cards_dir = Path(lib) / "cards"
    if not cards_dir.is_dir():
        die(f"{cards_dir} 不存在，先运行 ingest")
    rows, problems = [], []
    for p in sorted(cards_dir.glob("*.md")):
        c = read_card(p)
        missing = [k for k in FIELDS if not c["fields"].get(k)]
        domain = c["meta"].get("领域", "")
        if missing:
            problems.append(f"{p.stem} 缺 {'、'.join(missing)}")
        if not domain:
            problems.append(f"{p.stem} 没有领域")
        ids = {q.stem for q in cards_dir.glob("*.md")}
        dangling = [x for x in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+", c["fields"].get("可碰撞", "")) if x not in ids]
        if dangling:
            problems.append(f"{p.stem} 的可碰撞指向不存在的卡：{'、'.join(dangling)}")
        rows.append((domain, f"{p.stem}｜{c['title']}｜{domain}｜{c['fields'].get(FIELDS[1], '')}"))
    rows.sort()
    (Path(lib) / "index.md").write_text("\n".join(r for _, r in rows) + "\n")
    counts = {}
    for d, _ in rows:
        counts[d or "（无）"] = counts.get(d or "（无）", 0) + 1
    print(f"index.md 已重建：{len(rows)} 张。领域分布：" + "，".join(f"{k} {v}" for k, v in counts.items()))
    for x in problems:
        print(f"待处理  {x}")


def draw(lib, n=3, domain=None):
    idx = Path(lib) / "index.md"
    if not idx.exists():
        die("没有 index.md，先运行 index")
    lines = [l for l in idx.read_text().splitlines() if l.strip()]
    if domain:
        lines = [l for l in lines if l.split("｜")[2] == domain]
    for l in random.sample(lines, min(n, len(lines))):
        print(l)


def show(lib, ids):
    for cid in ids:
        p = Path(lib) / "cards" / f"{cid}.md"
        print(p.read_text() if p.exists() else f"没有卡 {cid}\n")


def search(lib, words):
    hits = 0
    for p in sorted((Path(lib) / "cards").glob("*.md")):
        text = p.read_text()
        if all(w.lower() in text.lower() for w in words):
            hits += 1
            line = next((l for l in text.splitlines() if any(w.lower() in l.lower() for w in words) and not l.startswith("#")), "")
            print(f"{p.stem}｜{text.splitlines()[0].lstrip('# ')}｜{line.strip()[:120]}")
    notes = Path(lib) / "notes.md"
    if notes.exists():
        for n, l in enumerate(notes.read_text().splitlines(), 1):
            if all(w.lower() in l.lower() for w in words):
                print(f"notes.md:{n}｜{l.strip()[:160]}")
    if not hits:
        print("没有卡同时含这些关键词")


def main(a):
    if len(a) < 2 or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, lib = a[0], str(Path(a[1]).expanduser())
    load_fields(lib)
    if cmd == "ingest" and len(a) == 4:
        ingest(lib, a[2], a[3])
    elif cmd == "merge" and len(a) > 3:
        merge(lib, a[2], a[3:])
    elif cmd == "drop" and len(a) > 2:
        drop(lib, a[2:])
    elif cmd == "domain" and len(a) == 4:
        set_domain(lib, a[2], a[3])
    elif cmd == "domains" and len(a) == 3:
        set_domains(lib, a[2])
    elif cmd == "index":
        index(lib)
    elif cmd == "draw":
        draw(lib, int(a[2]) if len(a) > 2 else 3, a[3] if len(a) > 3 else None)
    elif cmd == "search" and len(a) > 2:
        search(lib, a[2:])
    elif cmd == "show" and len(a) > 2:
        show(lib, a[2:])
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
