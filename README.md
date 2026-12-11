# QA Study Notes (HTML)

One searchable page of QA automation interview notes: Playwright, Selenium, API / REST Assured, Java, SQL, Git, TestNG, Cucumber, Appium, Jenkins, JMeter and more.

**Open `interview-notes.html` in a browser** (or with GitHub Pages on: `https://nikhildhulekar.github.io/QA_Study_html/interview-notes.html`).

## How to use

- **Search** everything at once. You can type a normal question ("what is the difference between hashmap and hashtable"). Filler words are ignored and small typos are fixed.
- The best match comes first. Tap a result to expand it.
- **Copy** (or press Enter for the top result) copies the answer ready for WhatsApp: `*bold*` titles, tables as `|` columns, code in ``` blocks.
- Press `/` to jump to search, `Esc` to clear.

## Edit an answer

1. On GitHub, open the file and click the pencil icon:
   - Playwright answers: `playwright-interview-prep.md`
   - Architecture deep dive: `playwright-architecture.md`
   - Playwright 1.66 release notes: `playwright-1-66.md`
   - JD-based answers (CI/CD, API, SQL, Git, BFSI, resume): `jd-interview-prep.md`
   - All other notes: the files in `notes/`
2. Change the text and click **Commit changes**.
3. Rebuild `interview-notes.html` (command below) and commit it. The live page updates about a minute later.

Note format: a `*** Title ***` line or a `---->>> question` line starts a new answer card. Tab-aligned or `| pipe |` tables become real tables. In the `.md` file, each answer starts with a **bold** line.

Rebuild (Python 3 + `pip install markdown beautifulsoup4`):

```bash
python3 notes_to_html.py notes interview-notes.html playwright-interview-prep.md playwright-architecture.md playwright-1-66.md jd-interview-prep.md
```

## Credits

Plain-text notes adapted from [Rohan25Salve/All_Notes](https://github.com/Rohan25Salve/All_Notes).
