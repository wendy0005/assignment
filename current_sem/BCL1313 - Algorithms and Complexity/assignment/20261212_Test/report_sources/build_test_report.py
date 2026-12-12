"""Render 20261212_ChanJingYi_SUOL2500321_Test.md to A4 PDF via Playwright."""
from pathlib import Path
import re
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SOURCES = Path(__file__).resolve().parent
STEM = "20261212_ChanJingYi_SUOL2500321_Test"
MD_PATH = ROOT / f"{STEM}.md"
HTML_PATH = SOURCES / f"{STEM}.html"
PDF_PATH = ROOT / f"{STEM}.pdf"

# ---------------------------------------------------------------------------
# Crisp inline SVG diagrams (exact navy #173D57 / pale-blue #F7F9FC palette)
# ---------------------------------------------------------------------------

SVG_Q2C = """
<div class="svg-fig">
<svg viewBox="0 0 680 275" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#173D57"/>
    </marker>
    <marker id="arr-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#C05621"/>
    </marker>
  </defs>

  <!-- Panel 1: Traversal to last node -->
  <text x="14" y="20" font-size="11.5" font-weight="700" fill="#173D57">Step 1 to 4: Traverse with temp until temp-&gt;next == NULL</text>

  <!-- head label -->
  <text x="58" y="40" font-size="10.5" font-weight="700" fill="#173D57" text-anchor="middle">head</text>
  <line x1="58" y1="44" x2="58" y2="57" stroke="#173D57" stroke-width="1.5" marker-end="url(#arr)"/>

  <!-- Node 10 -->
  <rect x="28" y="60" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="84" y="60" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="56" y="81" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">10</text>
  <circle cx="97" cy="76" r="3.5" fill="#173D57"/>
  <line x1="101" y1="76" x2="152" y2="76" stroke="#173D57" stroke-width="1.6" marker-end="url(#arr)"/>

  <!-- Node 20 -->
  <rect x="156" y="60" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="212" y="60" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="184" y="81" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">20</text>
  <circle cx="225" cy="76" r="3.5" fill="#173D57"/>
  <line x1="229" y1="76" x2="280" y2="76" stroke="#173D57" stroke-width="1.6" marker-end="url(#arr)"/>

  <!-- Node 30 -->
  <rect x="284" y="60" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="340" y="60" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="312" y="81" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">30</text>
  <line x1="340" y1="60" x2="366" y2="92" stroke="#173D57" stroke-width="1.2"/>
  <line x1="366" y1="60" x2="340" y2="92" stroke="#173D57" stroke-width="1.2"/>
  <text x="388" y="80" font-size="10" fill="#4A5C6D">NULL</text>

  <!-- temp pointer at 30 -->
  <text x="312" y="40" font-size="10.5" font-weight="700" fill="#C05621" text-anchor="middle">temp (stops here)</text>
  <line x1="312" y1="44" x2="312" y2="57" stroke="#C05621" stroke-width="1.5" marker-end="url(#arr-accent)"/>

  <!-- newNode 40 waiting -->
  <rect x="466" y="60" width="56" height="32" rx="3" fill="#FDEBD0" stroke="#C05621" stroke-width="1.5"/>
  <rect x="522" y="60" width="26" height="32" rx="3" fill="#FAD7A0" stroke="#C05621" stroke-width="1.5"/>
  <text x="494" y="81" font-size="12" font-weight="700" fill="#9C4221" text-anchor="middle">40</text>
  <line x1="522" y1="60" x2="548" y2="92" stroke="#C05621" stroke-width="1.2"/>
  <line x1="548" y1="60" x2="522" y2="92" stroke="#C05621" stroke-width="1.2"/>
  <text x="570" y="80" font-size="10" fill="#4A5C6D">NULL</text>
  <text x="507" y="40" font-size="10.5" font-weight="700" fill="#C05621" text-anchor="middle">newNode</text>
  <line x1="507" y1="44" x2="507" y2="57" stroke="#C05621" stroke-width="1.5" marker-end="url(#arr-accent)"/>

  <!-- Divider -->
  <line x1="14" y1="126" x2="666" y2="126" stroke="#BBC7D2" stroke-width="1" stroke-dasharray="4,3"/>

  <!-- Panel 2: Final linked list -->
  <text x="14" y="150" font-size="11.5" font-weight="700" fill="#173D57">Step 5: Link temp-&gt;next = newNode (Final Singly Linked List)</text>

  <!-- head label -->
  <text x="58" y="176" font-size="10.5" font-weight="700" fill="#173D57" text-anchor="middle">head</text>
  <line x1="58" y1="180" x2="58" y2="193" stroke="#173D57" stroke-width="1.5" marker-end="url(#arr)"/>

  <!-- Node 10 -->
  <rect x="28" y="196" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="84" y="196" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="56" y="217" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">10</text>
  <circle cx="97" cy="212" r="3.5" fill="#173D57"/>
  <line x1="101" y1="212" x2="152" y2="212" stroke="#173D57" stroke-width="1.6" marker-end="url(#arr)"/>

  <!-- Node 20 -->
  <rect x="156" y="196" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="212" y="196" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="184" y="217" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">20</text>
  <circle cx="225" cy="212" r="3.5" fill="#173D57"/>
  <line x1="229" y1="212" x2="280" y2="212" stroke="#173D57" stroke-width="1.6" marker-end="url(#arr)"/>

  <!-- Node 30 -->
  <rect x="284" y="196" width="56" height="32" rx="3" fill="#E6EEF5" stroke="#173D57" stroke-width="1.5"/>
  <rect x="340" y="196" width="26" height="32" rx="3" fill="#D4E2EE" stroke="#173D57" stroke-width="1.5"/>
  <text x="312" y="217" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">30</text>
  <circle cx="353" cy="212" r="3.5" fill="#C05621"/>
  <line x1="357" y1="212" x2="412" y2="212" stroke="#C05621" stroke-width="2" marker-end="url(#arr-accent)"/>
  <text x="385" y="203" font-size="9.5" font-weight="700" fill="#C05621" text-anchor="middle">new link</text>

  <!-- Node 40 -->
  <rect x="416" y="196" width="56" height="32" rx="3" fill="#FDEBD0" stroke="#C05621" stroke-width="1.5"/>
  <rect x="472" y="196" width="26" height="32" rx="3" fill="#FAD7A0" stroke="#C05621" stroke-width="1.5"/>
  <text x="444" y="217" font-size="12" font-weight="700" fill="#9C4221" text-anchor="middle">40</text>
  <line x1="472" y1="196" x2="498" y2="228" stroke="#C05621" stroke-width="1.2"/>
  <line x1="498" y1="196" x2="472" y2="228" stroke="#C05621" stroke-width="1.2"/>
  <text x="522" y="216" font-size="10" fill="#4A5C6D">NULL</text>

  <text x="312" y="250" font-size="10" fill="#4A5C6D" text-anchor="middle">temp</text>
  <text x="457" y="250" font-size="10" font-weight="700" fill="#C05621" text-anchor="middle">newNode (new tail)</text>
</svg>
</div>
"""


