"""Build every booklet in books/*.md into site/<id>.html, plus a site/index.html series home page.

Usage: python3 build.py
"""
import html
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
template = (here / "template.html").read_text(encoding="utf-8")
site = here / "site"
site.mkdir(exist_ok=True)


def front_matter(md):
    m = re.match(r"\s*---\n(.*?)\n---\n", md, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            if v:
                meta[k.strip()] = v.strip()
    return meta


books = []
for path in sorted((here / "books").glob("*.md")):
    md = path.read_text(encoding="utf-8")
    meta = front_matter(md)
    meta.setdefault("id", path.stem)
    meta.setdefault("storage", meta["id"])
    meta["chapters"] = len(re.findall(r"^## Chapter \d+:", md, re.M))
    meta["quizzes"] = len(re.findall(r"^## (?:Quiz:|Final exam)", md, re.M))
    meta["order"] = int(meta.get("order", 99))
    books.append(meta)

    # The markdown sits in a <script type="text/markdown"> block, so it must not close it early.
    out = site / f"{meta['id']}.html"
    out.write_text(template.replace("<!--BOOK_MD-->", md.replace("</script", "<\\/script")), encoding="utf-8")
    print(f"Wrote {out.name} ({out.stat().st_size // 1024} KB, {meta['chapters']} chapters, {meta['quizzes']} quizzes)")

books.sort(key=lambda b: b["order"])
hub = (here / "hub-template.html").read_text(encoding="utf-8")
cards = [{k: b.get(k, "") for k in ("id", "storage", "icon", "short", "hero", "blurb", "chapters", "quizzes")} for b in books]
(site / "index.html").write_text(hub.replace("/*BOOKS_JSON*/[]", json.dumps(cards, ensure_ascii=False)), encoding="utf-8")
print(f"Wrote index.html ({len(books)} booklets)")
