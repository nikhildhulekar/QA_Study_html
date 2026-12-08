"""Turn a folder of plain-text interview notes into one searchable HTML page.

Usage: python3 notes_to_html.py <notes-folder> <out.html> [extra.md ...]
- Each text file becomes a section; ALL-CAPS star banners (*** API ***) split a file into more sections.
- A card starts at a star banner title (*** Waits ***) or an arrow question (---->>> What is ...?).
"""
import html
from bs4 import BeautifulSoup
import os
import re
import sys
from build_html import Card, parse_markdown, render_page

EDIT_URL = "https://github.com/nikhildhulekar/QA_Study_html/edit/main/"

BANNER = re.compile(r"^\s*\*{3,}\s*(.*?)\s*\*{3,}\s*$")
ARROW = re.compile(r"^\s*-{2,}\s*>{2,}\s*(.*)$")
TOPIC = re.compile(r"^[A-Z][A-Z0-9 &+/.-]{1,30}$")  # e.g. API, SELENIUM, CUCUMBER BDD
CONFLICT = re.compile(r"<{7} \S+|^={7}\s*$|^>{7}.*$", re.M)  # leftover git merge markers


COLS = re.compile(r"[ \t]*\t[ \t]*| {3,}")  # a tab, or 3+ spaces, separates columns
CODE = re.compile(r";|[{}]\s*$|(^|[ \t])(//|/\*|#)")  # code lines and comments are never table rows


def cells(line):
    line = line.strip()
    if len(line) > 1 and line[0] == line[-1] == "|":  # markdown pipe table row
        return [c.strip() for c in line[1:-1].split("|")]
    return [c for c in COLS.split(line) if c]


def is_table_row(line):
    return len(cells(line)) >= 2 and not CODE.search(line)


def text_to_html(content):
    """Plain text -> <pre> blocks, with aligned comparison tables turned into real <table>s."""
    lines, out, i = content.split("\n"), [], 0
    is_row = is_table_row
    while i < len(lines):
        j = i
        while j < len(lines) and (is_row(lines[j]) or (
                j > i and re.match(r"\s*[(a-z]", lines[j]) and len(cells(lines[j])) == 1 and j + 1 < len(lines) and is_row(lines[j + 1]))):
            j += 1  # a lone short line between rows is a wrapped cell, e.g. "(Keys/Values)"
        rows = [cells(l) for l in lines[i:j]]
        if sum(len(r) >= 2 for r in rows) >= 3:
            merged = []
            for r in rows:
                if all(re.fullmatch(r":?-+:?", c) for c in r):
                    continue  # markdown |---|---| separator
                if len(r) == 1 and merged:
                    merged[-1][0] += " " + r[0]
                else:
                    merged.append(r)
            width = max(len(r) for r in merged)
            tr = lambda r, tag: "<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r + [""] * (width - len(r))) + "</tr>"
            out.append("<table>" + tr(merged[0], "th") + "".join(tr(r, "td") for r in merged[1:]) + "</table>")
            i = j
            continue
        k = max(j, i + 1)  # plain text up to the next table candidate
        while k < len(lines) and not is_row(lines[k]):
            k += 1
        out.append(lines[i:k])
        i = k
    html_parts, text = [], []
    for part in out + [None]:  # join neighbouring text chunks into one <pre>
        if isinstance(part, list):
            text += part
            continue
        if "\n".join(text).strip():
            html_parts.append(f'<pre class="txt">{html.escape(chr(10).join(text).strip(chr(10)))}</pre>')
        text = []
        if part:
            html_parts.append(part)
    return "".join(html_parts)