def build_dll_svg() -> str:
    """Generate a crisp 7-row SVG illustrating every doubly linked list step."""
    steps = [
        ("1. Add Song A at start", ["Song A"], None),
        ("2. Add Song B at end", ["Song A", "Song B"], None),
        ("3. Add Song C after Song A", ["Song A", "Song C", "Song B"], None),
        ("4. Delete Song B", ["Song A", "Song C"], None),
        ("5. Move next from Song A", ["Song A", "Song C"], 1),
        ("6. Add Song D at end", ["Song A", "Song C", "Song D"], 1),
        ("7. Move prev from current", ["Song A", "Song C", "Song D"], 0),
    ]
    row_h = 56
    total_h = len(steps) * row_h + 18
    parts = [
        f'<div class="svg-fig"><svg viewBox="0 0 690 {total_h}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">',
        """<defs>
          <marker id="darr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#173D57"/>
          </marker>
          <marker id="darr-prev" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#4A6B82"/>
          </marker>
        </defs>""",
    ]

    for idx, (label, nodes, cur_idx) in enumerate(steps):
        y0 = 10 + idx * row_h
        cy = y0 + 26
        # Row background stripe
        bg = "#FFFFFF" if idx % 2 == 0 else "#F1F5F9"
        parts.append(f'<rect x="4" y="{y0}" width="682" height="{row_h - 4}" rx="4" fill="{bg}" stroke="#DDE6EE" stroke-width="0.8"/>')
        parts.append(f'<text x="12" y="{cy + 4}" font-size="10" font-weight="700" fill="#173D57">{label}</text>')

        start_x = 200
        # Left NULL
        parts.append(f'<text x="{start_x - 24}" y="{cy + 4}" font-size="9" fill="#5A6C7D" text-anchor="middle">NULL</text>')
        parts.append(f'<line x1="{start_x + 2}" y1="{cy}" x2="{start_x - 10}" y2="{cy}" stroke="#4A6B82" stroke-width="1.2" marker-end="url(#darr-prev)"/>')

        node_w = 106
        gap = 34
        for n_i, name in enumerate(nodes):
            nx = start_x + 4 + n_i * (node_w + gap)
            is_cur = cur_idx == n_i
            fill_mid = "#FDEBD0" if is_cur else "#E6EEF5"
            stroke_c = "#C05621" if is_cur else "#173D57"
            text_c = "#9C4221" if is_cur else "#173D57"

            # [prev | data | next]
            parts.append(f'<rect x="{nx}" y="{cy - 13}" width="18" height="26" rx="2" fill="#D4E2EE" stroke="{stroke_c}" stroke-width="1.2"/>')
            parts.append(f'<rect x="{nx + 18}" y="{cy - 13}" width="70" height="26" fill="{fill_mid}" stroke="{stroke_c}" stroke-width="1.2"/>')
            parts.append(f'<rect x="{nx + 88}" y="{cy - 13}" width="18" height="26" rx="2" fill="#D4E2EE" stroke="{stroke_c}" stroke-width="1.2"/>')
            parts.append(f'<text x="{nx + 53}" y="{cy + 4}" font-size="10.5" font-weight="700" fill="{text_c}" text-anchor="middle">{name}</text>')

            # Dots or slashes in prev/next boxes
            if n_i == 0:
                parts.append(f'<line x1="{nx}" y1="{cy - 13}" x2="{nx + 18}" y2="{cy + 13}" stroke="{stroke_c}" stroke-width="0.9"/>')
            else:
                parts.append(f'<circle cx="{nx + 9}" cy="{cy + 4}" r="2.5" fill="#4A6B82"/>')

            if n_i == len(nodes) - 1:
                parts.append(f'<line x1="{nx + 88}" y1="{cy - 13}" x2="{nx + 106}" y2="{cy + 13}" stroke="{stroke_c}" stroke-width="0.9"/>')
            else:
                parts.append(f'<circle cx="{nx + 97}" cy="{cy - 4}" r="2.5" fill="#173D57"/>')

            # Badges above/below node
            badges = []
            if n_i == 0:
                badges.append("head")
            if n_i == len(nodes) - 1:
                badges.append("tail")
            if badges:
                parts.append(f'<text x="{nx + 53}" y="{cy - 16}" font-size="8.2" font-weight="700" fill="#173D57" text-anchor="middle">{" / ".join(badges)}</text>')
            if is_cur:
                parts.append(f'<text x="{nx + 53}" y="{cy + 23}" font-size="8.5" font-weight="700" fill="#C05621" text-anchor="middle">current</text>')

            # Arrows between consecutive nodes
            if n_i < len(nodes) - 1:
                ax1 = nx + 100
                ax2 = nx + node_w + gap - 2
                # next arrow (top)
                parts.append(f'<line x1="{ax1}" y1="{cy - 4}" x2="{ax2}" y2="{cy - 4}" stroke="#173D57" stroke-width="1.3" marker-end="url(#darr)"/>')
                # prev arrow (bottom)
                parts.append(f'<line x1="{ax2 + 8}" y1="{cy + 4}" x2="{ax1 + 6}" y2="{cy + 4}" stroke="#4A6B82" stroke-width="1.3" marker-end="url(#darr-prev)"/>')

        # Right NULL
        end_x = start_x + 4 + (len(nodes) - 1) * (node_w + gap) + node_w
        parts.append(f'<line x1="{end_x}" y1="{cy}" x2="{end_x + 14}" y2="{cy}" stroke="#173D57" stroke-width="1.2" marker-end="url(#darr)"/>')
        parts.append(f'<text x="{end_x + 30}" y="{cy + 4}" font-size="9" fill="#5A6C7D" text-anchor="middle">NULL</text>')

    parts.append("</svg></div>")
    return "\n".join(parts)


