#!/usr/bin/env python3
"""Deterministic copy checks for the Open Marketing Factory.

A failed check is a must-fix finding. Standard library only.

Usage:
  check_copy.py FILE [--channel NAME] [--banned PATH] [--split]
                     [--character] [--sponsored] [--json]

Exit codes: 0 = no failures, 1 = at least one failure, 2 = usage error.

What it checks, and what it does NOT:
  - length against the channel limit (characters; URLs counted as typed, except on X where each URL counts as 23)
  - banned terms from a list (whole words, case-insensitive)
  - leftover placeholders (TODO, TBD, {{field}}, [insert ...], lorem ipsum)
  - numbers or percentages in a paragraph with no link (warn: "claim may need a source")
  - http:// links (warn), links without utm_ tags (info)
  - AI disclosure when --character; ad/sponsorship label when --sponsored
  - Flesch reading ease (info only; English only)
  It does NOT judge tone, truth, or whether a link works. The reviewer does that.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LIMITS = {  # channel: (hard limit, soft/recommended limit or None)
    "x": (280, None),
    "threads": (500, None),
    "linkedin": (3000, 1300),
    "instagram": (2200, 1000),
    "facebook": (63206, 500),
    "discord": (2000, None),
    "sms": (160, None),
    "email-subject": (78, 50),
    "email-preview": (140, 90),
    "meta-title": (60, None),
    "meta-description": (160, None),
    "google-ad-headline": (30, None),
    "google-ad-description": (90, None),
}
URL_RE = re.compile(r"https?://[^\s)>\]]+", re.I)
PLACEHOLDER_RE = re.compile(r"\{\{[^}]*\}\}|\[insert[^\]]*\]|\bTODO\b|\bTBD\b|\bXXX\b|lorem ipsum", re.I)
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:%|x\b|percent\b)|\b\d{1,3}(?:,\d{3})+\b|\b\d+(?:\.\d+)?\s?(?:million|billion|k)\b", re.I)
AI_DISCLOSURE_RE = re.compile(r"\bAI[- ](?:character|generated|persona|mascot)\b|#AIcharacter|#AIgenerated|\bvirtual character\b|\bmade with AI\b", re.I)
SPONSOR_RE = re.compile(r"#ad\b|#sponsored\b|\bsponsored\b|\bpaid partnership\b|\bin partnership with\b|\badvertisement\b", re.I)
FRONT_MATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.S)


def load_banned(path):
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        return None
    terms = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(line)
    return terms


def count_chars(text, channel):
    if channel == "x":
        return len(URL_RE.sub("x" * 23, text))
    return len(text)


def syllables(word):
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and n > 1 and not word.endswith("le"):
        n -= 1
    return max(n, 1)


def flesch(text):
    words = re.findall(r"[A-Za-z']+", text)
    sentences = max(len(re.findall(r"[.!?]+(?:\s|$)", text)), 1)
    if len(words) < 30:
        return None
    syl = sum(syllables(w) for w in words)
    return round(206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syl / len(words)), 1)


def check_unit(text, label, args, banned, findings):
    def add(level, check, msg):
        findings.append({"unit": label, "level": level, "check": check, "message": msg})

    if args.channel:
        hard, soft = LIMITS[args.channel]
        n = count_chars(text.strip(), args.channel)
        if n > hard:
            add("fail", "length", f"{n} characters, limit for {args.channel} is {hard}")
        elif soft and n > soft:
            add("warn", "length", f"{n} characters, recommended for {args.channel} is {soft} or fewer")
        else:
            add("pass", "length", f"{n}/{hard} characters")

    for term in banned or []:
        pattern = r"(?<![\w-])" + re.escape(term) + r"(?![\w-])"
        hits = re.findall(pattern, text, re.I)
        if hits:
            add("fail", "banned-term", f"'{term}' appears {len(hits)} time(s)")

    for m in PLACEHOLDER_RE.finditer(text):
        add("fail", "placeholder", f"leftover placeholder '{m.group(0)}'")

    for para in re.split(r"\n\s*\n", text):
        if NUMBER_RE.search(para) and not URL_RE.search(para) and "](" not in para:
            snippet = " ".join(para.split())[:70]
            add("warn", "unsourced-number", f"number without a link nearby: \"{snippet}...\"")

    for url in URL_RE.findall(text):
        if url.lower().startswith("http://"):
            add("warn", "insecure-link", f"http link: {url}")
        elif "utm_" not in url:
            add("info", "no-utm", f"link without UTM tags: {url}")

    if args.character and not AI_DISCLOSURE_RE.search(text):
        add("fail", "ai-disclosure", "AI character content without an AI disclosure (e.g. 'AI character by <brand>')")
    if args.sponsored and not SPONSOR_RE.search(text):
        add("fail", "sponsor-disclosure", "sponsored/creator content without #ad, 'sponsored' or 'paid partnership'")

    score = flesch(text)
    if score is not None:
        add("info", "readability", f"Flesch reading ease {score} (60+ is plain English)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--channel", choices=sorted(LIMITS))
    ap.add_argument("--banned", help="path to banned-terms.txt")
    ap.add_argument("--split", action="store_true", help="check each '---'-separated post on its own")
    ap.add_argument("--character", action="store_true", help="require an AI disclosure")
    ap.add_argument("--sponsored", action="store_true", help="require an ad/sponsorship label")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    path = Path(args.file)
    if not path.exists():
        print(f"error: {path} not found", file=sys.stderr)
        return 2
    text = FRONT_MATTER_RE.sub("", path.read_text(encoding="utf-8"))

    findings = []
    banned = load_banned(args.banned)
    if banned is None:
        findings.append({"unit": "-", "level": "warn", "check": "banned-term",
                         "message": f"banned terms file not found: {args.banned}; banned-term check NOT run"})
        banned = []
    elif not args.banned:
        findings.append({"unit": "-", "level": "info", "check": "banned-term",
                         "message": "no --banned file given; banned-term check NOT run"})

    units = [u for u in re.split(r"(?m)^---\s*$", text) if u.strip()] if args.split else [text]
    for i, unit in enumerate(units, 1):
        check_unit(unit, f"post {i}" if args.split else path.name, args, banned, findings)

    fails = sum(f["level"] == "fail" for f in findings)
    warns = sum(f["level"] == "warn" for f in findings)
    summary = f"{'FAIL' if fails else 'PASS'}: {fails} fail, {warns} warn, {len(units)} unit(s) checked"
    if args.json:
        print(json.dumps({"summary": summary, "failed": bool(fails), "findings": findings}, indent=2))
    else:
        for f in findings:
            print(f"[{f['level'].upper():4}] {f['unit']}: {f['check']}: {f['message']}")
        print(summary)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
