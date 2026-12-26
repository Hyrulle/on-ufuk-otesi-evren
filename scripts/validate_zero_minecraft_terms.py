#!/usr/bin/env python3
"""
validate_zero_minecraft_terms.py
================================
Ensures zero immersion-breaking Minecraft game-mechanic terminology leaks into
the dark-fantasy / arcane-sci-fi worldbook, gazetteer JSON, HTML, JS, or prose scripts.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BANNED_PHRASES = [
    "minecraft",
    "chunk-ban",
    "chunks",
    "chunk",
    "yığın-kilidi",
    "yığın kilidi",
    "yığın-kilit",
    "yığın kayması",
    "yığın kaymaları",
    "yığın adresleme",
    "yığın yenilenme",
    "yığın sınırlarını",
    "16×16",
    "16x16",
    "16 × 16",
    "kızıltaş",
    "redstone",
    "balçık planör",
    "balçık-piston",
    "balçık makineleri",
    "balçık-ve-bal",
    "bal-bloğu",
    "bal bloğu",
    "slime-glider",
    "slime",
    "ruh kumu",
    "ruh-kumu",
    "ruh-kumlu",
    "tuzak kapısı",
    "tuzak kapısının",
    "tuzak kapısına",
    "basınç plakası",
    "basınç plakasının",
    "arı kovanı",
    "zırh askısı",
    "zırh askısını",
    "fırın bloğu",
    "fırın dizisi",
    "yazılı levha",
    "tabela",
    "boyutsal sandık",
    "boyutsal sandıklar",
    "havai fişek",
    "olta şamandırası",
    "olta-sinyalli",
    "kırıktaş",
    "cobble",
    "ağlayan-obsidyen",
    "ağlayan obsidyen",
    "crying-obsidian",
    "prizmarin",
    "prismarine",
    "takas-canavarı",
    "takas-canavarlarının",
    "sınav odaları",
    "sınav mahzeni",
    "spawner",
    "32-bit",
    "ieee-754",
    "mantissa",
    "nan-coordinate",
    "y = 320",
    "y=320",
    "y = 319",
    "y = -50",
    "y=-50",
    "y = -54",
    "y = 1000",
    "tick-accelerator",
    "harita karosu",
    "harita karolarıyla",
    "blok-blok",
    "blok-kırma",
    "blokluk",
    "16-block",
    "ender",
    "gürz",
    "köylü",
    "köylüler",
    "köylülerin",
]

PATTERN = re.compile(
    r"(?<![^\W_])(" + "|".join(re.escape(p) for p in sorted(BANNED_PHRASES, key=len, reverse=True)) + r")(?![^\W_])",
    re.IGNORECASE,
)

# Standalone NaN (case-sensitive to avoid Turkish words like 'inan')
NAN_RE = re.compile(r"(?<![^\W_])NaN(?![^\W_])")

# Also catch inflected Turkish stems like kızıltaşlı, bloklarını, balçıkla, etc.
STEM_RE = re.compile(
    r"(?<![^\W_])(kızıltaş\w*|prizmarin\w*|kırıktaş\w*|balçık\w*|tabela\w*|tuzak\s+kapıs\w*|arı\s+kovan\w*|zırh\s+askıs\w*|fırın\s+bloğ\w*|ruh\s+kum\w*|havai\s+fişek\w*|olta\s+şamandıra\w*|sınav\s+oda\w*|yığın-kilid\w*|takas-canavar\w*|ender\w*|gürz\w*|spawner\w*|redstone\w*|slime\w*|cobble\w*|prismarine\w*|minecraft\w*)",
    re.IGNORECASE,
)

# Ignore JS/code tokens inside variable/attribute names only when exact technical identifiers appear
IGNORE_LINE_SUBSTRS = (
    "isNaN(",
    "Number.isNaN",
    "validate_zero_minecraft_terms",
    "PALETTE[\"prismarine\"]",
    "BANNED_PHRASES",
    "\"ender\"",
)


def scan_text(text: str, source_name: str):
    findings = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        line = re.sub(r"data:image/[a-zA-Z0-9+.-]+;base64,[A-Za-z0-9+/=]+", "DATA_URI_IMAGE", line)
        if any(tok in line for tok in IGNORE_LINE_SUBSTRS):
            continue
        # Skip pure JS/Python code comment lines if they only discuss CSS/code, no - keep strict!
        hits = []
        for m in PATTERN.finditer(line):
            hits.append(m.group(0))
        for m in STEM_RE.finditer(line):
            hits.append(m.group(0))
        for m in NAN_RE.finditer(line):
            hits.append(m.group(0))
        seen = set()
        for h in hits:
            kl = h.lower()
            if kl in seen:
                continue
            # Allow genuine Turkish words like 'ender' (rare) only? No, plan explicitly bans 'ender' token!
            # Allow 'gürz' ONLY if it is part of 'Fırtına Gürzü'? Wait: plan says:
            # Fırtına Gürzü -> Graviton Çekici / Çekim-Çekirdekli Fırtına Gürzü; actually avoid raw 'gürz' check?
            # Let's keep 'gürz' strict or replace every gürz with 'Graviton Çekici' / 'Aether Çekici' so immersion is 100% pure!
            seen.add(kl)
            findings.append((source_name, lineno, h, line.strip()[:140]))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", help="Files or directories to scan")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        dirty = [
            "Bu zindan bir chunk-ban ve 16x16 tabela ile korunuyor.",
            "Kızıltaş pistonlar ve balçık planörleri kullanıldı.",
            "IEEE-754 mantissa taşması Y=320 yüksekliğinde NaN üretir.",
            "Ağlayan-obsidyen duvarların ardında prizmarin tapınak ve fırın dizisi vardır.",
        ]
        clean = [
            "Bu kale Uzay-Yoğunluğu Kilidi ve kuantum rün silindirleriyle korunuyor.",
            "Kızıl-aether iletkenleri ve iyon-yelkenli boşluk planörleri kullanıldı.",
            "Kuantum uzay-adımı ayrışması stratosfer tavanında (12.000 m) tanımsız boşluk tekilliği üretir.",
            "Mor-damarlı obsidyen duvarların ardında akuamarin-kuvars tapınak ve rezonans çekirdeği vardır.",
        ]
        for s in dirty:
            assert scan_text(s, "dirty"), f"Failed to flag dirty: {s}"
        for s in clean:
            res = scan_text(s, "clean")
            assert not res, f"False positive on clean: {s} -> {res}"
        print("SELF-TEST PASSED: 4/4 dirty Minecraft samples caught, 4/4 fantasy/sci-fi samples clean.")

    exts = {".md", ".json", ".html", ".js", ".py"}
    all_findings = []
    scanned = 0
    for raw in args.paths:
        p = Path(raw)
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in exts]
        for f in files:
            if f.name == "validate_zero_minecraft_terms.py":
                continue
            scanned += 1
            txt = f.read_text(encoding="utf-8", errors="ignore")
            all_findings.extend(scan_text(txt, str(f)))

    if all_findings:
        print(f"FAILED MINECRAFT-TERM AUDIT: {len(all_findings)} violation(s) across {scanned} file(s):")
        for src, ln, tok, snip in all_findings[:80]:
            print(f"  {src}:{ln} -> '{tok}' | {snip}")
        sys.exit(1)
    print(f"PASSED MINECRAFT-TERM AUDIT: 0 violations across {scanned} file(s)!")


if __name__ == "__main__":
    main()