def parse_text(name, text, src=None):
    text = CONFLICT.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))
    sections = [{"title": name, "items": []}]
    head, body, start = None, [], 1

    def flush():
        if head is None and not "".join(body).strip():
            return
        heading = f"<p><strong>{html.escape(head)}</strong></p>" if head else ""
        content = "\n".join(body).strip("\n")
        card = Card([heading + text_to_html(content)])
        card.src, card.line = src, start
        sections[-1]["items"].append(card)

    for n, line in enumerate(text.split("\n"), 1):
        b, a = BANNER.match(line), ARROW.match(line)
        if b and not b.group(1).strip("* \t"):
            continue  # a plain line of stars is just a divider
        if b or (a and a.group(1).strip()):
            flush()
            head, body, start = (b or a).group(1).strip("* \t"), [], n
            if b and TOPIC.match(head):
                sections.append({"title": f"{name} · {head}", "items": []})
                head = None
            continue
        # 3+ blank lines mark a new topic inside a long note: start a new card, titled by its first line
        if line.strip() and len(body) >= 3 and not "".join(body[-3:]).strip() and "".join(body).strip():
            flush()
            start = n
            short = len(line.strip()) <= 100 and not CODE.search(line) and not is_table_row(line)
            head, body = (line.strip(), []) if short else (None, [line])
            continue
        body.append(line)
    flush()
    return [s for s in sections if s["items"]]


def drop_repeats(sections):
    """Keep each answer once: drop a card whose text is the same as, or contained in, an earlier card.
    Two different answers to the same question are merged into the first card, so nothing is lost."""
    kept, seen, out, by_title = [], set(), [], {}
    for sec in sections:
        items = []
        for c in sec["items"]:
            if isinstance(c, str):  # sub-heading
                items.append(c)
                continue
            t = re.sub(r"\W+", "", BeautifulSoup("".join(c), "html.parser").get_text().lower())
            if t in seen or (len(t) > 40 and any(t in k for k in kept)):
                continue
            seen.add(t)
            kept.append(t)
            q = BeautifulSoup(c[0], "html.parser").strong
            q = re.sub(r"\W+", " ", q.get_text().lower()).strip() if q else ""
            if len(q.split()) >= 2 and q in by_title:  # same question asked again: add this version to the first card
                rest = re.sub(r"^\s*<p><strong>.*?</strong></p>", "", "".join(c), count=1, flags=re.S)
                by_title[q].append('<hr class="alt">' + rest)
                continue
            if len(q.split()) >= 2:
                by_title[q] = c
            items.append(c)
        if any(not isinstance(c, str) for c in items):
            out.append({**sec, "items": items})
    return out


def main():
    folder, out, extras = sys.argv[1], sys.argv[2], sys.argv[3:]
    sections = []
    for md in extras:  # already-formatted markdown notes go first
        # A markdown file becomes ONE section; its own ## headings become sub-headings inside it.
        md_text = open(md, encoding="utf-8").read()
        title, md_sections = parse_markdown(md_text)
        md_lines = md_text.split("\n")
        items = []
        for s in md_sections:
            for c in s["items"]:  # find the line where each answer's bold question starts
                q = BeautifulSoup(c[0], "html.parser").strong
                q = q.get_text()[:40] if q else None
                c.src = md
                c.line = next((i for i, l in enumerate(md_lines, 1) if q and q in l.replace("\\", "")), None)
            items += [f'<h3 class="sub">{html.escape(s["title"])}</h3>'] + s["items"]
        sections.append({"title": title.split(" — ")[0], "items": items})
    files = sorted(f for f in os.listdir(folder)
                   if os.path.isfile(os.path.join(folder, f)) and not f.startswith(".") and f != "README.md")
    files.sort(key=lambda f: f == "All in One")  # topic files first, so repeats keep their own section; "All in One" keeps only what is unique to it
    for f in files:
        text = open(os.path.join(folder, f), encoding="utf-8", errors="replace").read()
        if text.strip():
            sections += parse_text(os.path.splitext(f)[0] if f.endswith((".txt", ".doc")) else f, text,
                                   src=f"{folder.rstrip('/')}/{f}")
    sections = drop_repeats(sections)
    open(out, "w", encoding="utf-8").write(render_page("Interview Notes", sections, EDIT_URL))
    print(f"{len(sections)} sections, {sum(len(s['items']) for s in sections)} cards")


if __name__ == "__main__":
    main()
