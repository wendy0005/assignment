from pathlib import Path
import re
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "report_sources"
MD_PATH = ROOT / "20261206_BCL1333_System_Fundamentals_eTest.md"
HTML_PATH = SRC / "ChanJingYi_SUOL2500321.html"
PDF_PATH = ROOT / "ChanJingYi_SUOL2500321.pdf"

raw_md = MD_PATH.read_text(encoding="utf-8")

cover_html = """
<section class="cover">
  <div class="cover-top">
    <p class="uni">SEGi UNIVERSITY</p>
    <p class="faculty">FACULTY OF ENGINEERING, BUILT ENVIRONMENT, AND INFORMATION TECHNOLOGY (FOEBEIT)</p>
    <p class="programme">BACHELOR IN COMPUTER SCIENCE (ODL)</p>
  </div>
  <div class="cover-main">
    <p class="course-code">BCL1333 SYSTEM FUNDAMENTALS</p>
    <h1 class="cover-title">e-TEST Answer Script</h1>
    <p class="cover-subtitle">Computer Systems, Digital Logic, CPU Performance, and Memory Hierarchy</p>
    <p class="semester">SEMESTER SEPTEMBER TO DECEMBER 2026</p>
  </div>
  <div class="student-box">
    <table>
      <tbody>
        <tr><th>Student Name</th><td>Chan Jing Yi</td></tr>
        <tr><th>Student ID</th><td>SUOL2500321</td></tr>
        <tr><th>Course Code &amp; Name</th><td>BCL1333 System Fundamentals</td></tr>
        <tr><th>Assessment</th><td>e-TEST (Total: 100 Marks)</td></tr>
        <tr><th>Date</th><td>6 December 2026</td></tr>
      </tbody>
    </table>
  </div>
</section>
"""

css = """
@page {
  size: A4 portrait;
  margin: 19mm 20mm 20mm 20mm;
}
@page :first {
  margin: 19mm 20mm 20mm 20mm;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; background: #ffffff;
  font-family: Arial, "Helvetica Neue", sans-serif;
  font-size: 11pt; color: #202A34;
}
.question-section {
  break-before: page;
}
.subq {
  break-inside: avoid;
}
h1 {
  font-size: 17pt; font-weight: 700; color: #173D57;
  border-bottom: 1pt solid #B8C7D3; padding-bottom: 4pt;
  margin: 0 0 10pt 0; line-height: 1.25;
  break-after: avoid;
}
h2 {
  font-size: 12.5pt; font-weight: 700; color: #173D57;
  margin: 12pt 0 5pt 0; line-height: 1.3;
  break-after: avoid;
}
p {
  font-size: 11pt; line-height: 1.5; margin: 0 0 6pt 0;
  text-align: justify; orphans: 3; widows: 3;
}
ol, ul {
  margin: 3pt 0 7pt 0; padding-left: 18pt;
}
li {
  font-size: 11pt; line-height: 1.48; margin-bottom: 4pt;
  text-align: justify;
}
table {
  width: 100%; border-collapse: collapse; margin: 6pt 0 10pt 0;
  font-size: 10pt; line-height: 1.35;
  break-inside: avoid;
}
th, td {
  padding: 5.5pt 7pt; border: 0.5pt solid #BBC7D2;
  vertical-align: top;
}
th { font-weight: 700; background: #F7F9FC; color: #173D57; text-align: left; }
td[style*="center"], th[style*="center"] { text-align: center; }
mjx-container[display="true"] {
  margin: 6pt 0 !important;
  break-inside: avoid;
}
.cover {
  padding-top: 18mm;
}
.cover-top p { text-align: left; margin: 0 0 5pt 0; font-weight: 700; color: #173D57; }
.cover-top .uni { font-size: 20pt; letter-spacing: 0.5pt; }
.cover-top .faculty { font-size: 11pt; color: #4A5B6B; }
.cover-top .programme { font-size: 11pt; color: #4A5B6B; margin-bottom: 22mm; }
.cover-main { border-left: 3.5pt solid #173D57; padding-left: 14pt; margin-bottom: 26mm; }
.cover-main .course-code { font-size: 13pt; font-weight: 700; color: #173D57; margin: 0 0 6pt 0; text-align: left; }
.cover-main .cover-title { font-size: 32pt; border: none; margin: 0 0 8pt 0; padding: 0; line-height: 1.15; }
.cover-main .cover-subtitle { font-size: 15pt; font-weight: 400; color: #4A5B6B; margin: 0 0 10pt 0; text-align: left; }
.cover-main .semester { font-size: 11pt; font-weight: 700; color: #173D57; margin: 0; text-align: left; }
.student-box table { width: 88%; font-size: 11pt; }
.student-box th { width: 38%; padding: 8pt 10pt; }
.student-box td { padding: 8pt 10pt; }
"""

