#!/usr/bin/env python3
"""
Quick scan: list all problem titles in the references directory.
Useful when the fuzzy matcher doesn't find what you need and you
want to browse everything available.

Usage:
    python3 scan_titles.py [keyword]
    python3 scan_titles.py          # list all titles
    python3 scan_titles.py 链表      # filter by category keyword
    python3 scan_titles.py --grep 树  # title grep
"""
import os
import re
import sys

_REF_DIR = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "references"
))


def extract_title(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        first_line = f.readline().strip()
    match = re.search(r"\*\*题目\*\*[：:]\s*(.*)", first_line)
    if match:
        return match.group(1).strip()
    return os.path.basename(filepath).replace(".md", "")


def extract_category(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        for _ in range(5):
            line = f.readline()
            match = re.search(r"\*\*所属类别\*\*[：:]\s*(.*)", line)
            if match:
                return match.group(1).strip()
    return "?"


def main():
    if not os.path.isdir(_REF_DIR):
        print(f"❌ references directory not found: {_REF_DIR}", file=sys.stderr)
        sys.exit(1)

    files = sorted(os.listdir(_REF_DIR))

    # Parse arguments: scan_titles.py [keyword] or scan_titles.py --grep <keyword>
    is_grep = False
    filter_text = ""
    if len(sys.argv) >= 3 and sys.argv[1] == "--grep":
        is_grep = True
        filter_text = sys.argv[2].lower()
    elif len(sys.argv) >= 2:
        filter_text = sys.argv[1].lower()

    count = 0
    for fname in files:
        if not fname.endswith(".md"):
            continue
        fpath = os.path.join(_REF_DIR, fname)
        title = extract_title(fpath)

        if filter_text:
            cat = extract_category(fpath)
            if is_grep:
                if filter_text not in title.lower():
                    continue
            else:
                if filter_text not in cat.lower() and filter_text not in title.lower():
                    continue

        print(f"{fname:40s}  {title}")
        count += 1

    print(f"\nTotal: {count} problems"
          + (f" matching '{filter_text}'" if filter_text else ""))


if __name__ == "__main__":
    main()
