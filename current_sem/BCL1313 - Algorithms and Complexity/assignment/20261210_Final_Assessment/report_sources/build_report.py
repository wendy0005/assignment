"""Render 20261210_ChanJingYi_SUOL2500321_Final_Assessment.md to A4 PDF via Playwright."""
from pathlib import Path
import html
import re
import subprocess
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SOURCES = Path(__file__).resolve().parent
STEM = "20261210_ChanJingYi_SUOL2500321_Final_Assessment"
MD_PATH = ROOT / f"{STEM}.md"
HTML_PATH = SOURCES / f"{STEM}.html"
PDF_PATH = ROOT / f"{STEM}.pdf"

# Reuse cached mermaid.min.js if available
MERMAID_JS = SOURCES / "mermaid.min.js"
CANDIDATES = [
    Path("/Users/jingyichan/CodingArea/assignment/current_sem/BCL1313 - Algorithms and Complexity/assignment/20261129_Lab_Assessment_2/report_sources/mermaid.min.js"),
    Path("/Users/jingyichan/CodingArea/assignment/current_sem/BCL2113 - Software Engineering/assignment/20261125_Case_Study_20/report_sources/mermaid.min.js"),
]
if not MERMAID_JS.exists():
    for c in CANDIDATES:
        if c.exists():
            MERMAID_JS.write_bytes(c.read_bytes())
            break
    else:
        subprocess.run(
            ["curl", "-fsSL", "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js", "-o", str(MERMAID_JS)],
            check=True,
        )

raw_md = MD_PATH.read_text(encoding="utf-8")
body_lines = raw_md.splitlines()
start_idx = next(i for i, line in enumerate(body_lines) if line.startswith("## 1."))
body_md = "\n".join(body_lines[start_idx:])


def format_math(text: str) -> str:
    def repl(match):
        expr = match.group(1)
        expr = expr.replace(r"\log_2", "log<sub>2</sub>").replace(r"\log", "log")
        expr = expr.replace(r"\le", "&le;").replace(r"\ge", "&ge;")
        expr = expr.replace("n^2", "<em>n</em><sup>2</sup>")
        expr = re.sub(r"\bn\b", "<em>n</em>", expr)
        return f'<span class="math">{expr}</span>'
    return re.sub(r"\$([^$]+)\$", repl, text)


mermaid_blocks = []


def stash_mermaid(match):
    idx = len(mermaid_blocks)
    mermaid_blocks.append(match.group(1).strip())
    return f"@@MERMAID_BLOCK_{idx}@@"


body_md = re.sub(r"```mermaid\n(.*?)```", stash_mermaid, body_md, flags=re.DOTALL)
body_md = format_math(body_md)

parts = re.split(r"\n---\n", body_md)
rendered_sections = []
for idx, part in enumerate(parts):
    html_part = markdown.markdown(part.strip(), extensions=["tables", "sane_lists"])
    for m_idx, m_code in enumerate(mermaid_blocks):
        html_part = html_part.replace(
            f"<p>@@MERMAID_BLOCK_{m_idx}@@</p>",
            f'<div class="mermaid-wrap"><div class="mermaid">{html.escape(m_code)}</div></div>',
        )
    html_part = re.sub(
        r'src="(screenshots/[^"]+)"',
        lambda m: f'src="{(ROOT / m.group(1)).as_uri()}"',
        html_part,
    )
    html_part = re.sub(
        r"<p><em>((?:Table|Figure)\s+\d+\..*?)</em></p>",
        r'<p class="caption">\1</p>',
        html_part,
    )
    # Wrap images + captions cleanly so screenshots never orphan from captions
    html_part = re.sub(
        r'<p><img ([^>]+)></p>\s*<p class="caption">(.*?)</p>',
        r'<figure class="screenshot-fig"><img \1><figcaption class="caption">\2</figcaption></figure>',
        html_part,
        flags=re.DOTALL,
    )
    cls = "section-break" if idx > 0 else ""
    rendered_sections.append(f'<div class="report-section {cls}">{html_part}</div>')

