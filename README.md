# QA Study Notes (HTML)

One searchable page of QA automation interview notes: Playwright, Selenium, API / REST Assured, Java, SQL, Git, TestNG, Cucumber, Appium, Jenkins, JMeter and more.

**Open `interview-notes.html` in a browser** (or with GitHub Pages on: `https://nikhildhulekar.github.io/QA_Study_html/interview-notes.html`).

## How to use

- **Search** everything at once. You can type a normal question ("what is the difference between hashmap and hashtable"). Filler words are ignored and small typos are fixed.
- The best match comes first. Tap a result to expand it.
- **Copy** (or press Enter for the top result) copies the answer ready for WhatsApp: `*bold*` titles, tables as `|` columns, code in ``` blocks.
- Press `/` to jump to search, `Esc` to clear.

## Rebuild after editing notes

Needs Python 3 with `pip install markdown beautifulsoup4`.

```bash
python3 notes_to_html.py <notes-folder> interview-notes.html playwright-interview-prep.md
```

- `notes_to_html.py`: turns plain-text notes into cards. A `*** Title ***` banner or a `---->>> question` line starts a card. Tab-aligned or `| pipe |` tables become real tables.
- `build_html.py`: the page template: search, ranking, copy.
- `playwright-interview-prep.md`: Playwright interview answers.

## Credits

Plain-text notes adapted from [Rohan25Salve/All_Notes](https://github.com/Rohan25Salve/All_Notes).
