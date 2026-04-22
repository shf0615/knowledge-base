#!/bin/bash
# 知识库数据备份脚本
# 建议通过 crontab 每日执行: 0 2 * * * /path/to/backup.sh

set -e

BACKUP_DIR="/home/shf/workspace-ai/knowledge-base/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_PATH="$BACKUP_DIR/$DATE"

mkdir -p "$BACKUP_PATH"

echo "[$DATE] 开始备份..."

# 1. 备份 PostgreSQL
echo "备份 PostgreSQL..."
docker exec kb-postgres pg_dump -U kb_admin knowledge_base > "$BACKUP_PATH/postgres.sql"
echo "  PostgreSQL 备份完成"

# 2. 备份 MinIO 数据（直接拷贝 data 目录）
echo "备份 MinIO 数据..."
cp -r /home/shf/workspace-ai/knowledge-base/data/minio "$BACKUP_PATH/minio_data"
echo "  MinIO 备份完成"

# 3. 备份配置文件
echo "备份配置文件..."
cp /home/shf/workspace-ai/knowledge-base/.env "$BACKUP_PATH/.env" 2>/dev/null || true
cp /home/shf/workspace-ai/knowledge-base/docker-compose.yml "$BACKUP_PATH/docker-compose.yml"
echo "  配置备份完成"

# 4. 压缩
echo "压缩备份文件..."
cd "$BACKUP_DIR"
tar -czf "${DATE}.tar.gz" "$DATE"
rm -rf "$BACKUP_PATH"
echo "  压缩完成: ${DATE}.tar.gz"

# 5. 清理30天前的备份
echo "清理旧备份..."
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +30 -delete
echo "  清理完成"

echo "[$DATE] 备份全部完成: $BACKUP_DIR/${DATE}.tar.gz"