SVG_Q3B = """
<div class="svg-fig">
<svg viewBox="0 0 680 295" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">
  <!-- Left Panel: Strict BST (Unique Keys) -->
  <rect x="8" y="8" width="318" height="278" rx="5" fill="#FFFFFF" stroke="#BBC7D2" stroke-width="1"/>
  <text x="167" y="28" font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">Primary: Strict BST (Unique Keys)</text>
  <text x="167" y="42" font-size="9" fill="#4A5C6D" text-anchor="middle">Duplicates E, N, C, E ignored (L &lt; Node &lt; R)</text>

  <!-- Edges (Left panel) -->
  <line x1="115" y1="74" x2="205" y2="118" stroke="#173D57" stroke-width="1.6"/>
  <line x1="205" y1="118" x2="145" y2="164" stroke="#173D57" stroke-width="1.6"/>
  <line x1="205" y1="118" x2="265" y2="164" stroke="#173D57" stroke-width="1.6"/>
  <line x1="145" y1="164" x2="95" y2="210" stroke="#173D57" stroke-width="1.6"/>
  <line x1="95" y1="210" x2="55" y2="256" stroke="#173D57" stroke-width="1.6"/>

  <!-- Nodes (Left panel) -->
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.6">
    <circle cx="115" cy="74" r="16"/>
    <circle cx="205" cy="118" r="16"/>
    <circle cx="145" cy="164" r="16"/>
    <circle cx="265" cy="164" r="16"/>
    <circle cx="95" cy="210" r="16"/>
    <circle cx="55" cy="256" r="16"/>
  </g>
  <g font-size="12.5" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="115" y="79">C</text>
    <text x="205" y="123">O</text>
    <text x="145" y="169">N</text>
    <text x="265" y="169">R</text>
    <text x="95" y="215">F</text>
    <text x="55" y="261">E</text>
  </g>
  <text x="167" y="92" font-size="8.5" fill="#4A6B82">R</text>
  <text x="168" y="138" font-size="8.5" fill="#4A6B82">L</text>
  <text x="241" y="138" font-size="8.5" fill="#4A6B82">R</text>
  <text x="113" y="185" font-size="8.5" fill="#4A6B82">L</text>
  <text x="68" y="232" font-size="8.5" fill="#4A6B82">L</text>

  <!-- Right Panel: Alternative BST (Duplicates in Right Subtree >=) -->
  <rect x="338" y="8" width="334" height="278" rx="5" fill="#FFFFFF" stroke="#BBC7D2" stroke-width="1"/>
  <text x="505" y="28" font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">Alternative: Duplicates Placed Right (&gt;=)</text>
  <text x="505" y="42" font-size="9" fill="#4A5C6D" text-anchor="middle">Amber nodes denote duplicate insertions (E, N, C, E)</text>

  <!-- Edges (Right panel) -->
  <line x1="450" y1="68" x2="555" y2="104" stroke="#173D57" stroke-width="1.5"/>
  <line x1="555" y1="104" x2="495" y2="140" stroke="#173D57" stroke-width="1.5"/>
  <line x1="555" y1="104" x2="625" y2="140" stroke="#173D57" stroke-width="1.5"/>
  <line x1="495" y1="140" x2="440" y2="176" stroke="#173D57" stroke-width="1.5"/>
  <line x1="495" y1="140" x2="545" y2="176" stroke="#C05621" stroke-width="1.5" stroke-dasharray="3,2"/>
  <line x1="440" y1="176" x2="395" y2="212" stroke="#173D57" stroke-width="1.5"/>
  <line x1="395" y1="212" x2="365" y2="248" stroke="#C05621" stroke-width="1.5" stroke-dasharray="3,2"/>
  <line x1="395" y1="212" x2="430" y2="248" stroke="#C05621" stroke-width="1.5" stroke-dasharray="3,2"/>
  <line x1="430" y1="248" x2="468" y2="270" stroke="#C05621" stroke-width="1.5" stroke-dasharray="3,2"/>

  <!-- Primary Nodes (Right panel) -->
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.5">
    <circle cx="450" cy="68" r="13"/>
    <circle cx="555" cy="104" r="13"/>
    <circle cx="495" cy="140" r="13"/>
    <circle cx="625" cy="140" r="13"/>
    <circle cx="440" cy="176" r="13"/>
    <circle cx="395" cy="212" r="13"/>
  </g>
  <!-- Duplicate Nodes (Right panel) -->
  <g fill="#FDEBD0" stroke="#C05621" stroke-width="1.5">
    <circle cx="545" cy="176" r="13"/>
    <circle cx="365" cy="248" r="13"/>
    <circle cx="430" cy="248" r="13"/>
    <circle cx="468" cy="270" r="13"/>
  </g>
  <g font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="450" y="72">C</text>
    <text x="555" y="108">O</text>
    <text x="495" y="144">N</text>
    <text x="625" y="144">R</text>
    <text x="440" y="180">F</text>
    <text x="395" y="216">E</text>
  </g>
  <g font-size="11" font-weight="700" fill="#9C4221" text-anchor="middle">
    <text x="545" y="180">N</text>
    <text x="365" y="252">C</text>
    <text x="430" y="252">E</text>
    <text x="468" y="274">E</text>
  </g>
</svg>
</div>
"""


