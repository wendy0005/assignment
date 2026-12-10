"""Run clinic_queue_system interactively via PTY and capture crisp terminal screenshots."""
from pathlib import Path
import html
import os
import pty
import select
import subprocess
import time

ROOT = Path(__file__).resolve().parent.parent
SOURCES = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(exist_ok=True)
BINARY = SOURCES / "clinic_queue_system"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Deterministic (prompt_to_wait_for, text_to_type) sequence
INTERACTIONS = [
    # Action 1: Add Normal Patient (N001)
    ("Select an option (1-4): ", "1"),
    ("Enter Patient Name: ", "Daniel Tan"),
    ("Enter Patient Age (0-120): ", "29"),
    ("Enter Gender (M = Male, F = Female, O = Other): ", "M"),
    ("Enter service option (1-4): ", "1"),

    # Action 2: Add Senior Citizen Priority Patient (P001)
    ("Select an option (1-4): ", "1"),
    ("Enter Patient Name: ", "Ahmad Salleh"),
    ("Enter Patient Age (0-120): ", "68"),
    ("Enter Gender (M = Male, F = Female, O = Other): ", "M"),
    ("Enter service option (1-4): ", "2"),

    # Action 3: Add Pregnant Priority Patient (P002)
    ("Select an option (1-4): ", "1"),
    ("Enter Patient Name: ", "Siti Farah"),
    ("Enter Patient Age (0-120): ", "28"),
    ("Enter Gender (M = Male, F = Female, O = Other): ", "F"),
    ("Is the patient pregnant? (Y/N): ", "Y"),
    ("Enter service option (1-4): ", "1"),

    # Action 4: Add Second Normal Patient (N002)
    ("Select an option (1-4): ", "1"),
    ("Enter Patient Name: ", "Nurul Aina"),
    ("Enter Patient Age (0-120): ", "34"),
    ("Enter Gender (M = Male, F = Female, O = Other): ", "F"),
    ("Is the patient pregnant? (Y/N): ", "N"),
    ("Enter service option (1-4): ", "3"),

    # Action 5: Display Current Queue (2 Priority + 2 Normal)
    ("Select an option (1-4): ", "3"),

    # Action 6-8: Serve P001, Serve P002, Serve N001
    ("Select an option (1-4): ", "2"),
    ("Select an option (1-4): ", "2"),
    ("Select an option (1-4): ", "2"),

    # Action 9: Display Remaining Queue (only N002 left)
    ("Select an option (1-4): ", "3"),

    # Action 10: Serve final patient N002
    ("Select an option (1-4): ", "2"),

    # Action 11: Attempt Serve on empty queues
    ("Select an option (1-4): ", "2"),

    # Action 12: Invalid menu inputs (9 and abc), then Exit (4)
    ("Select an option (1-4): ", "9"),
    ("Select an option (1-4): ", "abc"),
    ("Select an option (1-4): ", "4"),
]


def read_until_fresh(fd: int, needle: str, timeout: float = 5.0) -> str:
    """Read strictly new bytes from fd until needle appears."""
    buf = ""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try:
                chunk = os.read(fd, 4096).decode("utf-8", errors="replace")
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
            if needle in buf:
                return buf
    return buf


def drain_all(fd: int, timeout: float = 2.0) -> str:
    buf = ""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try:
                chunk = os.read(fd, 4096).decode("utf-8", errors="replace")
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
        elif buf:
            break
    return buf


def run_pty_session() -> str:
    master_fd, slave_fd = pty.openpty()
    proc = subprocess.Popen(
        [str(BINARY)],
        stdin=slave_fd,
        stdout=slave_fd,
        stderr=slave_fd,
        close_fds=True,
    )
    os.close(slave_fd)

    transcript = ""
    for prompt, answer in INTERACTIONS:
        transcript += read_until_fresh(master_fd, prompt)
        os.write(master_fd, (answer + "\n").encode("utf-8"))
        # Read the echoed line cleanly before waiting for the next prompt
        transcript += read_until_fresh(master_fd, "\n")

    transcript += drain_all(master_fd)
    proc.wait(timeout=5)
    os.close(master_fd)
    return transcript.replace("\r\n", "\n")


