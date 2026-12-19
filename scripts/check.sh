#!/usr/bin/env bash
# 一键检查：合规 → 后端 lint/格式/测试 → 前端 lint/类型/测试
# 用法（Git Bash，仓库根目录）：bash scripts/check.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "========== 合规检查 =========="
PYTHON_BIN="${PYTHON:-python}"
"$PYTHON_BIN" "$ROOT/scripts/compliance/check_compliance.py" --root "$ROOT"

echo "========== 后端检查 =========="
cd "$ROOT/backend"
if [ -x .venv/Scripts/python.exe ]; then
  PY=".venv/Scripts/python.exe"
elif [ -x .venv/bin/python ]; then
  PY=".venv/bin/python"
else
  PY="python"
fi
"$PY" -m ruff check .
"$PY" -m ruff format --check .
"$PY" -m pytest

echo "========== 前端检查 =========="
cd "$ROOT/frontend"
npm run lint
npm run type-check
npm run test

echo "========== 全部检查通过 =========="
