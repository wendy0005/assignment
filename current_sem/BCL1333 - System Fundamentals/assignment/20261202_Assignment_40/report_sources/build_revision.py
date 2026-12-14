from pathlib import Path
import base64
import html
import re

import markdown
from playwright.sync_api import sync_playwright

from verify_division import table, verify

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "report_sources"
BASE = "20261214_BCL1333_System_Fundamentals_Assignment_Review"
css = """
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; background: #e5e5e5;
  font-family: Calibri, Arial, "Helvetica Neue", sans-serif;
  font-size: 12pt; color: #202A34;
}
.sheet {
  width: 210mm; height: 297mm; background: #ffffff;
  margin: 0 auto; position: relative; break-after: page;
  padding: 18mm 20mm 22mm 20mm; overflow: hidden;
}
.sheet:last-of-type { break-after: auto; }
.header {
  height: 8mm; position: absolute; left: 20mm; right: 20mm; top: 8mm;
  border-bottom: 0.5pt solid #B8C7D3; font-size: 9.5pt; color: #4A5B6B;
  display: flex; justify-content: space-between; align-items: flex-start;
}
.cover .header { display: none; }
.content { height: 252mm; position: relative; }
.footer {
  position: absolute; bottom: 8mm; left: 20mm; right: 20mm;
  border-top: 0.5pt solid #B8C7D3; padding-top: 4pt;
  display: flex; justify-content: space-between; font-size: 9.5pt; color: #4A5B6B;
}
.cover .footer { display: none; }
h1 {
  font-size: 15.5pt; font-weight: 700; color: #173D57;
  border-bottom: 1pt solid #B8C7D3; padding-bottom: 3pt;
  margin: 0 0 8pt 0; line-height: 1.25;
}
h1:not(:first-child) { margin-top: 12pt; }
h2 {
  font-size: 12.5pt; font-weight: 700; color: #173D57;
  margin: 9pt 0 5pt 0; line-height: 1.25;
}
p {
  font-size: 12pt; line-height: 1.5; margin: 0 0 6pt 0;
  text-align: justify; orphans: 2; widows: 2;
}
table {
  width: 100%; border-collapse: collapse; margin: 4pt 0 8pt 0;
  table-layout: fixed; font-size: 10pt; line-height: 1.25;
}
th, td {
  padding: 4.5pt 5.5pt; border: 0.5pt solid #BBC7D2;
  vertical-align: top; overflow-wrap: break-word;
}
th { font-weight: 700; background: #F7F9FC; color: #173D57; text-align: left; }
.caption {
  font-size: 10pt; font-weight: 700; color: #173D57;
  margin: 5pt 0 3pt 0; text-align: left;
}
pre, code {
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
}
pre {
  background: #F7F9FC; border: 0.5pt solid #BBC7D2; border-radius: 4pt;
  padding: 6pt 8pt; font-size: 8pt; line-height: 1.26;
  overflow-x: hidden; white-space: pre-wrap; margin: 4pt 0 6pt 0;
}
code { font-size: 9.5pt; background: #F7F9FC; padding: 0 2pt; border-radius: 2pt; }
pre code { background: none; padding: 0; font-size: 8pt; }
.mermaid {
  background: #F7F9FC; border: 0.5pt solid #BBC7D2; border-radius: 4pt;
  padding: 5pt; margin: 4pt 0; text-align: center;
}
.mermaid svg { max-width: 100% !important; max-height: 61mm !important; height: auto !important; }
#page-6 table th, #page-6 table td { padding: 2.5pt 4.5pt; font-size: 8.8pt; line-height: 1.15; }
.cover { padding-top: 22mm; }
.cover-top p { text-align: left; margin: 0 0 4pt 0; font-weight: 700; color: #173D57; }
.cover-top .uni { font-size: 18pt; letter-spacing: 0.5pt; }
.cover-top .faculty { font-size: 11.5pt; color: #4A5B6B; }
.cover-top .programme { font-size: 11.5pt; color: #4A5B6B; margin-bottom: 18mm; }
.cover-main { border-left: 3pt solid #173D57; padding-left: 12pt; margin-bottom: 22mm; }
.cover-main .course-code { font-size: 13pt; font-weight: 700; color: #173D57; margin: 0 0 6pt 0; text-align: left; }
.cover-main .cover-title { font-size: 26pt; border: none; margin: 0 0 8pt 0; padding: 0; line-height: 1.15; }
.cover-main .cover-subtitle { font-size: 14pt; color: #4A5B6B; margin: 0 0 8pt 0; text-align: left; }
.cover-main .semester { font-size: 11.5pt; font-weight: 700; color: #173D57; margin: 0; text-align: left; }
.declaration { margin-top: 12mm; }
.declaration .decl-head { font-size: 12pt; font-weight: 700; color: #173D57; text-align: left; margin-bottom: 4pt; }
.declaration .decl-text { font-size: 10.5pt; line-height: 1.4; margin-bottom: 8pt; }
.decl-table th:nth-child(1), .decl-table td:nth-child(1) { width: 10%; text-align: center; }
.decl-table th:nth-child(2), .decl-table td:nth-child(2) { width: 38%; }
.decl-table th:nth-child(3), .decl-table td:nth-child(3) { width: 26%; }
.decl-table th:nth-child(4), .decl-table td:nth-child(4) { width: 26%; }
.contents { margin-bottom: 14pt; }
.contents a {
  display: flex; justify-content: space-between; gap: 8pt;
  margin: 0 0 4pt 0; font-size: 11.5pt; line-height: 1.3;
  color: #202A34; text-decoration: none;
}
.contents a span:first-child { flex: 1; border-bottom: 1pt dotted #BBC7D2; }
.contents a.sub { padding-left: 14pt; font-size: 11pt; }
.contents a span:last-child { min-width: 18pt; text-align: right; }
.references p { text-align: left; padding-left: 20pt; text-indent: -20pt; line-height: 1.5; margin-bottom: 9pt; font-size: 11.5pt; }
.references a { color: #173D57; text-decoration: none; overflow-wrap: anywhere; }
@media print { html, body { background: #ffffff; } .sheet { margin: 0; box-shadow: none; } }
"""

