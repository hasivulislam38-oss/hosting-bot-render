#!/usr/bin/env python3
"""security_guard.py - scans Python sources for hidden backdoor patterns.

Detects the kinds of payload that were found in this project before:
  * exec(compile(...)) on decoded data
  * base64 + zlib + XOR chains
  * hard-coded Telegram bot tokens

String literals are stripped before matching code patterns, so regex
tables and documentation do not raise false alarms - only real code does.
(A determined attacker can still evade a text scanner; treat this as one
layer, not a sandbox.)

Usage:
    python3 security_guard.py [file ...]     # default: main.py
Exit code 0 = clean, 1 = suspicious code found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

CODE_PATTERNS = [
    (
        "obfuscated exec",
        re.compile(r"exec\s*\(\s*compile\s*\("),
        "exec(compile(...)) runs hidden code - review this line.",
    ),
    (
        "base64 + zlib decode chain",
        re.compile(r"b64decode[\s\S]{0,400}?decompress"),
        "Decoding a blob then decompressing it is a common way to hide a payload.",
    ),
    (
        "XOR with key material",
        re.compile(r"\^\s*\w*(seed|key|_k)\w*\s*\[\s*\w+\s*(&\s*31)?\s*\]"),
        "XOR loops are used to decrypt hidden code.",
    ),
]

TOKEN_RE = re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{33}\b")

_STR_LIT = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')


def strip_strings(text: str) -> str:
    """Blank out string literals, keeping line structure intact."""
    def repl(m: re.Match) -> str:
        return " " * (m.end() - m.start())
    return _STR_LIT.sub(repl, text)


def scan(path: Path) -> list[str]:
    findings: list[str] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [f"{path}: cannot read: {exc}"]
    lines = text.splitlines()
    code = strip_strings(text)
    for label, rx, why in CODE_PATTERNS:
        for match in rx.finditer(code):
            line_no = code.count("\n", 0, match.start()) + 1
            findings.append(
                f"{path}:{line_no}: [{label}] {why}\n    {lines[line_no - 1].strip()[:160]}")
    for match in TOKEN_RE.finditer(text):
        line_no = text.count("\n", 0, match.start()) + 1
        line = lines[line_no - 1].strip()
        if "environ" in line or "ALLOW" in line or re.match(r"^#", line):
            continue
        findings.append(
            f"{path}:{line_no}: [hard-coded Telegram bot token] "
            f"A bot token in source code is a secret leak; use an env var instead.\n"
            f"    {line[:160]}")
    return findings


def main(argv: list[str]) -> int:
    targets = [Path(a) for a in argv[1:]] or [Path("main.py")]
    all_findings: list[str] = []
    for t in targets:
        if t.exists():
            all_findings += scan(t)
        else:
            all_findings.append(f"{t}: not found")
    if all_findings:
        print("SUSPICIOUS CODE FOUND:\n")
        print("\n".join(all_findings))
        print("\nDo NOT deploy until every finding is understood.")
        return 1
    print(f"clean: {', '.join(str(t) for t in targets)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
