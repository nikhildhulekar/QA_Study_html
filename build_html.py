"""Build a searchable single-file HTML from playwright-interview-prep.md."""
import html
import sys
import markdown
from bs4 import BeautifulSoup

class Card(list):
    """One answer: a list of HTML parts, plus the source file and line it came from (for the edit link)."""
    src = line = None


def parse_markdown(md):
    """Markdown -> (title, sections). A card starts at each paragraph that opens with bold text."""
    soup = BeautifulSoup(markdown.markdown(md, extensions=["tables", "fenced_code"]), "html.parser")
    title = soup.find("h1").get_text()
    sections, current, card = [], None, None
    for el in list(soup.children):
        if not getattr(el, "name", None) or el.name == "h1":
            continue
        if el.name == "h2":
            current = {"title": el.get_text(), "items": []}
            sections.append(current)
            card = None
            continue
        first = next((c for c in el.children if str(c).strip()), None) if el.name == "p" else None
        if first is not None and getattr(first, "name", None) == "strong":
            card = Card()
            current["items"].append(card)
        if card is None:  # intro text before the first question
            card = Card()
            current["items"].append(card)
        card.append(str(el))
    assert sections and all(s["items"] for s in sections), "parse failed"
    return title, sections


def render_page(title, sections, edit_url=None):
    """sections: [{"title": str, "items": [[html, ...], ...]}] -> one searchable HTML page."""
    toc, parts = [], []
    for i, s in enumerate(sections):
        sid = f"s{i}"
        toc.append(f'<a href="#{sid}">{html.escape(s["title"])}</a>')
        def card(c):
            edit = ""
            if edit_url and getattr(c, "src", None):
                where = f'{c.src}#L{c.line}' if c.line else c.src
                edit = (f'<button class="edit" type="button" aria-label="Edit answer" title="Edit on GitHub" '
                        f'data-url="{html.escape(edit_url + c.src)}" data-where="{html.escape(where)}">✏️</button>')
            return (f'<article class="card">{edit}<button class="copy" type="button" aria-label="Copy answer">Copy</button>'
                    f'<div class="body">{"".join(c)}</div><span class="sec">{html.escape(s["title"])}</span></article>')
        cards = "".join(c if isinstance(c, str) else card(c) for c in s["items"])
        parts.append(f'<section id="{sid}"><h2>{html.escape(s["title"])}</h2>{cards}</section>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
:root {{ --bg:#f7f7f5; --fg:#1f2328; --muted:#5f6670; --card:#fff; --line:#e3e3df; --accent:#2f6fde; --code:#f0f1f3; --mark:#ffe58a; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#16181c; --fg:#e6e6e6; --muted:#9aa1ab; --card:#1e2127; --line:#30343b; --accent:#7aa7ff; --code:#262a31; --mark:#806a00; }}
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--fg); }}
header {{ position:sticky; top:0; z-index:2; background:var(--bg); border-bottom:1px solid var(--line); padding:12px 16px; }}
h1 {{ font-size:1.25rem; margin:0 0 8px; }}
.search {{ display:flex; gap:8px; align-items:center; }}
#q {{ flex:1; min-width:0; font-size:16px; padding:10px 12px; border:1px solid var(--line); border-radius:8px; background:var(--card); color:var(--fg); }}
#q:focus {{ outline:2px solid var(--accent); border-color:transparent; }}
#count {{ color:var(--muted); font-size:.9rem; white-space:nowrap; }}
#clear {{ font-size:.9rem; font-weight:600; padding:9px 12px; border:1px solid var(--accent); border-radius:8px; background:var(--accent); color:#fff; cursor:pointer; white-space:nowrap; }}
#clear[hidden] {{ display:none; }}
#q::-webkit-search-cancel-button {{ display:none; }}
nav {{ display:flex; gap:6px; overflow-x:auto; padding-top:8px; }}
nav a {{ flex:none; font-size:.85rem; padding:4px 10px; border:1px solid var(--line); border-radius:999px; color:var(--fg); text-decoration:none; }}
main {{ max-width:900px; margin:0 auto; padding:16px; }}
section {{ scroll-margin-top:140px; }}
hr.alt {{ border:none; border-top:1px dashed var(--line); margin:14px 0; }}
h3.sub {{ font-size:1rem; margin:22px 0 10px; color:var(--muted); }}
nav a.active {{ border-color:var(--accent); color:var(--accent); font-weight:600; }}
/* Wide screens: section list becomes a sidebar on the left */
@media (min-width: 900px) {{
  nav {{ position:fixed; left:0; top:var(--hh, 120px); bottom:0; width:260px; flex-direction:column; gap:2px;
        overflow-y:auto; padding:12px 8px; border-right:1px solid var(--line); background:var(--bg); }}
  nav a {{ flex:none; border:none; border-left:3px solid transparent; border-radius:0; padding:6px 10px; line-height:1.35; }}
  nav a.active {{ border-left-color:var(--accent); background:var(--card); }}
  main {{ margin-left:260px; }}
  section {{ scroll-margin-top:calc(var(--hh, 120px) + 8px); }}
}}
h2 {{ font-size:1.15rem; margin:28px 0 12px; color:var(--accent); }}
.card {{ position:relative; background:var(--card); border:1px solid var(--line); border-radius:10px; padding:4px 16px; margin-bottom:12px; }}
.card .body {{ padding-right:116px; }}
.edit {{ position:absolute; z-index:1; top:10px; right:94px; font-size:.8rem; padding:3px 8px; border:1px solid var(--line); border-radius:6px; background:var(--bg); cursor:pointer; }}
.edit:hover {{ border-color:var(--accent); }}
@media (max-width: 600px) {{  /* phones: buttons get their own row on top, the answer uses the full width */
  .card .body {{ padding-right:0; padding-top:30px; }}
}}
.copy {{ position:absolute; z-index:1; top:10px; right:10px; min-width:70px; text-align:center; font-size:.8rem; padding:4px 10px; border:1px solid var(--line); border-radius:6px; background:var(--bg); color:var(--fg); cursor:pointer; }}
.copy:hover {{ border-color:var(--accent); color:var(--accent); }}
.body > p:first-child > strong:first-child {{ display:block; font-size:1.02rem; margin-bottom:4px; }}
table {{ border-collapse:collapse; margin:8px 0; font-size:.92rem; display:block; overflow-x:auto; max-width:100%; }}
th, td {{ border:1px solid var(--line); padding:6px 10px; text-align:left; vertical-align:top; }}
th {{ background:var(--code); }}
code {{ background:var(--code); padding:1px 5px; border-radius:4px; font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
pre {{ background:var(--code); padding:12px; border-radius:8px; overflow-x:auto; }}
pre code {{ padding:0; background:none; }}
pre.txt {{ background:none; padding:0; white-space:pre-wrap; overflow-wrap:anywhere; tab-size:4; font:.9rem/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
mark {{ background:var(--mark); color:inherit; border-radius:2px; }}
.hidden {{ display:none; }}
#note {{ color:var(--muted); font-size:.9rem; margin:0; }}
.sec {{ display:none; }}
#results .card:not(.open) .body {{ max-height:7.5em; overflow:hidden; -webkit-mask-image:linear-gradient(#000 60%,transparent); mask-image:linear-gradient(#000 60%,transparent); }}
#results .card {{ cursor:pointer; }}
#results .card .copy {{ background:var(--accent); color:#fff; border-color:var(--accent); font-weight:600; }}
.snip {{ font-size:.88rem; color:var(--muted); margin:6px 0 0; }}
#results .sec::after {{ content:' · tap to expand'; }}
#results .card.open .sec::after {{ content:' · tap to collapse'; }}
#results .sec {{ display:block; color:var(--muted); font-size:.78rem; margin:4px 0 10px; }}
#empty {{ color:var(--muted); text-align:center; padding:40px 0; }}
</style>
</head>
<body>
<header>
  <h1>{html.escape(title)}</h1>
  <div class="search">
    <input id="q" type="search" placeholder="Search all notes… (Enter = copy top answer)" autocomplete="off" aria-label="Search">
    <button id="clear" type="button" hidden>✕ Clear</button>
    <span id="count" aria-live="polite"></span>
  </div>
  <nav>{"".join(toc)}</nav>
</header>
<main>
<p id="note"></p>
<div id="results" class="hidden"></div>
{"".join(parts)}
<p id="empty" class="hidden">No matches.</p>
</main>
<script>
const q = document.getElementById('q');
const clearBtn = document.getElementById('clear');
const count = document.getElementById('count');
const empty = document.getElementById('empty');
const cards = [...document.querySelectorAll('.card .body')];
const originals = cards.map(c => c.innerHTML);
const texts = cards.map(c => c.textContent.toLowerCase());

function highlight(node, re) {{
  // Wrap matches in text nodes only, so markup and code blocks stay intact.
  const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
  const hits = [];
  while (walker.nextNode()) {{ re.lastIndex = 0; if (re.test(walker.currentNode.nodeValue)) hits.push(walker.currentNode); }}
  for (const t of hits) {{
    const span = document.createElement('span');
    span.innerHTML = t.nodeValue.replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c])).replace(re, '<mark>$&</mark>');
    t.replaceWith(...span.childNodes);
  }}
}}

// Search: every word must match; ranked so question titles that match come first.
// While searching, results are shown as one flat ranked list; clearing puts cards back in their sections.
const arts = cards.map(c => c.parentElement);
const homes = arts.map(a => {{ const m = document.createComment(''); a.before(m); return m; }});  // marks each card's home spot
const titles = cards.map(c => (c.querySelector('strong')?.textContent || '').toLowerCase());
const results = document.getElementById('results');
const note = document.getElementById('note');
const sections = [...document.querySelectorAll('main > section')];

function score(i, terms, phrase) {{
  let s = 0;
  for (const t of terms) {{
    if (titles[i].includes(t)) s += 10;
    s += Math.min(texts[i].split(t).length - 1, 5);  // body hits, capped so long notes don't win by size
  }}
  if (phrase.includes(' ') && titles[i].includes(phrase)) s += 25;
  else if (phrase.includes(' ') && texts[i].includes(phrase)) s += 8;
  return s;
}}

let vocab;
function lev(a, b) {{  // edit distance, early exit when > 1 (only 0/1 matter here)
  if (Math.abs(a.length - b.length) > 1) return 2;
  let i = 0; while (i < a.length && a[i] === b[i]) i++;
  const rest = (x, y) => x.slice(i + 1) === y.slice(i + 1) || x.slice(i + 1) === y.slice(i) || x.slice(i) === y.slice(i + 1);
  const swap = a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2);  // hashtabel
  return a === b ? 0 : rest(a, b) || swap ? 1 : 2;
}}