SVG_Q3C = """
<div class="svg-fig">
<svg viewBox="0 0 680 325" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">
  <!-- Panel 1: treeA -->
  <rect x="8" y="8" width="142" height="120" rx="5" fill="#FFFFFF" stroke="#BBC7D2" stroke-width="1"/>
  <text x="79" y="26" font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">treeA</text>
  <line x1="79" y1="54" x2="46" y2="96" stroke="#173D57" stroke-width="1.5"/>
  <line x1="79" y1="54" x2="112" y2="96" stroke="#173D57" stroke-width="1.5"/>
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.5">
    <circle cx="79" cy="54" r="14"/>
    <circle cx="46" cy="96" r="14"/>
    <circle cx="112" cy="96" r="14"/>
  </g>
  <g font-size="11.5" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="79" y="58">1</text>
    <text x="46" y="100">2</text>
    <text x="112" y="100">3</text>
  </g>

  <!-- Panel 2: treeB -->
  <rect x="8" y="138" width="242" height="178" rx="5" fill="#FFFFFF" stroke="#BBC7D2" stroke-width="1"/>
  <text x="129" y="156" font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">treeB</text>
  <line x1="138" y1="180" x2="86" y2="216" stroke="#173D57" stroke-width="1.5"/>
  <line x1="138" y1="180" x2="190" y2="216" stroke="#173D57" stroke-width="1.5"/>
  <line x1="86" y1="216" x2="54" y2="254" stroke="#173D57" stroke-width="1.5"/>
  <line x1="54" y1="254" x2="32" y2="292" stroke="#173D57" stroke-width="1.5"/>
  <line x1="54" y1="254" x2="76" y2="292" stroke="#173D57" stroke-width="1.5"/>
  <line x1="190" y1="216" x2="162" y2="254" stroke="#173D57" stroke-width="1.5"/>
  <line x1="190" y1="216" x2="218" y2="254" stroke="#173D57" stroke-width="1.5"/>
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.5">
    <circle cx="138" cy="180" r="13"/>
    <circle cx="86" cy="216" r="13"/>
    <circle cx="190" cy="216" r="13"/>
    <circle cx="54" cy="254" r="13"/>
    <circle cx="32" cy="292" r="13"/>
    <circle cx="76" cy="292" r="13"/>
    <circle cx="162" cy="254" r="13"/>
    <circle cx="218" cy="254" r="13"/>
  </g>
  <g font-size="10.5" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="138" y="184">9</text>
    <text x="86" y="220">10</text>
    <text x="190" y="220">8</text>
    <text x="54" y="258">2</text>
    <text x="32" y="296">5</text>
    <text x="76" y="296">3</text>
    <text x="162" y="258">6</text>
    <text x="218" y="258">7</text>
  </g>

  <!-- Panel 3: myTree (combined) -->
  <rect x="262" y="8" width="410" height="308" rx="5" fill="#FFFFFF" stroke="#173D57" stroke-width="1.3"/>
  <text x="467" y="28" font-size="12" font-weight="700" fill="#173D57" text-anchor="middle">myTree (4, treeA, treeB)</text>

  <!-- Subtle subtree highlights -->
  <rect x="278" y="86" width="128" height="92" rx="6" fill="#F7F9FC" stroke="#BBC7D2" stroke-width="1" stroke-dasharray="4,3"/>
  <text x="342" y="172" font-size="9" font-weight="700" fill="#4A6B82" text-anchor="middle">left subtree: treeA</text>
  <rect x="418" y="86" width="242" height="218" rx="6" fill="#F7F9FC" stroke="#BBC7D2" stroke-width="1" stroke-dasharray="4,3"/>
  <text x="598" y="295" font-size="9" font-weight="700" fill="#4A6B82" text-anchor="middle">right subtree: treeB</text>

  <!-- Root 4 edges -->
  <line x1="450" y1="60" x2="342" y2="108" stroke="#173D57" stroke-width="1.8"/>
  <line x1="450" y1="60" x2="544" y2="108" stroke="#173D57" stroke-width="1.8"/>

  <!-- treeA edges inside myTree -->
  <line x1="342" y1="108" x2="306" y2="148" stroke="#173D57" stroke-width="1.5"/>
  <line x1="342" y1="108" x2="378" y2="148" stroke="#173D57" stroke-width="1.5"/>

  <!-- treeB edges inside myTree -->
  <line x1="544" y1="108" x2="490" y2="152" stroke="#173D57" stroke-width="1.5"/>
  <line x1="544" y1="108" x2="598" y2="152" stroke="#173D57" stroke-width="1.5"/>
  <line x1="490" y1="152" x2="458" y2="200" stroke="#173D57" stroke-width="1.5"/>
  <line x1="458" y1="200" x2="434" y2="248" stroke="#173D57" stroke-width="1.5"/>
  <line x1="458" y1="200" x2="482" y2="248" stroke="#173D57" stroke-width="1.5"/>
  <line x1="598" y1="152" x2="566" y2="200" stroke="#173D57" stroke-width="1.5"/>
  <line x1="598" y1="152" x2="630" y2="200" stroke="#173D57" stroke-width="1.5"/>

  <!-- Root 4 -->
  <circle cx="450" cy="60" r="16" fill="#173D57" stroke="#173D57" stroke-width="1.6"/>
  <text x="450" y="65" font-size="12.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">4</text>

  <!-- treeA nodes -->
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.5">
    <circle cx="342" cy="108" r="14"/>
    <circle cx="306" cy="148" r="14"/>
    <circle cx="378" cy="148" r="14"/>
  </g>
  <g font-size="11.5" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="342" y="112">1</text>
    <text x="306" y="152">2</text>
    <text x="378" y="152">3</text>
  </g>

  <!-- treeB nodes -->
  <g fill="#E6EEF5" stroke="#173D57" stroke-width="1.5">
    <circle cx="544" cy="108" r="14"/>
    <circle cx="490" cy="152" r="14"/>
    <circle cx="598" cy="152" r="14"/>
    <circle cx="458" cy="200" r="14"/>
    <circle cx="434" cy="248" r="14"/>
    <circle cx="482" cy="248" r="14"/>
    <circle cx="566" cy="200" r="14"/>
    <circle cx="630" cy="200" r="14"/>
  </g>
  <g font-size="11" font-weight="700" fill="#173D57" text-anchor="middle">
    <text x="544" y="112">9</text>
    <text x="490" y="156">10</text>
    <text x="598" y="156">8</text>
    <text x="458" y="204">2</text>
    <text x="434" y="252">5</text>
    <text x="482" y="252">3</text>
    <text x="566" y="204">6</text>
    <text x="630" y="204">7</text>
  </g>
</svg>
</div>
"""