def render_md(text: str) -> str:
    def repl_mermaid(m):
        return '<div class="mermaid">' + html.escape(m.group(1).strip()) + "</div>"
    text = re.sub(r"```mermaid\n(.*?)```", repl_mermaid, text, flags=re.S)
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def make_sheet(body: str, num, kind: str = "main") -> str:
    ident = "cover" if kind == "cover" else f"page-{num}"
    return (
        f'<section class="sheet {kind}" id="{ident}">'
        '<div class="header"><span>BCL1333 System Fundamentals</span><span>Continuous Assessment 40% (Assignment)</span></div>'
        f'<div class="content">{body}</div>'
        f'<footer class="footer"><span>Chan Jing Yi | SUOL2500321</span><span>{num or ""}</span></footer>'
        "</section>"
    )

css += """
.contents .footer { display: flex; }
.cover .content { height: 220mm; }
.cover .cover-top, .cover .cover-main { text-align: center; }
.cover .cover-top p, .cover .cover-main p { text-align: center; }
.cover .cover-main { border: none; padding: 0; margin-bottom: 12mm; }
.cover .cover-logo { display: block; height: 24mm; width: auto; margin: 0 auto 8mm; }
.cover .cover-top .programme { margin-bottom: 12mm; }
.cover .decl-table td { height: 28px; vertical-align: middle; }
.cover .sig { font-family: "Snell Roundhand", "Brush Script MT", "Apple Chancery", Georgia, serif; font-style: italic; font-size: 13.5pt; color: #173D57; }
.evidence-shot { display: block; margin: 4pt auto 7pt; max-width: 100%; max-height: 92mm; border: 1px solid #BBC7D2; }
a { color: #173D57; overflow-wrap: anywhere; }
#page-7 th:nth-child(1) { width: 17%; }
#page-7 th:nth-child(2) { width: 19%; }
#page-7 th:nth-child(3), #page-7 th:nth-child(4) { width: 26%; }
#page-7 th:nth-child(5) { width: 12%; }
"""

