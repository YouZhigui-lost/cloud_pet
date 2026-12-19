#!/usr/bin/env bash
# 一键安装：前端依赖 + 后端虚拟环境 + 数据库迁移
# 用法（Git Bash，仓库根目录）：bash scripts/setup.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== [1/5] 安装前端依赖 =="
cd "$ROOT/frontend"
npm install

echo "== [2/5] 创建后端虚拟环境 =="
cd "$ROOT/backend"
if [ ! -d .venv ]; then
  python -m venv .venv
fi

if [ -x .venv/Scripts/python.exe ]; then
  PY=".venv/Scripts/python.exe"
else
  PY=".venv/bin/python"
fi

echo "== [3/5] 安装后端依赖 =="
# 显式指定官方源，避免本机全局 pip 镜像解析不到版本
"$PY" -m pip install -r requirements-dev.txt -i https://pypi.org/simple

echo "== [4/5] 准备本地配置 =="
if [ ! -f .env ]; then
  cp .env.example .env
  echo "已由 .env.example 生成 .env（请按需修改，不要提交）"
fi

echo "== [5/5] 执行数据库迁移 =="
"$PY" -m alembic upgrade head

echo "安装完成。启动方式见根目录 README.md。"
