#!/usr/bin/env python3
"""test_public_compliance.py — Trezor Mint Kit public legal invariants.
MIT LICENSE present; NOTICE intact (Apache-2.0 attribution preserved);
no stale org links; README carries disclosure/privacy/trademark/NFA sections.
Run: python3 tests/test_public_compliance.py
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
FAILS, PASSES = [], []
def check(name, cond, detail=""):
    (PASSES if cond else FAILS).append(f"{name}{(' — ' + detail) if detail and not cond else ''}")

lic = (ROOT/"LICENSE").read_text() if (ROOT/"LICENSE").is_file() else ""
check("LICENSE is MIT", "MIT License" in lic and "Permission is hereby granted" in lic)
check("LICENSE copyright line", bool(re.search(r"Copyright \(c\)\s*\d{4}", lic)))

notice = (ROOT/"NOTICE").read_text() if (ROOT/"NOTICE").is_file() else ""
check("NOTICE preserved (Apache-2.0 attribution)", "Apache-2.0" in notice and "solana-remote-wallet" in notice)

rd = (ROOT/"README.md").read_text()
check("README no stale org links", "agi-digital-dot" not in rd)
check("README MIT section", "MIT License" in rd)
check("README trademark notice", "SatoshiLabs" in rd and "not affiliated" in rd)
check("README AI disclosure", "AI assistance" in rd and "reviewed" in rd)
check("README privacy", "collects nothing" in rd)
check("README not-financial-advice", "Not financial advice" in rd.lower() or "not financial advice" in rd.lower())

SECRET = re.compile(r"(api[_-]?key|secret|password|mnemonic|seed\s*phrase|private[_-]?key)\s*[:=]\s*[\"\'][A-Za-z0-9_\-/+=.]{12,}", re.I)
for rel in ("README.md", "TUTORIAL.md", "NOTICE", "build.sh", "metadata/token.json"):
    p = ROOT/rel
    check(f"no secrets in {rel}", not SECRET.search(p.read_text(errors="ignore")))

# --- images/links: local targets must exist in-repo (logo-404 bug, Oct 2026) ---
for src in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", rd) + re.findall(r'<img[^>]+src="([^"]+)"', rd):
    if src.startswith(("http://", "https://", "#")):
        continue
    target = src.split("#")[0]
    check(f"local image exists: {target}", (ROOT/target).is_file())

print(f"PASS {len(PASSES)} / FAIL {len(FAILS)}")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
