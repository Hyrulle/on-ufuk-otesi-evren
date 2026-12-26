#!/usr/bin/env python3
"""3-Tier Zero-Character-Leak Scanner for Parallel Universe Lore, Gazetteer JSON, Map Labels, and Web Atlas."""
import argparse
import json
import re
import sys
from pathlib import Path

BLOCKLIST_PATH = Path(__file__).resolve().parent / "character_blocklist_v2.json"


def load_patterns():
    data = json.load(open(BLOCKLIST_PATH, encoding="utf-8"))
    tier1 = [t for t in data["tier1_strict_case_insensitive_tokens"] if len(t) >= 3]
    tier2 = data["tier2_proper_noun_and_mascot_bans"]

    # Unicode letter/digit boundary (still treats '_' as a separator so snake_case IDs are audited,
    # while never splitting Turkish words like 'çember' mid-word after 'ç'!)
    escaped_t1 = [re.escape(t) for t in sorted(tier1, key=len, reverse=True)]
    tier1_word_re = re.compile(r"(?<![^\W_])(" + "|".join(escaped_t1) + r")(?![^\W_])", re.IGNORECASE)

    distinctive_sub = [
        t for t in tier1
        if len(t) >= 6 and t.isalpha() and t not in {
            "hunter", "master", "shadow", "dragon", "golden", "silver", "knight", "pirate",
            "empire", "prince", "castle", "temple", "prison", "forest", "island", "portal",
            "warden", "beacon", "legend", "spirit", "memory", "architect", "chronicler"
        }
    ]
    tier1_sub_re = re.compile(
        r"(" + "|".join(re.escape(t) for t in sorted(distinctive_sub, key=len, reverse=True)) + r")",
        re.IGNORECASE,
    ) if distinctive_sub else None

    # Case-sensitive word-boundary regex for Tier-2 Capitalized Proper Nouns / Mascots / Canon Cities
    t2_variants = set()
    SNAKE_BANNED_LOWER = {"paragon", "proton", "terminus", "purgatory", "newtopia", "cindercrest", "neverworm", "treebo", "windgrove", "highwater", "polaris", "mafia", "parrotx2", "wemmbu", "flamefrags", "clownpierce", "spokeishere"}
    for w in tier2:
        t2_variants.add(w)
        t2_variants.add(w.upper())
        t2_variants.add(w.capitalize())
        if w.lower() in SNAKE_BANNED_LOWER:
            t2_variants.add(w.lower())
    tier2_re = re.compile(
        r"(?<![^\W_])(" + "|".join(re.escape(v) for v in sorted(t2_variants, key=len, reverse=True)) + r")(?![^\W_])"
    )
    return tier1_word_re, tier1_sub_re, tier2_re


def scan_text(text: str, source_name: str, tier1_word_re, tier1_sub_re, tier2_re):
    findings = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        line = re.sub(r"data:image/[a-zA-Z0-9+.-]+;base64,[A-Za-z0-9+/=]+", "DATA_URI_IMAGE", line)
        # Skip JS/CSS null keyword in code contexts (`=== null`, `= null`, `: null`, `(null)`)
        cleaned_for_t2 = re.sub(r"(?:[:=,\(\[\s])null(?=[\s;,\)\]\}]|$)", " ", line)
        for m in tier1_word_re.finditer(line):
            findings.append((source_name, lineno, "TIER1_WORD", m.group(0), line.strip()[:140]))
        if tier1_sub_re:
            for m in tier1_sub_re.finditer(line):
                # Avoid duplicating exact word match on same span
                findings.append((source_name, lineno, "TIER1_STEM", m.group(0), line.strip()[:140]))
        for m in tier2_re.finditer(cleaned_for_t2):
            tok = m.group(0)
            if tok == "NULL" and ("NOT NULL" in line or "IS NULL" in line):
                continue
            findings.append((source_name, lineno, "TIER2_PROPER", tok, line.strip()[:140]))
    # Deduplicate same (source, line, matched_lower)
    dedup = {}
    for src, ln, tier, tok, snip in findings:
        key = (src, ln, tok.lower())
        if key not in dedup:
            dedup[key] = (src, ln, tier, tok, snip)
    return list(dedup.values())


def run_self_test():
    t1w, t1s, t2 = load_patterns()
    dirty_samples = [
        "Welcome to Verdaria, hidden behind the waterfall!",
        "Built by Altman near Fort Parrot and Flame's Mesa.",
        "Beyond the void lies Serpentbound's Palace and Lakerek's statues.",
        "Prisoners escaped Proton and Terminus to reach Pickletopia.",
        "The Mafia and NULL fought Clown's army.",
        "\"id\": \"r2_paragon_vault\"",
    ]
    for s in dirty_samples:
        hits = scan_text(s, "dirty_test", t1w, t1s, t2)
        assert len(hits) > 0, f"Self-test FAILED to catch dirty sample: {s}"

    clean_samples = [
        "Ouroboria — Yılanbağı Takımadaları ve İlk Mimarların Altın Akropolü",
        "Kızıl Kanyon Kalesi, Sürgünler Çukuru ve Üç Halkalı Obsidyen Zindanı",
        "Kül grisi bazalt kayalıkları ve sönmüş volkanik kraterler (ash-gray basalt cliffs)",
        "const selectedNode = null;",
    ]
    for s in clean_samples:
        hits = scan_text(s, "clean_test", t1w, t1s, t2)
        assert len(hits) == 0, f"Self-test FALSE POSITIVE on clean sample: {s} -> {hits}"
    print("SELF-TEST PASSED: 6/6 dirty leaks caught, 4/4 clean parallel-universe samples passed (0 false positives).")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", help="Files or directories to scan")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        if not args.paths:
            return

    t1w, t1s, t2 = load_patterns()
    exts = {".md", ".json", ".html", ".svg", ".txt", ".js", ".css"}
    all_findings = []
    scanned = 0
    for raw_p in args.paths:
        p = Path(raw_p)
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in exts]
        for f in files:
            scanned += 1
            txt = f.read_text(encoding="utf-8", errors="ignore")
            all_findings.extend(scan_text(txt, str(f), t1w, t1s, t2))

    if all_findings:
        print(f"FAILED ZERO-LEAK AUDIT: {len(all_findings)} violation(s) across {scanned} file(s):")
        for src, ln, tier, tok, snip in all_findings[:60]:
            print(f"  [{tier}] {src}:{ln} -> '{tok}' | {snip}")
        sys.exit(1)
    print(f"PASSED ZERO-LEAK AUDIT: 0 violations across {scanned} file(s)!")


if __name__ == "__main__":
    main()
