#!/usr/bin/env bash
# 一键部署脚本：cd deploy && bash deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> 1/4 生成样本数据"
python scripts/generate_data.py

echo "==> 2/4 初始化数据库"
python scripts/init_db.py

echo "==> 3/4 构建并启动服务"
cd deploy
docker compose up -d --build

echo "==> 4/4 健康检查"
sleep 5
curl -s http://localhost/health || true
echo "部署完成，访问 http://localhost"
