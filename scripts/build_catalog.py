"""Generate the static catalog from the current resource directories."""

import json
import os
import pathlib
import re


ROOT = pathlib.Path(__file__).resolve().parents[1]
CATEGORIES = ("考试题目", "教材答案", "其他资料")
SEMESTER_PREFIX = re.compile(r"^\[\d+\]")
FOLDER_PREFIX = re.compile(r"^\[[^]]+\]")


def course_for(path):
    """Find the course in either the current or the original exam layout."""
    parts = path.parts
    if parts[0] != "考试题目" or len(parts) < 3:
        return ""

    # Current layout: 考试题目/[1]大一上/[1-1]数学分析1/...
    # A file directly under a semester (e.g. the transfer exams) uses that
    # folder as its course. Original layout: 考试题目/数学分析1/...
    folder = parts[1]
    if SEMESTER_PREFIX.match(folder) and len(parts) > 3:
        folder = parts[2]
    return FOLDER_PREFIX.sub("", folder, count=1).strip()


def build(root=ROOT):
    root = pathlib.Path(root)
    result = []
    for category in CATEGORIES:
        category_root = root / category
        if not category_root.is_dir() or category_root.is_symlink():
            continue
        for directory, folders, filenames in os.walk(category_root, followlinks=False):
            directory = pathlib.Path(directory)
            folders[:] = [
                name for name in folders
                if not name.startswith(".") and not (directory / name).is_symlink()
            ]
            for name in filenames:
                local = directory / name
                if name.startswith(".") or local.is_symlink() or not local.is_file():
                    continue
                path = pathlib.PurePosixPath(local.relative_to(root).as_posix())
                result.append({
                    "path": path.as_posix(),
                    "name": name,
                    "category": category,
                    "course": course_for(path),
                    "size": local.stat().st_size,
                })
    return sorted(result, key=lambda entry: entry["path"])


if __name__ == "__main__":
    files = build()
    (ROOT / "catalog.json").write_text(
        json.dumps(files, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Indexed {len(files)} resources")