def render_screenshot(filename: str, title: str, text_content: str):
    lines = text_content.splitlines()
    height_px = max(260, 96 + len(lines) * 19)
    html_file = SOURCES / f"{filename}.html"
    png_file = SHOTS / f"{filename}.png"

    html_file.write_text(
        f"""<!doctype html><meta charset="utf-8"><style>
        *{{box-sizing:border-box}}
        body{{margin:0;padding:16px;background:#ffffff}}
        .term{{width:930px;border:1px solid #bbc7d2;border-radius:6px;overflow:hidden;box-shadow:0 2px 8px rgba(23,61,87,0.08)}}
        .bar{{background:#173d57;color:#ffffff;padding:9px 16px;font:600 13.5px Arial,sans-serif;letter-spacing:0.2px}}
        pre{{margin:0;padding:14px 16px;font:13px/1.42 "Menlo","Courier New",monospace;color:#1a202c;background:#f7f9fc;white-space:pre}}
        </style><div class="term"><div class="bar">{html.escape(title)}</div><pre>{html.escape(text_content)}</pre></div>""",
        encoding="utf-8",
    )
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size=962,{height_px}",
            f"--screenshot={png_file}",
            html_file.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Captured {png_file.name}: {len(lines)} lines, {png_file.stat().st_size:,} bytes")


def main():
    transcript = run_pty_session()
    (SOURCES / "demo_transcript.txt").write_text(transcript, encoding="utf-8")

    # Split cleanly at every main menu banner
    marker = "============================================================\n        CLINIC WAITING LIST - CUSTOMER QUEUE SYSTEM"
    raw_blocks = transcript.split(marker)
    blocks = [marker + b.rstrip() for b in raw_blocks[1:]]
    # blocks[0]: Add Daniel Tan (N001)
    # blocks[1]: Add Ahmad Salleh (P001)
    # blocks[2]: Add Siti Farah (P002)
    # blocks[3]: Add Nurul Aina (N002)
    # blocks[4]: Display Current Queue (2P + 2N)
    # blocks[5]: Serve P001
    # blocks[6]: Serve P002
    # blocks[7]: Serve N001
    # blocks[8]: Display Remaining Queue (0P + 1N)
    # blocks[9]: Serve N002
    # blocks[10]: Serve Empty Queue Notice
    # blocks[11]: Invalid Inputs (9, abc) + Exit Summary

    assert len(blocks) == 12, f"Expected 12 menu blocks, got {len(blocks)}"

    grouped = [
        ("01_add_normal_and_senior_priority",
         "Clinic Queue System | Adding Normal Patient (N001) & Senior Citizen Priority Patient (P001)",
         blocks[0] + "\n\n" + blocks[1]),
        ("02_add_pregnant_and_normal_patients",
         "Clinic Queue System | Adding Pregnant Priority Patient (P002) & Normal Patient (N002)",
         blocks[2] + "\n\n" + blocks[3]),
        ("03_display_current_queue",
         "Clinic Queue System | Displaying Current Priority & Normal Queues",
         blocks[4]),
        ("04_serve_priority_first_and_fifo",
         "Clinic Queue System | Serving Priority Patients First (P001, P002) Then Normal (N001)",
         blocks[5] + "\n\n" + blocks[6] + "\n\n" + blocks[7]),
        ("05_empty_queue_validation_and_exit",
         "Clinic Queue System | Remaining Queue, Empty Queue Notice, Input Validation & Exit",
         blocks[8] + "\n\n" + blocks[9] + "\n\n" + blocks[10] + "\n\n" + blocks[11]),
    ]

    for fname, title, content in grouped:
        render_screenshot(fname, title, content)


if __name__ == "__main__":
    main()