SVG_MAP = {
    "@@SVG_Q2C@@": SVG_Q2C,
    "@@SVG_Q2D@@": build_dll_svg(),
    "@@SVG_Q3B@@": SVG_Q3B,
    "@@SVG_Q3C@@": SVG_Q3C,
}


def format_math(text: str) -> str:
    def repl(match):
        expr = match.group(1)
        expr = expr.replace(r"\rightarrow", "&rarr;")
        expr = expr.replace(r"\times", "&times;")
        expr = expr.replace(r"\log_2", "log<sub>2</sub>").replace(r"\log", "log")
        expr = expr.replace(r"\le", "&le;").replace(r"\ge", "&ge;")
        expr = expr.replace(r"\{", "{").replace(r"\}", "}")
        expr = expr.replace("<", "&lt;").replace(">", "&gt;")
        expr = expr.replace("n^2", "<em>n</em><sup>2</sup>")
        expr = re.sub(r"\bn\b", "<em>n</em>", expr)
        expr = re.sub(r"\bi\b", "<em>i</em>", expr)
        return f'<span class="math">{expr}</span>'

    return re.sub(r"\$([^$]+)\$", repl, text)


raw_md = MD_PATH.read_text(encoding="utf-8")
body_lines = raw_md.splitlines()
start_idx = next(i for i, line in enumerate(body_lines) if line.startswith("## Question 1"))
body_md = "\n".join(body_lines[start_idx:])
body_md = format_math(body_md)

