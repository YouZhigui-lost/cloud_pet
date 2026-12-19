"""合规检查脚本自测：正例命中、反例通过、allowlist 豁免与排除范围。"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[2] / "scripts" / "compliance"


def make_repo(tmp_path: Path) -> Path:
    """构造最小仓库：三张词表 + 脚本副本 + 前后端扫描目录。"""
    root = tmp_path / "repo"
    compliance = root / "scripts" / "compliance"
    compliance.mkdir(parents=True)
    for name in (
        "check_compliance.py",
        "forbidden_deps.txt",
        "forbidden_words.txt",
        "allowlist.txt",
    ):
        shutil.copyfile(SCRIPT_DIR / name, compliance / name)
    (root / "frontend" / "src").mkdir(parents=True)
    (root / "backend" / "app" / "content").mkdir(parents=True)
    (root / "frontend" / "package.json").write_text('{"name": "demo"}', encoding="utf-8")
    return root


def run_check(root: Path) -> subprocess.CompletedProcess[str]:
    """在子进程中运行合规检查，UTF-8 输出。"""
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    script = root / "scripts" / "compliance" / "check_compliance.py"
    return subprocess.run(
        [sys.executable, str(script), "--root", str(root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_clean_repo_passes(tmp_path: Path) -> None:
    """干净仓库返回 0。"""
    result = run_check(make_repo(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "合规检查通过" in result.stdout


def test_forbidden_word_in_content_fails(tmp_path: Path) -> None:
    """服务端下发文案命中关键词时返回 1 并指出文件与行号。"""
    root = make_repo(tmp_path)
    (root / "backend" / "app" / "content" / "demo.json").write_text(
        '{"title": "利息"}', encoding="utf-8"
    )
    result = run_check(root)
    assert result.returncode == 1
    assert "backend/app/content/demo.json:1:利息" in result.stdout


def test_forbidden_dependency_fails(tmp_path: Path) -> None:
    """依赖清单命中支付类依赖时返回 1。"""
    root = make_repo(tmp_path)
    (root / "frontend" / "package.json").write_text(
        '{"name": "demo", "dependencies": {"wechatpay-sdk": "1.0.0"}}', encoding="utf-8"
    )
    result = run_check(root)
    assert result.returncode == 1
    assert "wechatpay-sdk" in result.stdout
    assert "frontend/package.json" in result.stdout


def test_allowlist_suppresses_hit(tmp_path: Path) -> None:
    """allowlist 中的精确条目可以豁免命中。"""
    root = make_repo(tmp_path)
    (root / "backend" / "app" / "content" / "demo.json").write_text(
        '{"title": "利息"}', encoding="utf-8"
    )
    (root / "scripts" / "compliance" / "allowlist.txt").write_text(
        "backend/app/content/demo.json:利息\n", encoding="utf-8"
    )
    result = run_check(root)
    assert result.returncode == 0, result.stdout + result.stderr


def test_docs_and_tests_are_excluded(tmp_path: Path) -> None:
    """docs/ 与 tests/ 中的关键词不应触发失败。"""
    root = make_repo(tmp_path)
    (root / "docs").mkdir()
    (root / "docs" / "prd.md").write_text("利息 收益 提现", encoding="utf-8")
    (root / "tests").mkdir()
    (root / "tests" / "test_demo.py").write_text("word = '利息'\n", encoding="utf-8")
    result = run_check(root)
    assert result.returncode == 0, result.stdout + result.stderr