function snippet(i, terms, re) {{  // the line where the words appear, shown under the title
  const raw = cards[i].innerText.replace(/\\s+/g, ' ');  // innerText keeps spaces between table cells
  const skip = titles[i].length;  // look past the title, which is already shown
  const at = Math.max(skip, raw.toLowerCase().indexOf([...terms].sort((x, y) => titles[i].includes(x) - titles[i].includes(y)).find(t => raw.toLowerCase().indexOf(t, skip) >= 0) || '', skip) - 60);
  const el = document.createElement('p');
  el.className = 'snip';
  el.textContent = (at ? '… ' : '') + raw.slice(at, at + 180) + ' …';
  highlight(el, re);
  return el;
}}

function run() {{
  const phrase = q.value.toLowerCase().trim().replace(/\\s+/g, ' ');
  const stop = new Set(['what','is','are','the','a','an','of','in','on','how','do','does','you','your','to','and','or','for','with','can','we','i','explain']);
  const words = phrase.split(' ').filter(Boolean);
  const terms = words.filter(w => !stop.has(w)).length ? words.filter(w => !stop.has(w)) : words;  // ignore filler words like "what is the"
  // Only the cards the last search showed were changed: put just those back (fast, even per keystroke).
  for (const i of touched) {{
    cards[i].innerHTML = originals[i]; homes[i].after(arts[i]);
    arts[i].classList.remove('open'); arts[i].querySelector('.snip')?.remove();
  }}
  touched = [];
  clearBtn.hidden = !q.value;
  if (phrase.length < 2) {{  // 0-1 letters: show everything (one letter matches almost every answer anyway)
    sections.forEach(s => s.classList.remove('hidden'));
    results.classList.add('hidden'); note.textContent = '';
    count.textContent = `${{cards.length}} answers`; empty.classList.add('hidden');
    return;
  }}
  let hits = cards.map((_, i) => i).filter(i => terms.every(t => texts[i].includes(t)));
  note.textContent = '';
  if (!hits.length) {{  // likely a typo: swap each unknown word for a known word one letter off (hashtabel -> hashtable)
    vocab ||= [...new Set(texts.join(' ').split(/[^a-z0-9]+/).filter(w => w.length >= 4))];
    const fixed = terms.map(t => t.length < 4 || texts.some(x => x.includes(t)) ? t : vocab.find(w => lev(w, t) === 1) || t);
    hits = cards.map((_, i) => i).filter(i => fixed.every(t => texts[i].includes(t)));
    if (hits.length) {{ note.textContent = `Showing results for "${{fixed.join(' ')}}"`; terms.splice(0, terms.length, ...fixed); }}
  }}
  if (!hits.length && terms.length > 1) {{  // nothing has every word: show the closest matches instead
    hits = cards.map((_, i) => i).filter(i => terms.some(t => texts[i].includes(t)));
    if (hits.length) note.textContent = 'No answer has all the words — closest matches:';
  }}
  hits.sort((a, b) => score(b, terms, phrase) - score(a, terms, phrase) || a - b);
  sections.forEach(s => s.classList.add('hidden'));
  results.classList.remove('hidden');
  const re2 = new RegExp(terms.map(t => t.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&')).join('|'), 'gi');
  touched = hits.slice(0, MAX_RESULTS);  // the best matches are enough; drawing hundreds makes typing lag
  for (const i of touched) {{
    highlight(cards[i], re2); results.append(arts[i]);
    if (!terms.every(t => titles[i].includes(t))) arts[i].querySelector('.sec').before(snippet(i, terms, re2));
  }}
  count.textContent = hits.length > MAX_RESULTS ? `${{hits.length}} found · top ${{MAX_RESULTS}}` : `${{hits.length}} found`;
  empty.classList.toggle('hidden', hits.length > 0);
  window.scrollTo(0, 0);
}}

// Sidebar sits below the sticky header; keep it aligned and mark the section being read.
const header = document.querySelector('header');
const fitNav = () => document.documentElement.style.setProperty('--hh', header.offsetHeight + 'px');
addEventListener('resize', fitNav); fitNav();
const links = [...document.querySelectorAll('nav a')];
const spy = new IntersectionObserver(entries => {{
  for (const e of entries) if (e.isIntersecting) {{
    links.forEach(l => l.classList.toggle('active', l.getAttribute('href') === '#' + e.target.id));
    document.querySelector('nav a.active')?.scrollIntoView({{ block: 'nearest' }});
  }}
}}, {{ rootMargin: '-30% 0px -65% 0px' }});
sections.forEach(s => spy.observe(s));

let timer, touched = [];
const MAX_RESULTS = 40;
document.addEventListener('copy', e => {{  // selecting text by hand and copying gives the same WhatsApp format
  const sel = getSelection();
  if (!sel.rangeCount || sel.isCollapsed || !sel.anchorNode?.parentElement?.closest('.body')) return;
  const box = document.createElement('div');
  box.append(sel.getRangeAt(0).cloneContents());
  if (!box.querySelector('table, tr, td, th')) return;  // plain text copies fine as it is
  if (!box.querySelector('table')) {{ const t = document.createElement('table'); t.append(...box.childNodes); box.append(t); }}
  e.clipboardData.setData('text/plain', toWhatsApp(box));
  e.preventDefault();
}});

q.addEventListener('input', () => {{ clearTimeout(timer); timer = setTimeout(run, q.value ? 60 : 0); }});  // clearing is instant
const clearSearch = () => {{ clearTimeout(timer); q.value = ''; run(); }};
clearBtn.addEventListener('click', () => {{ clearSearch(); q.focus(); }});
// Tapping a section while searching: drop the search first, so the section is there to jump to
document.querySelector('nav').addEventListener('click', e => {{ if (e.target.closest('a') && q.value) clearSearch(); }});
q.addEventListener('keydown', e => {{  // Enter copies the top result
  if (e.key === 'Enter') {{ const b = results.querySelector('.card:not(.hidden) .copy'); if (b) {{ b.click(); count.textContent = 'Top answer copied ✓'; }} }}
}});

// Copy as WhatsApp-friendly text: *bold* titles, tables as one block per row, code in ``` blocks.
const PHONE_WIDTH = 34;  // fixed-width characters that fit one WhatsApp line on a phone
function toWhatsApp(body) {{
  const out = [];
  const clean = t => t.replace(/\\s+/g, ' ').trim();
  for (const el of body.children) {{
    const tag = el.tagName;
    if (tag === 'TABLE') {{
      // Narrow table: pipe table in a ``` block (fixed-width font keeps columns lined up).
      // Wide table: would wrap on a phone and break the columns, so each row becomes its own block.
      const rows = [...el.rows].map(r => [...r.cells].map(c => clean(c.textContent))).filter(r => r.some(Boolean));
      const n = Math.max(...rows.map(r => r.length));
      rows.forEach(r => {{ while (r.length < n) r.push(''); }});
      const w = [...Array(n)].map((_, c) => Math.max(3, ...rows.map(r => [...r[c]].length)));
      const line = r => r.map((v, c) => v + ' '.repeat(w[c] - [...v].length)).join(' | ').trimEnd();
      const sep = w.map(x => '-'.repeat(x)).join('-|-');
      if (sep.length <= PHONE_WIDTH) {{
        out.push('```' + [line(rows[0]), sep, ...rows.slice(1).map(line)].join('\\n') + '```');
        continue;
      }}
      const [head, ...body] = rows;
      for (const r of body) {{
        if (n === 2) {{ out.push(r[1] ? `*${{r[0]}}*: ${{r[1]}}` : r[0]); continue; }}  // label: value
        const vals = r.slice(1).map((v, i) => v && `\\n• ${{head[i + 1] ? '*' + head[i + 1] + ':* ' : ''}}${{v}}`).join('');
        out.push(vals ? `*${{r[0] || head[0]}}*` + vals : r[0]);  // a row with no values is plain text
      }}
    }} else if (tag === 'PRE') {{
      const t = el.textContent.replace(/\\s+$/, '');
      out.push(el.querySelector('code') ? '```' + t + '```' : t);
    }} else if (tag === 'UL' || tag === 'OL') {{
      [...el.children].forEach((li, i) => out.push((tag === 'OL' ? `${{i + 1}}. ` : '• ') + clean(li.textContent)));
    }} else {{
      const strong = el.querySelector(':scope > strong:first-child');
      const rest = clean(el.textContent.slice(strong ? strong.textContent.length : 0));
      out.push(strong ? `*${{clean(strong.textContent)}}*` + (rest ? '\\n' + rest : '') : clean(el.textContent));
    }}
  }}
  return out.filter(Boolean).join('\\n\\n');
}}
async function copyCard(btn) {{
  const text = toWhatsApp(btn.nextElementSibling);
  try {{ await navigator.clipboard.writeText(text); }}
  catch {{  // older browsers / blocked clipboard API
    const ta = Object.assign(document.createElement('textarea'), {{ value: text }});
    document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove();
  }}
  btn.textContent = 'Copied ✓';
  setTimeout(() => (btn.textContent = 'Copy'), 1500);
}}
const main = document.querySelector('main');
// Copy on press, not on release: one tap works even while the phone keyboard is open
// or the results are still refreshing (both used to swallow the first tap).
main.addEventListener('pointerdown', e => {{
  const btn = e.target.closest('.copy');
  if (!btn || e.button !== 0) return;
  e.preventDefault();  // keep focus where it is, so the page doesn't jump
  btn.dataset.pressed = '1';
  copyCard(btn);
}});
main.addEventListener('click', e => {{
  const edit = e.target.closest('.edit');
  if (edit) {{
    const title = (edit.parentElement.querySelector('.body strong')?.textContent || '').trim();
    navigator.clipboard?.writeText(title).catch(() => {{}});  // so it can be found with Ctrl+F in GitHub's editor
    if (!confirm(`Edit this answer on GitHub?\\n\\n"${{title.slice(0, 120)}}"\\nFile: ${{edit.dataset.where}}\\n\\nThe question is copied: press Ctrl+F (Cmd+F) in the editor and paste to jump to it.`)) return;
    window.open(edit.dataset.url, '_blank');
    return;
  }}
  const btn = e.target.closest('.copy');
  if (btn) {{
    if (btn.dataset.pressed) delete btn.dataset.pressed;  // already copied on press
    else copyCard(btn);  // keyboard: Tab to the button + Enter/Space
    return;
  }}
  const card = e.target.closest('#results .card');
  if (card && !getSelection().toString()) card.classList.toggle('open');  // don't toggle while selecting text
}});
document.addEventListener('keydown', e => {{
  if (e.key === '/' && document.activeElement !== q) {{ e.preventDefault(); q.focus(); }}
  if (e.key === 'Escape') {{ q.value = ''; run(); q.blur(); }}
}});
run();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    title, sections = parse_markdown(open(src, encoding="utf-8").read())
    open(out, "w", encoding="utf-8").write(render_page(title, sections))
    print(f"{len(sections)} sections, {sum(len(s['items']) for s in sections)} cards")