# Split by Question sections (each ## Question N starts on a fresh page)
sections = re.split(r"(?=\n## Question \d+)", "\n" + body_md)
sections = [s.strip() for s in sections if s.strip()]

rendered_sections = []
for idx, sec in enumerate(sections):
    html_part = markdown.markdown(sec, extensions=["tables", "sane_lists"])
    for key, svg_html in SVG_MAP.items():
        html_part = html_part.replace(f"<p>{key}</p>", svg_html)
    html_part = re.sub(
        r"<p><em>((?:Table|Figure)\s+\d+\..*?)</em></p>",
        r'<p class="caption">\1</p>',
        html_part,
    )
    cls = "section-break" if idx > 0 else ""
    rendered_sections.append(f'<div class="report-section {cls}">{html_part}</div>')

body_html = "\n".join(rendered_sections)

cover_html = """
<section class="cover-page">
  <div class="cover-accent"></div>
  <p class="cover-label">SEP TO DEC 2026 &nbsp;|&nbsp; TEST (20%)</p>
  <h1 class="cover-title">Algorithms &amp; Complexity</h1>
  <p class="cover-subtitle">Complete Worked Solutions for Stacks, Linked Lists, Binary Trees, Binary Search Trees, and Graph Traversals</p>

  <div class="cover-block">
    <p class="block-heading">Course Details</p>
    <p class="block-line"><strong>Course Name:</strong> Algorithms and Complexity</p>
    <p class="block-line"><strong>Course Code:</strong> BCL1313</p>
    <p class="block-line"><strong>Programme:</strong> Bachelor of Computer Science (Hons)</p>
    <p class="block-line"><strong>Institution:</strong> SEGi University</p>
    <p class="block-line"><strong>Total Marks:</strong> 100 Marks (Questions 1 to 4, 25 Marks Each)</p>
  </div>

  <div class="cover-block">
    <p class="block-heading">Candidate Details</p>
    <p class="block-line"><strong>Student Name:</strong> Chan Jing Yi</p>
    <p class="block-line"><strong>Student ID:</strong> SUOL2500321</p>
    <p class="block-line"><strong>Date:</strong> 12 December 2026</p>
  </div>
</section>
"""

