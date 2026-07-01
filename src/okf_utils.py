from pathlib import Path
import re, json, datetime


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "untitled"


def yaml_list(values):
    return "[" + ", ".join(str(v) for v in values) + "]"


def make_markdown(type_, title, description, resource, tags, body, timestamp=None):
    timestamp = timestamp or datetime.date.today().isoformat()
    frontmatter = f"""---
type: {type_}
title: {title}
description: {description}
resource: {resource}
tags: {yaml_list(tags)}
timestamp: {timestamp}
---
"""
    return frontmatter + "\n" + body.strip() + "\n"


def write_md(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_catalog(bundle_dir: Path):
    records = []
    for md in sorted(bundle_dir.rglob("*.md")):
        if md.name == "index.md":
            continue
        txt = md.read_text(encoding="utf-8", errors="ignore")
        meta = {}
        if txt.startswith("---"):
            parts = txt.split("---", 2)
            if len(parts) >= 3:
                for line in parts[1].splitlines():
                    if ":" in line:
                        k, v = line.split(":", 1)
                        meta[k.strip()] = v.strip()
        records.append({
            "path": str(md.relative_to(bundle_dir)).replace("\\", "/"),
            "title": meta.get("title", md.stem),
            "type": meta.get("type", "concept"),
            "description": meta.get("description", ""),
            "tags": meta.get("tags", "[]"),
        })
    (bundle_dir / "catalog.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    return records