logo_b64 = base64.b64encode((SRC / "segi_logo.png").read_bytes()).decode()

cover = f"""
<div class="cover-top">
  <img class="cover-logo" src="data:image/png;base64,{logo_b64}" alt="SEGi University">
  <p class="faculty">FACULTY OF ENGINEERING, BUILT ENVIRONMENT, AND INFORMATION TECHNOLOGY (FOEBEIT)</p>
  <p class="programme">BACHELOR IN COMPUTER SCIENCE - ODL</p>
</div>
<div class="cover-main">
  <p class="course-code">BCL1333 SYSTEM FUNDAMENTALS</p>
  <p class="semester">SEMESTER SEPTEMBER–DECEMBER 2026</p>
  <h1 class="cover-title">Assignment 40%</h1>
</div>
<div class="declaration">
  <p class="decl-head">Declaration</p>
  <p class="decl-text">We confirm that we have read and shall comply with all the terms and conditions of assessment’s plagiarism policy. We declare that this proposal report is free from all forms of plagiarism and for all intents and purposes is my own properly derived work.</p>
  <table class="decl-table">
    <thead><tr><th>No.</th><th>Student Full Name</th><th>Student ID</th><th>Signature</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>Chan Jing Yi</td><td>SUOL2500321</td><td><span class="sig">Chan Jing Yi</span></td></tr>
      <tr><td>2</td><td></td><td></td><td></td></tr>
      <tr><td>3</td><td></td><td></td><td></td></tr>
      <tr><td>4</td><td></td><td></td><td></td></tr>
    </tbody>
  </table>
</div>
"""

criteria = """# Assessment Criteria from the Brief

The table reproduces the criterion titles and marks published in the assignment brief. The SPARK assignment entry did not provide a separate rubric.

| Task | Assessment criterion | Marks |
| --- | --- | ---: |
| 1 | Investigation and explanation | 8 |
| 1 | Application design | 8 |
| 1 | Performance analysis | 8 |
| 1 | Limitations and recommendations | 6 |
| 2 | Virtualization proposal | 8 |
| 2 | Benefits and limitations | 6 |
| 2 | System performance analysis | 10 |
| 2 | Final recommendation | 6 |
| 3 | Program development and debugging | 10 |
| 3 | Error handling | 12 |
| 3 | Testing and debugging | 10 |
| 3 | Evidence and code quality | 8 |
| | **Total** | **100** |
"""

main = (SRC / "revision.md").read_text(encoding="utf-8")
java = (ROOT / "DivisionProgram.java").read_text(encoding="utf-8").strip()
diagnostic, results = verify()
main = main.replace("{{JAVA_SOURCE}}", f"```java\n{java}\n```")
main = main.replace("{{TEST_RESULTS}}", table(results))

evidence_specs = [
    ("idea_fractional_run.png", "Figure 3. Fractional division in the IntelliJ IDEA Run console."),
    ("idea_test_results.png", "Figure 4. Seven test cases in the IntelliJ IDEA terminal."),
]
if all((SRC / name).is_file() for name, _ in evidence_specs):
    evidence_md = "\n\n".join(f"![{caption}](report_sources/{name})\n\n{caption}" for name, caption in evidence_specs)
    evidence_pdf = "\n".join(
        f'<img class="evidence-shot" src="data:image/png;base64,{base64.b64encode((SRC / name).read_bytes()).decode()}">'
        f'<p class="caption">{html.escape(caption)}</p>' for name, caption in evidence_specs
    )