body_html = "\n".join(rendered_sections)
body_html = re.sub(
    r"(<h2[^>]*>References</h2>)(.*?)</div>$",
    r'\1<div class="references">\2</div></div>',
    body_html,
    flags=re.DOTALL,
)

cover_html = """
<section class="cover-page">
  <div class="cover-accent"></div>
  <p class="cover-label">FINAL ASSESSMENT (40%)</p>
  <h1 class="cover-title">Customer Service Queue Simulation</h1>
  <p class="cover-subtitle">Outpatient Clinic Waiting List System Implemented in C++17 with a Custom Linked List Queue ADT and Two Tier Priority Triage</p>

  <div class="cover-block">
    <p class="block-heading">Course Details</p>
    <p class="block-line"><strong>Course:</strong> BCL1313 / BCC1313 Algorithms and Complexity</p>
    <p class="block-line"><strong>Programme:</strong> Bachelor of Computer Science (Hons)</p>
    <p class="block-line"><strong>Faculty:</strong> Faculty of Engineering, Built Environment and Information Technology (FOEBEIT)</p>
    <p class="block-line"><strong>Institution:</strong> SEGi University</p>
  </div>

  <div class="cover-block">
    <p class="block-heading">Student Details</p>
    <p class="block-line"><strong>Student Name:</strong> Chan Jing Yi</p>
    <p class="block-line"><strong>Student ID:</strong> SUOL2500321</p>
    <p class="block-line"><strong>Implementation Language:</strong> C++17</p>
    <p class="block-line"><strong>Submission Date:</strong> 10 December 2026</p>
  </div>
</section>
"""

css = """
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  padding: 0;
  background: #ffffff;
  color: #202a34;
  font-family: Arial, Helvetica, sans-serif;
  font-size: 11pt;
  line-height: 1.5;
}
.cover-page {
  page-break-after: always;
  padding-top: 26mm;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  min-height: 245mm;
}
.cover-accent {
  width: 64px;
  height: 5px;
  background: #173d57;
  margin-bottom: 18px;
}
.cover-label {
  margin: 0 0 10px 0;
  font-size: 10.5pt;
  font-weight: 700;
  letter-spacing: 1.4px;
  color: #173d57;
}
.cover-title {
  margin: 0 0 12px 0;
  font-size: 34pt;
  font-weight: 700;
  line-height: 1.12;
  color: #173d57;
  text-align: left;
}
.cover-subtitle {
  margin: 0 0 34px 0;
  font-size: 16.5pt;
  font-weight: 400;
  line-height: 1.38;
  color: #3b4b59;
  text-align: left;
}
.cover-block {
  margin-bottom: 22px;
  padding: 14px 18px;
  background: #f7f9fc;
  border-left: 4px solid #173d57;
  border-top: 1px solid #bbc7d2;
  border-right: 1px solid #bbc7d2;
  border-bottom: 1px solid #bbc7d2;
}
.block-heading {
  margin: 0 0 8px 0;
  font-size: 10pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: #173d57;
}
.block-line {
  margin: 3px 0;
  font-size: 10.5pt;
  line-height: 1.45;
  color: #202a34;
}
.section-break {
  page-break-before: always;
}
h2 {
  margin: 0 0 12px 0;
  padding-bottom: 5px;
  font-size: 17pt;
  font-weight: 700;
  color: #173d57;
  border-bottom: 1px solid #b8c7d3;
  page-break-after: avoid;
}
h3 {
  margin: 18px 0 7px 0;
  font-size: 12.5pt;
  font-weight: 700;
  color: #173d57;
  page-break-after: avoid;
}
p {
  margin: 0 0 10px 0;
  text-align: justify;
}
code {
  font-family: "Menlo", "Courier New", monospace;
  font-size: 9.5pt;
  background: #f7f9fc;
  border: 1px solid #e1e8ef;
  border-radius: 3px;
  padding: 1px 4px;
  color: #173d57;
}
.math {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10.8pt;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 14px 0 6px 0;
  font-size: 9.8pt;
  line-height: 1.4;
  page-break-inside: avoid;
}
thead th {
  background: #173d57;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 7px 9px;
  border: 1px solid #173d57;
}
tbody td {
  padding: 6px 9px;
  border: 1px solid #bbc7d2;
  vertical-align: top;
}
tbody tr:nth-child(even) {
  background: #f7f9fc;
}
.mermaid-wrap {
  margin: 14px 0 6px 0;
  padding: 12px;
  background: #f7f9fc;
  border: 1px solid #bbc7d2;
  border-radius: 4px;
  text-align: center;
  page-break-inside: avoid;
}
.mermaid svg {
  max-width: 100%;
  height: auto;
}
.screenshot-fig {
  margin: 14px 0 16px 0;
  padding: 8px;
  background: #f7f9fc;
  border: 1px solid #bbc7d2;
  border-radius: 4px;
  text-align: center;
  page-break-inside: avoid;
}
.screenshot-fig img {
  display: block;
  margin: 0 auto;
  max-width: 100%;
  max-height: 195mm;
  width: auto;
  height: auto;
}
.caption {
  margin: 6px 0 12px 0;
  font-size: 9.5pt;
  font-style: italic;
  color: #465767;
  text-align: center;
  page-break-before: avoid;
}
.screenshot-fig .caption {
  margin: 8px 4px 2px 4px;
}
.references p {
  text-align: left;
  padding-left: 12mm;
  text-indent: -12mm;
  margin-bottom: 8px;
}
"""

