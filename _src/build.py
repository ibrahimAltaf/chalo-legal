"""Builds terms/, privacy/ and guidelines/ in every language from _src/*.md.

Run from the repository root: python _src/build.py
(GitHub Pages does not publish folders that start with an underscore.)
"""
import html
import re
from pathlib import Path

SRC = Path(__file__).parent
ROOT = SRC.parent
LANGS = ["en", "hi", "ur", "ar", "bn"]
RTL = {"ur", "ar"}
DOCS = ["terms", "privacy", "guidelines"]

CSS = """
    :root { color-scheme: dark; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, "Noto Sans", "Noto Sans Devanagari", "Noto Sans Bengali", "Noto Naskh Arabic", sans-serif; background: #09090f; color: #a1a1aa; line-height: 1.7; }
    :lang(ur) { line-height: 2; }
    a { color: #a78bfa; text-decoration: none; }
    a:hover { text-decoration: underline; }
    header { position: sticky; top: 0; backdrop-filter: blur(10px); background: rgba(12,12,22,.9); border-bottom: 1px solid rgba(255,255,255,.07); }
    .nav { max-width: 720px; margin: 0 auto; padding: 14px 20px; display: flex; flex-wrap: wrap; gap: 6px 16px; justify-content: space-between; align-items: center; }
    .nav a { font-size: 14px; color: #a1a1aa; }
    .nav .brand { font-size: 16px; letter-spacing: .18em; font-weight: 700; color: #a78bfa; }
    .links, .langs { display: flex; flex-wrap: wrap; gap: 4px 16px; }
    .langs { margin-bottom: 28px; font-size: 14px; }
    .langs [aria-current] { color: #f4f4f5; font-weight: 600; }
    main { max-width: 720px; margin: 0 auto; padding: 32px 20px 80px; }
    .eyebrow { font-size: 12px; color: #f5c542; margin: 0; }
    :lang(en) .eyebrow { letter-spacing: .2em; text-transform: uppercase; }
    h1 { color: #f4f4f5; font-size: clamp(28px, 5vw, 40px); line-height: 1.4; margin: 8px 0 6px; }
    .updated { font-size: 14px; margin-bottom: 28px; }
    h2 { color: #f4f4f5; font-size: 20px; margin: 32px 0 10px; }
    ul { padding-inline-start: 20px; }
    li { margin: 8px 0; }
    strong { color: #f4f4f5; }
    footer { margin-top: 48px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,.07); font-size: 14px; }
"""


def parse(lang):
    meta, docs, current = {}, {}, None
    for line in (SRC / f"{lang}.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("@"):
            key, _, value = line[1:].partition(" ")
            meta[key] = value
        elif line.startswith("=== "):
            name, title, about = (p.strip() for p in line[4:].split("|"))
            current = docs[name] = {"title": title, "about": about, "lines": []}
        elif current:
            current["lines"].append(line.strip())
    return meta, docs


def inline(text, lang, doc):
    up = "../" if lang == "en" else "../../"
    tail = "" if lang == "en" else f"{lang}/"

    def link(m):
        target = m[2]
        if target == "english":
            href = "../"
        elif target in DOCS:
            href = f"{up}{target}/{tail}"
        else:
            href = f"{up}{target}/"
        return f'<a href="{href}">{m[1]}</a>'

    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", link, text)
    return re.sub(
        r"[a-z]+@chalo\.app", lambda m: f'<a href="mailto:{m[0]}" dir="ltr">{m[0]}</a>', text
    )


def body(lines, lang, doc):
    out, items = [], []

    def close():
        if items:
            out.append("    <ul>\n" + "\n".join(f"      <li>{i}</li>" for i in items) + "\n    </ul>")
            items.clear()

    for line in lines:
        if line.startswith("- "):
            items.append(inline(line[2:], lang, doc))
            continue
        close()
        if line.startswith("## "):
            out.append(f"\n    <h2>{inline(line[3:], lang, doc)}</h2>")
        elif line:
            out.append(f"    <p>{inline(line, lang, doc)}</p>")
    close()
    return "\n".join(out)


def main():
    parsed = {lang: parse(lang) for lang in LANGS}
    for lang, (meta, docs) in parsed.items():
        assert list(docs) == DOCS, (lang, list(docs))
        up = "../" if lang == "en" else "../../"
        tail = "" if lang == "en" else f"{lang}/"
        nav = [p.strip() for p in meta["nav"].split("|")]
        hrefs = [f"{up}privacy/{tail}", f"{up}terms/{tail}", f"{up}guidelines/{tail}",
                 f"{up}delete-account/", f"{up}delete-data/"]
        links = "\n".join(f'        <a href="{h}">{n}</a>' for h, n in zip(hrefs, nav, strict=True))
        for doc in DOCS:
            d = docs[doc]
            english = parsed["en"][1][doc]["lines"]
            shape = lambda ls: [l[:2] for l in ls if l.startswith(("## ", "- "))]
            assert shape(d["lines"]) == shape(english), f"{lang}/{doc}: sections differ from English"
            langs = "\n".join(
                f'      <span aria-current="page">{parsed[l][0]["lang"]}</span>' if l == lang else
                f'      <a lang="{l}" href="{"./" if lang == "en" else "../"}{"" if l == "en" else l + "/"}">{parsed[l][0]["lang"]}</a>'
                for l in LANGS
            )
            note = f'\n    <p class="updated">{inline(meta["translation"], lang, doc)}</p>' if "translation" in meta else ""
            page = f"""<!DOCTYPE html>
<html lang="{lang}" dir="{"rtl" if lang in RTL else "ltr"}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(d["title"])} · CHALO</title>
  <meta name="description" content="{html.escape(d["about"])}" />
  <style>{CSS}  </style>
</head>
<body>
  <header>
    <div class="nav">
      <a class="brand" href="{up}">CHALO</a>
      <div class="links">
{links}
      </div>
    </div>
  </header>
  <main>
    <div class="langs">
{langs}
    </div>
    <p class="eyebrow">{meta["legal"]}</p>
    <h1>{html.escape(d["title"])}</h1>
    <p class="updated">{meta["updated"]}</p>{note}

{body(d["lines"], lang, doc)}

    <footer>{inline(meta["questions"], lang, doc)}</footer>
  </main>
</body>
</html>
"""
            folder = ROOT / doc / tail
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"Built {len(LANGS) * len(DOCS)} pages")


main()