css = """
* { box-sizing: border-box; }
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
  padding-top: 28mm;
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
.section-break { page-break-before: always; }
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
  margin: 16px 0 7px 0;
  font-size: 12.5pt;
  font-weight: 700;
  color: #173d57;
  page-break-after: avoid;
}
h4 {
  margin: 11px 0 4px 0;
  font-size: 11pt;
  font-weight: 700;
  color: #244b66;
  page-break-after: avoid;
}
p {
  margin: 0 0 9px 0;
  text-align: justify;
}
ol, ul {
  margin: 4px 0 10px 0;
  padding-left: 20px;
}
li {
  margin-bottom: 4px;
}
code {
  font-family: "Menlo", "Courier New", monospace;
  font-size: 9.6pt;
  background: #f2f5f8;
  border: 1px solid #dce4ec;
  border-radius: 3px;
  padding: 0.5px 3.5px;
  color: #173d57;
}
.math {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 10.8pt;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 6px 0;
  font-size: 9.4pt;
  line-height: 1.35;
  page-break-inside: avoid;
}
thead th {
  background: #173d57;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 6px 8px;
  border: 1px solid #173d57;
}
tbody td {
  padding: 5px 8px;
  border: 1px solid #bbc7d2;
  vertical-align: top;
}
tbody tr:nth-child(even) {
  background: #f7f9fc;
}
table th[style*="center"], table td[style*="center"] {
  text-align: center;
}
.svg-fig {
  margin: 10px 0 4px 0;
  padding: 8px;
  background: #f7f9fc;
  border: 1px solid #bbc7d2;
  border-radius: 4px;
  text-align: center;
  page-break-inside: avoid;
}
.caption {
  margin: 5px 0 12px 0;
  font-size: 9.2pt;
  font-style: italic;
  color: #465767;
  text-align: center;
  page-break-before: avoid;
}
hr {
  border: none;
  border-top: 1px solid #d5dfe8;
  margin: 14px 0;
}
"""

full_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{STEM}</title>
<style>{css}</style>
</head>
<body>
{cover_html}
{body_html}
</body>
</html>
"""

HTML_PATH.write_text(full_html, encoding="utf-8")

header_tpl = """
<div style="width:100%;font-family:Arial,Helvetica,sans-serif;font-size:8.5pt;color:#4a5c6d;padding:0 20mm;display:flex;justify-content:space-between;border-bottom:0.5pt solid #b8c7d3;padding-bottom:3pt;">
  <span>BCL1313 Algorithms and Complexity</span>
  <span>Test (20%)</span>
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