mermaid_script = MERMAID_JS.read_text(encoding="utf-8")

full_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{STEM}</title>
<style>{css}</style>
<script>{mermaid_script}</script>
</head>
<body>
{cover_html}
{body_html}
<script>
mermaid.initialize({{
  startOnLoad: false,
  theme: 'base',
  themeVariables: {{
    primaryColor: '#eef4f8',
    primaryTextColor: '#173d57',
    primaryBorderColor: '#173d57',
    lineColor: '#3b5870',
    secondaryColor: '#f7f9fc',
    tertiaryColor: '#ffffff',
    fontFamily: 'Arial, Helvetica, sans-serif',
    fontSize: '12px'
  }},
  flowchart: {{
    useMaxWidth: true,
    htmlLabels: true,
    curve: 'basis'
  }}
}});
window.__mermaidDone = false;
mermaid.run().then(() => {{
  window.__mermaidDone = true;
}}).catch((err) => {{
  console.error(err);
  window.__mermaidDone = true;
}});
</script>
</body>
</html>
"""

HTML_PATH.write_text(full_html, encoding="utf-8")

header_tpl = """
<div style="width:100%;font-family:Arial,Helvetica,sans-serif;font-size:8.5pt;color:#4a5c6d;padding:0 20mm;display:flex;justify-content:space-between;border-bottom:0.5pt solid #b8c7d3;padding-bottom:3pt;">
  <span>BCL1313 Algorithms and Complexity</span>
  <span>Final Assessment</span>
</div>
"""

footer_tpl = """
<div style="width:100%;font-family:Arial,Helvetica,sans-serif;font-size:8.5pt;color:#4a5c6d;padding:0 20mm;display:flex;justify-content:space-between;border-top:0.5pt solid #b8c7d3;padding-top:3pt;">
  <span>Chan Jing Yi (SUOL2500321)</span>
  <span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>
</div>
"""

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    page = browser.new_page()
    page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
    page.wait_for_function("() => window.__mermaidDone === true", timeout=15000)
    page.wait_for_selector(".mermaid svg", timeout=15000)
    page.pdf(
        path=str(PDF_PATH),
        format="A4",
        print_background=True,
        display_header_footer=True,
        header_template=header_tpl,
        footer_template=footer_tpl,
        margin={"top": "19mm", "right": "20mm", "bottom": "20mm", "left": "20mm"},
    )
    browser.close()

print(f"Generated PDF: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")
