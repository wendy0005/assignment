from pathlib import Path
import html
import json
import re
import subprocess
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "report_sources"
BASE = "20261202_BCL1333_System_Fundamentals_Assignment"

main_md = (SRC / "report.md").read_text(encoding="utf-8")

# Run real Java compilation and test execution to embed authentic terminal evidence
proc = subprocess.run(
    ["bash", "-lc", "javac IntegerDivisionApp.java && printf '20\\n4\\ny\\n15\\n0\\ny\\nabc\\ny\\n-17\\n5\\ny\\n0\\n7\\nn\\n' | java IntegerDivisionApp"],
    cwd=ROOT,
    capture_output=True,
    text=True,
    check=True,
)
terminal_output = (
    "$ javac IntegerDivisionApp.java\n"
    "$ java IntegerDivisionApp\n"
    + proc.stdout.strip()
)
terminal_html = (
    '<div class="terminal-shot">'
    '<div class="terminal-bar"><span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>'
    '<span class="terminal-title">bash — IntegerDivisionApp Execution (OpenJDK 25.0.1)</span></div>'
    f'<pre class="terminal-body">{html.escape(terminal_output)}</pre>'
    '</div>'
)
main_md = main_md.replace('<div class="figure" id="java-screenshot-placeholder"></div>', terminal_html)