else:
    samples = "\n".join(f"{label} ({', '.join(entered.splitlines())})\n{actual}" for label, entered, _, actual in results[1:4])
    evidence_md = "Command line evidence from OpenJDK. IntelliJ IDEA screenshots are pending.\n\n```text\n" + diagnostic + "\n\n" + samples + "\n```"
    evidence_pdf = evidence_md

parts = re.split(r"<!-- page: (\d+) -->", main)
sections = [(int(parts[index]) + 2, parts[index + 1]) for index in range(1, len(parts), 2)]
toc_rows = [('<a href="#page-1"><span>Assessment Criteria from the Brief</span><span>1</span></a>')]
for number, section in sections:
    for level, heading in re.findall(r"^(#{1,2}) (.+)$", section, re.M):
        indent = ' class="sub"' if level == "##" else ""
        toc_rows.append(f'<a{indent} href="#page-{number}"><span>{html.escape(heading)}</span><span>{number}</span></a>')

contents = '<h1>Table of Contents</h1><div class="contents">' + "".join(toc_rows) + "</div>"
pages = [make_sheet(cover, None, "cover"), make_sheet(render_md(criteria), 1), make_sheet(contents, 2)]
for number, section in sections:
    pages.append(make_sheet(render_md(section.replace("{{EVIDENCE}}", evidence_pdf)), number))

font_dir = Path("/Applications/Microsoft Word.app/Contents/Resources/DFonts")
for weight, name in [(400, "Calibri.ttf"), (700, "Calibrib.ttf")]:
    font_url = (font_dir / name).as_uri()
    css += f'@font-face {{ font-family: Calibri; font-weight: {weight}; src: url("{font_url}") format("truetype"); }}'

html_doc = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>BCL1333 System Fundamentals Assignment</title>
<style>{css}</style>
<body>{''.join(pages)}</body>
</html>"""

html_path = SRC / f"{BASE}.html"
pdf_path = ROOT / f"{BASE}.pdf"
html_path.write_text(html_doc, encoding="utf-8")
(ROOT / f"{BASE}.md").write_text(
    "# BCL1333 System Fundamentals Assignment 40%\n\nChan Jing Yi · SUOL2500321\n\n"
    + criteria + "\n" + main.replace("{{EVIDENCE}}", evidence_md),
    encoding="utf-8",
)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        args=["--allow-file-access-from-files"],
    )
    page = browser.new_page()
    page.goto(html_path.as_uri(), wait_until="load", timeout=30000)
    page.locator(".mermaid").evaluate_all("""async (elements) => {
      const { default: mermaid } = await import('https://cdn.jsdelivr.net/npm/mermaid@11.12.1/dist/mermaid.esm.min.mjs');
      mermaid.initialize({
        startOnLoad: false, securityLevel: 'strict', htmlLabels: false,
        theme: 'neutral', fontFamily: 'Calibri, Arial, sans-serif',
      });
      const diagrams = elements.map(el => el.textContent);
      const scratch = document.body.appendChild(document.createElement('div'));
      const rendered = [];
      for (const [index, diagram] of diagrams.entries()) {
        const result = await mermaid.render('bcl-diagram-' + index, diagram, scratch);
        rendered.push(result.svg);
      }
      scratch.remove();
      document.querySelectorAll('.mermaid').forEach((el, index) => {
        el.innerHTML = rendered[index];
      });
      await document.fonts.ready;
    }""")
    if page.locator(".mermaid > svg").count() != 2:
        raise RuntimeError("Expected two rendered diagrams")
    page.emulate_media(media="print")
    overflow = page.locator(".content").evaluate_all(
        "(elements) => elements.filter(e => e.scrollHeight > e.clientHeight + 1).map(e => e.parentElement.id)"
    )
    if overflow:
        raise RuntimeError(f"Content overflows {', '.join(overflow)}")
    page.pdf(path=pdf_path, prefer_css_page_size=True, print_background=True)
    html_path.write_text(page.content(), encoding="utf-8")
    browser.close()

print(pdf_path)
