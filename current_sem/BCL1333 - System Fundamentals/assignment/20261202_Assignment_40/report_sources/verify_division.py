import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    ("Exact division", "20\n4\n", "Division result: 5.0"),
    ("Fractional division", "7\n2\n", "Division result: 3.5"),
    ("Zero divisor", "15\n0\n", "Error: Division by zero is not allowed."),
    ("Letters", "8\nabc\n", "Error: Enter a whole number in the Java int range."),
    ("Decimal token", "2.5\n3\n", "Error: Enter a whole number in the Java int range."),
    ("Integer boundary", "-2147483648\n-1\n", "Division result: 2.147483648E9"),
    ("Missing divisor", "8\n", "Error: Input ended before two integers were entered."),
]

STARTER = """import java.util.Scanner;

public class DivisionProgram {
    public static void main(String[] args) {
        Scanner input = new Scanner(System.in);
        int numerator;
        int denominator;

        System.out.print("Enter the first integer: ");
        numerator = input.nextInt();

        System.out.print("Enter the second integer: ");
        denominator = input.nextInt();

        if (denominator = 0) {
            System.out.println("Error: Division by zero is not allowed.");
        } else {
            double result = numerator / denominator;
            System.out.println("Division result: " + result);
        }
    }
}
"""


def verify():
    with TemporaryDirectory() as build_dir:
        build = Path(build_dir)
        starter_file = build / "DivisionProgram.java"
        starter_file.write_text(STARTER, encoding="utf-8")
        env = {**os.environ, "LC_ALL": "C"}
        starter = subprocess.run(
            ["javac", starter_file.name],
            cwd=build,
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if starter.returncode == 0 or "int cannot be converted to boolean" not in starter.stderr:
            raise RuntimeError(starter.stderr)
        subprocess.run(
            ["javac", "-d", build, ROOT / "DivisionProgram.java"],
            timeout=15,
            check=True,
        )
        results = []
        for label, entered, expected in CASES:
            run = subprocess.run(
                ["java", "-cp", build, "DivisionProgram"],
                input=entered,
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
            output = run.stdout.removeprefix("Enter the first integer (numerator): ")
            output = output.removeprefix("Enter the second integer (divisor): ").strip()
            if run.stderr or output != expected:
                raise RuntimeError(f"{label}: {run.stdout!r} {run.stderr!r}")
            results.append((label, entered, expected, output))
        return starter.stderr.strip(), results


def table(results):
    rows = [
        "| Case | Input | Expected output | Actual output | Result |",
        "| --- | --- | --- | --- | --- |",
    ]
    for label, entered, expected, actual in results:
        shown = ", ".join(entered.splitlines())
        if label == "Missing divisor":
            shown += ", EOF"
        rows.append(f"| {label} | {shown} | {expected} | {actual} | Pass |")
    return "\n".join(rows)


if __name__ == "__main__":
    diagnostic, results = verify()
    print(diagnostic)
    print()
    print(table(results))