def render_md(text: str) -> str:
    math_blocks = []
    def protect_math(m):
        math_blocks.append(m.group(0))
        return f"@@MATH{len(math_blocks)-1}@@"
    text = re.sub(r"\$\$[\s\S]*?\$\$", protect_math, text)
    text = re.sub(r"\$[^$\n]+\$", protect_math, text)
    rendered = markdown.markdown(text, extensions=["tables", "fenced_code"])
    for idx, expr in enumerate(math_blocks):
        rendered = rendered.replace(f"@@MATH{idx}@@", expr)
    # Wrap each <h2> subsection so sub-questions never split mid-calculation across pages
    subparts = re.split(r"(?=<h2\b)", rendered)
    wrapped = []
    for sp in subparts:
        if sp.lstrip().startswith("<h2"):
            wrapped.append(f'<div class="subq">{sp}</div>')
        else:
            wrapped.append(sp)
    return "".join(wrapped)

parts = re.split(r"<!-- page: (\d+) -->", raw_md)
sections = [cover_html]
for i in range(1, len(parts), 2):
    sections.append(f'<section class="question-section">{render_md(parts[i + 1])}</section>')

scripts = """
<script>
window.MathJax = {
  tex: {
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
  },
  svg: { fontCache: 'global' }
};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
<script>
window.addEventListener('load', async () => {
  try {
    if (window.MathJax && window.MathJax.startup) {
      await window.MathJax.startup.promise;
    }
    await document.fonts.ready;
    window.reportReady = true;
  } catch (err) {
    window.reportError = String(err);
  }
});
</script>
"""

html_doc = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>ChanJingYi_SUOL2500321 — BCL1333 System Fundamentals e-TEST</title>
  <style>{css}</style>
</head>
<body>
  {''.join(sections)}
  {scripts}
</body>
</html>
"""

HTML_PATH.write_text(html_doc, encoding="utf-8")

header_tpl = """
<div style="width:100%; font-family:Arial,sans-serif; font-size:8.5pt; color:#4A5B6B;
            padding:0 20mm; border-bottom:0.5pt solid #B8C7D3; padding-bottom:4pt;
            display:flex; justify-content:space-between;">
  <span>BCL1333 System Fundamentals</span>
  <span>e-TEST Answer Script</span>
</div>
"""

footer_tpl = """
<div style="width:100%; font-family:Arial,sans-serif; font-size:8.5pt; color:#4A5B6B;
            padding:0 20mm; border-top:0.5pt solid #B8C7D3; padding-top:4pt;
            display:flex; justify-content:space-between;">
  <span>Chan Jing Yi | SUOL2500321</span>
  <span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>
</div>
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    page = browser.new_page()
    page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
    page.wait_for_function("window.reportReady === true || window.reportError", timeout=20000)
    err = page.evaluate("window.reportError")
    if err:
        raise RuntimeError(f"Render error: {err}")
    page.pdf(
        path=str(PDF_PATH),
        format="A4",
        print_background=True,
        display_header_footer=True,
        header_template=header_tpl,
        footer_template=footer_tpl,
        margin={"top": "19mm", "bottom": "20mm", "left": "20mm", "right": "20mm"},
    )
    browser.close()

print("Generated PDF:", PDF_PATH)
