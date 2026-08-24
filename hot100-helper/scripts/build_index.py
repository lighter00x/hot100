#!/usr/bin/env python3
"""
Build an index of all hot100 problems for quick lookup.
Saves the index as JSON next to this script.

Environment:
    HOT100_DIR  path to hot100 markdown files (default: ../references relative to this script)
"""
import json
import os
import re
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HOT100_DIR = os.environ.get(
    "HOT100_DIR",
    os.path.normpath(os.path.join(_SCRIPT_DIR, "..", "references"))
)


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
    return "unknown"


def build_index():
    if not os.path.isdir(HOT100_DIR):
        print(f"Error: HOT100_DIR not found: {HOT100_DIR}", file=sys.stderr)
        print(f"       Set the HOT100_DIR environment variable to the correct path.", file=sys.stderr)
        sys.exit(1)

    problems = []
    for fname in sorted(os.listdir(HOT100_DIR)):
        if not fname.endswith(".md"):
            continue
        fpath = os.path.join(HOT100_DIR, fname)
        title = extract_title(fpath)
        category = extract_category(fpath)
        num_match = re.match(r"(\d+)", fname)
        num = num_match.group(1) if num_match else ""
        problems.append({
            "num": num,
            "filename": fname,
            "filepath": fpath,
            "title": title,
            "category": category,
            "title_cn": title.split("/")[-1].strip() if "/" in title else title,
            "title_en": title.split("/")[0].strip() if "/" in title else title,
        })
    return problems


if __name__ == "__main__":
    idx = build_index()
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problems_index.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)
    print(f"Index built: {len(idx)} problems -> {output_path}")
