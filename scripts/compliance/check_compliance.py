#!/usr/bin/env python3
"""合规自动检查：依赖黑名单 + 用户可见文案关键词。

仅使用 Python 标准库，任何 >= 3.10 的解释器均可运行：

    python scripts/compliance/check_compliance.py --root F:/cloud_pet

检查范围：
- 依赖清单：frontend/package.json、frontend/package-lock.json、
  backend/requirements*.txt、backend/pyproject.toml；
- 文案：frontend/src/**/*.{vue,ts,js,json}、backend/app/**/*.{py,json,yaml,yml,txt}。

排除范围：docs/、tests/、scripts/compliance/、README.md、node_modules/、
*.test.ts、构建产物。误报写入 allowlist.txt。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SCRIPT_DIR.parents[1]
TEXT_SUFFIXES = {".vue", ".ts", ".js", ".json", ".py", ".yaml", ".yml", ".txt"}
EXCLUDED_PARTS = {"node_modules", "tests", "__pycache__", "dist", "unpackage", ".venv"}
DEPENDENCY_SECTIONS = {
    "dependencies",
    "devDependencies",
    "peerDependencies",
    "optionalDependencies",
}


def load_words(path: Path) -> list[str]:
    """读取词表：每行一项，# 开头为注释，空行忽略。"""
    if not path.exists():
        return []
    words: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        item = line.strip()
        if item and not item.startswith("#"):
            words.append(item)
    return words


def relpath(path: Path, root: Path) -> str:
    """输出正斜杠风格的相对路径，便于 allowlist 配置。"""
    return path.relative_to(root).as_posix()


def is_excluded(path: Path, root: Path) -> bool:
    """判断文件是否落在排除范围内。"""
    relative = relpath(path, root)
    parts = set(path.parts)
    return bool(
        relative.startswith(("docs/", "scripts/", "tests/"))
        or parts & EXCLUDED_PARTS
        or path.name == "README.md"
        or path.name.endswith(".test.ts")
    )


def iter_source_files(root: Path) -> list[Path]:
    """收集需要扫描文案的源文件。"""
    files: list[Path] = []
    for base in (root / "frontend" / "src", root / "backend" / "app"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in TEXT_SUFFIXES and not is_excluded(path, root):
                files.append(path)
    return sorted(files)


def collect_json_names(node: object, names: set[str]) -> None:
    """递归收集 package-lock.json 中所有包名。"""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "name" and isinstance(value, str):
                names.add(value)
            if key == "packages" and isinstance(value, dict):
                for package_path in value:
                    segment = str(package_path).split("node_modules/")[-1]
                    if segment:
                        names.add(segment)
            if key in DEPENDENCY_SECTIONS and isinstance(value, dict):
                names.update(str(dep_name) for dep_name in value)
            collect_json_names(value, names)
    elif isinstance(node, list):
        for item in node:
            collect_json_names(item, names)


def dependency_entries(root: Path) -> list[tuple[str, str]]:
    """收集 (依赖名, 所在文件相对路径)。"""
    entries: set[tuple[str, str]] = set()
    candidates = [root / "frontend" / "package.json", root / "frontend" / "package-lock.json"]
    candidates += sorted((root / "backend").glob("requirements*.txt"))
    candidates.append(root / "backend" / "pyproject.toml")

    for path in candidates:
        if not path.exists():
            continue
        relative = relpath(path, root)
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".json":
            try:
                names: set[str] = set()
                collect_json_names(json.loads(text), names)
                for name in names:
                    entries.add((name.lower(), relative))
            except json.JSONDecodeError as exc:
                print(f"[warn] 无法解析 {relative}: {exc}", file=sys.stderr)
            continue
        if path.name.startswith("requirements"):
            for line in text.splitlines():
                item = line.split("#", 1)[0].strip()
                if not item or item.startswith("-"):
                    continue
                match = re.match(r"^[A-Za-z0-9_.-]+", item)
                if match:
                    entries.add((match.group(0).lower(), relative))
            continue
        # pyproject.toml：只取引号包裹的依赖名
        for match in re.finditer(r'^\s*["\']([A-Za-z0-9_.-]+)', text, flags=re.MULTILINE):
            entries.add((match.group(1).lower(), relative))

    return sorted(entries)


def main() -> int:
    """执行检查；命中任一项返回 1，全部通过返回 0。"""
    parser = argparse.ArgumentParser(description="萌界合规检查")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="仓库根目录")
    args = parser.parse_args()
    root = args.root.resolve()
    compliance_dir = root / "scripts" / "compliance"

    forbidden_deps = load_words(compliance_dir / "forbidden_deps.txt")
    forbidden_words = load_words(compliance_dir / "forbidden_words.txt")
    allowlist = set(load_words(compliance_dir / "allowlist.txt"))
    print(f"合规检查根目录: {root}")
    print(f"支付类依赖规则: {len(forbidden_deps)} 条；文案关键词: {len(forbidden_words)} 条")

    hits: list[str] = []

    for name, source in dependency_entries(root):
        for bad in forbidden_deps:
            if bad in name:
                keys = {name, bad, f"{source}:{name}"}
                if keys & allowlist:
                    continue
                hits.append(f"依赖命中: {name} -> {source} (规则: {bad})")

    for path in iter_source_files(root):
        relative = relpath(path, root)
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            hits.append(f"编码错误（需要 UTF-8）: {relative}")
            continue
        for number, line in enumerate(lines, start=1):
            for word in forbidden_words:
                if word in line:
                    keys = {relative, word, f"{relative}:{word}", f"{relative}:{number}"}
                    if keys & allowlist:
                        continue
                    hits.append(f"文案命中: {relative}:{number}:{word}")

    if hits:
        print(f"检查未通过，共 {len(hits)} 处命中：")
        for hit in hits:
            print(f"  - {hit}")
        return 1

    print("合规检查通过：未发现禁止依赖与禁止文案。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
