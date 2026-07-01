import argparse, json, re
from pathlib import Path


def score(text, terms):
    text = text.lower()
    return sum(text.count(t) for t in terms)


def main():
    parser = argparse.ArgumentParser(description="Search OKF bundle")
    parser.add_argument("--bundle", default="okf_bundle")
    parser.add_argument("--query", required=True)
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()

    bundle = Path(args.bundle)
    terms = [t.lower() for t in re.findall(r"[a-zA-Z0-9_]+", args.query)]
    results = []
    for md in bundle.rglob("*.md"):
        txt = md.read_text(encoding="utf-8", errors="ignore")
        s = score(txt, terms)
        if s > 0:
            title = md.stem.replace("-", " ").title()
            results.append((s, str(md.relative_to(bundle)), title))
    results.sort(reverse=True)

    for s, path, title in results[:args.top]:
        print(f"{s:>3} | {path} | {title}")

if __name__ == "__main__":
    main()