def count_words(text: str) -> int:
    text = re.sub(r"```mermaid.*?```", "", text, flags=re.S)
    text = re.sub(r"```java.*?```", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->|<[^>]+>", "", text, flags=re.S)
    text = re.sub(r"^\|[\s:|\-]+\|$", "", text, flags=re.M)
    return len(re.findall(r"\S+", re.sub(r"[#|]", " ", text)))

word_count = count_words(main_md)
print("Main report prose/table word count:", word_count)

refs = [
    ("Amdahl, G.M. (1967) ‘Validity of the single processor approach to achieving large scale computing capabilities’, <em>AFIPS Conference Proceedings</em>, 30, pp. 483–485.", ""),
    ("Hennessy, J.L. and Patterson, D.A. (2019) <em>Computer Architecture: A Quantitative Approach</em>. 6th edn. Cambridge, MA: Morgan Kaufmann.", ""),
    ("IBM (2024a) <em>What is parallel computing?</em>. Available at: ", "https://www.ibm.com/think/topics/parallel-computing"),
    ("IBM (2024b) <em>What is a hypervisor?</em>. Available at: ", "https://www.ibm.com/think/topics/hypervisors"),
    ("IBM (2024c) <em>What is virtualization?</em>. Available at: ", "https://www.ibm.com/think/topics/virtualization"),
    ("Oracle (2024a) <em>Class ArithmeticException (Java SE 21)</em>. Available at: ", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/ArithmeticException.html"),
    ("Oracle (2024b) <em>Class InputMismatchException (Java SE 21)</em>. Available at: ", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/InputMismatchException.html"),
    ("Oracle (2024c) <em>Class Scanner (Java SE 21)</em>. Available at: ", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Scanner.html"),
]

ref_items = []
for citation, url in refs:
    if url:
        ref_items.append(f'<p>{citation}<a href="{url}">{url}</a> (Accessed: 2 December 2026).</p>')
    else:
        ref_items.append(f'<p>{citation}</p>')
ref_html = '<h1>References</h1><div class="references">' + "".join(ref_items) + "</div>"

cover_html = f"""
<div class="cover">
  <div class="cover-top">
    <p class="uni">SEGi UNIVERSITY</p>
    <p class="faculty">FACULTY OF ENGINEERING, BUILT ENVIRONMENT, AND INFORMATION TECHNOLOGY (FOEBEIT)</p>
    <p class="programme">BACHELOR IN COMPUTER SCIENCE - ODL</p>
  </div>
  <div class="cover-main">
    <p class="course-code">BCL1333 SYSTEM FUNDAMENTALS</p>
    <h1 class="cover-title">Continuous Assessment 40% (Assignment)</h1>
    <p class="cover-subtitle">Parallel Computing, Virtualization, and System Level Error Handling</p>
    <p class="semester">SEMESTER SEPTEMBER–DECEMBER 2026</p>
  </div>
  <div class="declaration">
    <p class="decl-head">Declaration</p>
    <p class="decl-text">I confirm that I have read and shall comply with all the terms and conditions of assessment plagiarism policy. I declare that this assignment report is free from all forms of plagiarism and for all intents and purposes is my own properly derived work.</p>
    <table class="decl-table">
      <thead>
        <tr><th>No</th><th>Student Full Name</th><th>Student ID</th><th>Signature</th></tr>
      </thead>
      <tbody>
        <tr><td>1</td><td>Chan Jing Yi</td><td>SUOL2500321</td><td>Chan Jing Yi</td></tr>
      </tbody>
    </table>
  </div>
</div>
"""

contents_html = """
<h1>Table of Contents</h1>
<div class="contents">
  <a href="#page-1"><span>1. Task 1: Parallel Computing and Multicore Systems</span><span>1</span></a>
  <a class="sub" href="#page-1"><span>1.1 Investigation and Explanation</span><span>1</span></a>
  <a class="sub" href="#page-1"><span>1.2 Application Design</span><span>1</span></a>
  <a class="sub" href="#page-2"><span>1.3 Performance Analysis</span><span>2</span></a>
  <a class="sub" href="#page-2"><span>1.4 Limitations and Recommendations</span><span>2</span></a>
  <a href="#page-3"><span>2. Task 2: Virtualization and System Performance</span><span>3</span></a>
  <a class="sub" href="#page-3"><span>2.1 Virtualization Proposal</span><span>3</span></a>
  <a class="sub" href="#page-3"><span>2.2 Benefits and Limitations</span><span>3</span></a>
  <a class="sub" href="#page-4"><span>2.3 System Performance Analysis</span><span>4</span></a>
  <a class="sub" href="#page-4"><span>2.4 Final Recommendation</span><span>4</span></a>
  <a href="#page-5"><span>3. Task 3: System Level Programming: Error Handling and Debugging</span><span>5</span></a>
  <a class="sub" href="#page-5"><span>3.1 Program Development and Debugging</span><span>5</span></a>
  <a class="sub" href="#page-6"><span>3.2 Error Handling Design</span><span>6</span></a>
  <a class="sub" href="#page-6"><span>3.3 Testing and Debugging</span><span>6</span></a>
  <a class="sub" href="#page-7"><span>3.4 Evidence and Debugging Reflection</span><span>7</span></a>
  <a href="#page-8"><span>References</span><span>8</span></a>
</div>
<h1>List of Figures</h1>
<div class="contents">
  <a href="#page-1"><span>Figure 1. Sequential versus parallel image processing across a quad core architecture</span><span>1</span></a>
  <a href="#page-3"><span>Figure 2. Proposed Type 2 virtualization architecture for the university computer laboratory</span><span>3</span></a>
  <a href="#page-7"><span>Figure 3. Terminal execution screenshot of IntegerDivisionApp across all five test cases</span><span>7</span></a>
</div>
<h1>List of Tables</h1>
<div class="contents">
  <a href="#page-2"><span>Table 1. Hypothetical performance comparison between sequential and parallel image processing (4 cores)</span><span>2</span></a>
  <a href="#page-4"><span>Table 2. Theoretical comparison of virtual machine resource allocation scenarios</span><span>4</span></a>
  <a href="#page-6"><span>Table 3. Test cases and execution results for IntegerDivisionApp</span><span>6</span></a>
</div>
"""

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
  font-size: 11.5pt; line-height: 1.44; margin: 0 0 6pt 0;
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
.mermaid svg { max-width: 100% !important; max-height: 50mm !important; height: auto !important; }
#page-6 table th, #page-6 table td { padding: 2.5pt 4.5pt; font-size: 8.8pt; line-height: 1.15; }
.terminal-shot {
  border: 0.5pt solid #2B3642; border-radius: 5pt; overflow: hidden;
  margin: 6pt 0; background: #1B222A;
}
.terminal-bar {
  background: #2B3642; padding: 4pt 8pt; display: flex; align-items: center; gap: 5pt;
}
.dot { width: 7pt; height: 7pt; border-radius: 50%; display: inline-block; }
.dot.red { background: #FF5F56; } .dot.yellow { background: #FFBD2E; } .dot.green { background: #27C93F; }
.terminal-title { color: #D4DCE4; font-size: 8.5pt; margin-left: 6pt; }
.terminal-body {
  background: #1B222A; color: #E6EDF3; border: none; margin: 0;
  padding: 8pt 10pt; font-size: 8.2pt; line-height: 1.35; border-radius: 0;
}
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
    # Protect inline math from markdown emphasis parsing
    math_blocks = []
    def protect_math(m):
        math_blocks.append(m.group(0))
        return f"@@MATH{len(math_blocks)-1}@@"
    text = re.sub(r"\$[^$\n]+\$", protect_math, text)
    rendered = markdown.markdown(text, extensions=["tables", "fenced_code"])
    for idx, expr in enumerate(math_blocks):
        rendered = rendered.replace(f"@@MATH{idx}@@", expr)
    return rendered

def make_sheet(body: str, num, kind: str = "main") -> str:
    ident = "cover" if kind == "cover" else "contents" if kind == "contents" else f"page-{num}"
    return (
        f'<section class="sheet {kind}" id="{ident}">'
        '<div class="header"><span>BCL1333 System Fundamentals</span><span>Continuous Assessment 40% (Assignment)</span></div>'
        f'<div class="content">{body}</div>'
        f'<footer class="footer"><span>Chan Jing Yi | SUOL2500321</span><span>{num}</span></footer>'
        "</section>"
    )

parts = re.split(r"<!-- page: (\d+) -->", main_md)
pages = [make_sheet(cover_html, "", "cover"), make_sheet(contents_html, "i", "contents")]
for i in range(1, len(parts), 2):
    pages.append(make_sheet(render_md(parts[i + 1]), int(parts[i])))
pages.append(make_sheet(ref_html, 8))

scripts = """
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']] },
  svg: { fontCache: 'global' }
};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
<script type="module">
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11.12.1/dist/mermaid.esm.min.mjs';
try {
  mermaid.initialize({
    startOnLoad: false,
    securityLevel: 'loose',
    theme: 'neutral',
    fontFamily: 'Calibri, Arial, sans-serif',
    themeVariables: { fontSize: '14px' }
  });
  await mermaid.run({ querySelector: '.mermaid' });
  if (window.MathJax && window.MathJax.startup) {
    await window.MathJax.startup.promise;
  }
  await document.fonts.ready;
  window.reportReady = true;
} catch (err) {
  window.reportError = String(err);
}
</script>
"""

html_doc = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>BCL1333 System Fundamentals Assignment</title>
  <style>{css}</style>
</head>
<body>
  {''.join(pages)}
  {scripts}
</body>
</html>
"""

html_path = SRC / f"{BASE}.html"
pdf_path = ROOT / f"{BASE}.pdf"
md_out_path = ROOT / f"{BASE}.md"

html_path.write_text(html_doc, encoding="utf-8")

# Save clean Markdown deliverable alongside PDF
refs_md = "\n# References\n\n" + "\n\n".join(
    re.sub(r"<[^>]+>", "", c) + (f"{u} (Accessed: 2 December 2026)." if u else "")
    for c, u in refs
)
md_out_path.write_text(
    "# BCL1333 System Fundamentals — Continuous Assessment 40% (Assignment)\n\n"
    "Student Name: Chan Jing Yi | Student ID: SUOL2500321\n\n"
    + (SRC / "report.md").read_text(encoding="utf-8")
    + refs_md,
    encoding="utf-8",
)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    page = browser.new_page()
    page.goto(html_path.as_uri(), wait_until="networkidle")
    page.wait_for_function("window.reportReady === true || window.reportError", timeout=20000)
    err = page.evaluate("window.reportError")
    if err:
        raise RuntimeError(f"Render error: {err}")
    page.pdf(path=str(pdf_path), format="A4", print_background=True)
    browser.close()

print("Generated PDF:", pdf_path)
print("Generated MD:", md_out_path)
