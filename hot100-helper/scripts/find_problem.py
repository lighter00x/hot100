#!/usr/bin/env python3
"""
Hot100 Problem Matcher — fuzzy match user input to hot100 problems.

Usage:
    python3 find_problem.py <query>              # search problems
    python3 find_problem.py --list                # list all problems
    python3 find_problem.py --category <cat>      # filter by category

Environment:
    HOT100_DIR  path to the hot100 markdown files (default: ../references relative to this script)
"""
import json
import os
import re
import sys

# === Configuration ===
# Priority: 1. Environment variable  2. Relative to this script
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HOT100_DIR = os.environ.get(
    "HOT100_DIR",
    os.path.normpath(os.path.join(_SCRIPT_DIR, "..", "references"))
)
INDEX_PATH = os.path.join(_SCRIPT_DIR, "problems_index.json")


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
        print(f"❌ Hot100 directory not found: {HOT100_DIR}", file=sys.stderr)
        print(f"   Set the HOT100_DIR environment variable to the correct path.", file=sys.stderr)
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


def load_or_build_index():
    if os.path.exists(INDEX_PATH):
        with open(INDEX_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    idx = build_index()
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)
    return idx


def compute_score(query: str, problem: dict) -> float:
    """Compute a match score between query and a problem (0-100). Higher = better."""
    q = query.lower().strip()
    if q == problem["title_cn"].lower():
        return 100
    if q == problem["title_en"].lower():
        return 99
    if q == problem["title"].lower():
        return 98
    if q.isdigit() and problem["num"] == q:
        return 97
    if q.isdigit() and problem["num"].lstrip("0") == q.lstrip("0"):
        return 96
    if problem["title_cn"].lower().find(q) != -1:
        return 95 - (len(problem["title_cn"]) - len(q)) * 0.5
    if problem["title_en"].lower().find(q) != -1:
        return 90 - (len(problem["title_en"]) - len(q)) * 0.5

    score = 0
    q_words = set(re.findall(r"[a-zA-Z0-9一-鿿]+", q))
    title_words = set(re.findall(r"[a-zA-Z0-9一-鿿]+",
                                  problem["title_cn"] + " " + problem["title_en"]))
    common = q_words & title_words
    if common:
        score = len(common) / max(len(q_words), 1) * 80

    cat_words = set(re.findall(r"[a-zA-Z0-9一-鿿]+", problem["category"].lower()))
    cat_common = q_words & cat_words
    if cat_common:
        score += 5

    return min(score, 100)


def find_best_match(query: str, top_n: int = 3):
    idx = load_or_build_index()
    scored = [(compute_score(query, p), p) for p in idx]
    scored.sort(key=lambda x: (-x[0], x[1]["num"]))
    return [p for score, p in scored if score >= 20][:top_n]


def list_all():
    idx = load_or_build_index()
    print(f"{'ID':>4} {'Category':<25} {'Title'}")
    print("-" * 80)
    for p in idx:
        print(f"{p['num']:>4} {p['category']:<25} {p['title']}")
    print(f"\nTotal: {len(idx)} problems")


def list_category(cat_query: str):
    idx = load_or_build_index()
    cat_query = cat_query.lower()
    matching = [p for p in idx if cat_query in p["category"].lower()]
    print(f"{'ID':>4} {'Category':<25} {'Title'}")
    print("-" * 80)
    for p in matching:
        print(f"{p['num']:>4} {p['category']:<25} {p['title']}")
    print(f"\nTotal: {len(matching)} problems in category")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 find_problem.py <query>")
        print("       python3 find_problem.py --list")
        print("       python3 find_problem.py --category <cat>")
        sys.exit(1)

    arg = sys.argv[1]
    if arg == "--list":
        list_all()
    elif arg == "--category" and len(sys.argv) > 2:
        list_category(sys.argv[2])
    else:
        query = " ".join(sys.argv[1:])
        results = find_best_match(query)
        if not results:
            print(json.dumps({"found": False, "query": query, "message": "No matching problems found."},
                             ensure_ascii=False))
        else:
            output = {"found": True, "query": query, "results": results}
            print(json.dumps(output, ensure_ascii=False, indent=2))
