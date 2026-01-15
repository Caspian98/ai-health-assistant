#!/bin/bash

# 儿童健康AI助手数据备份脚本

set -e

# 配置
BACKUP_DIR="/backups"
DATA_DIR="/app/data"
RETENTION_DAYS=${BACKUP_RETENTION_DAYS:-30}
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="child_health_backup_${TIMESTAMP}"

# 创建备份目录
mkdir -p "${BACKUP_DIR}"

echo "Starting backup at $(date)"

# 备份数据库
if [ -f "${DATA_DIR}/child_health_prod.db" ]; then
    echo "Backing up database..."
    cp "${DATA_DIR}/child_health_prod.db" "${BACKUP_DIR}/${BACKUP_NAME}.db"
    
    # 压缩备份
    gzip "${BACKUP_DIR}/${BACKUP_NAME}.db"
    echo "Database backup completed: ${BACKUP_NAME}.db.gz"
else
    echo "Warning: Database file not found at ${DATA_DIR}/child_health_prod.db"
fi

# 备份其他重要文件
if [ -d "${DATA_DIR}" ]; then
    echo "Backing up data directory..."
    tar -czf "${BACKUP_DIR}/${BACKUP_NAME}_data.tar.gz" -C "${DATA_DIR}" .
    echo "Data directory backup completed: ${BACKUP_NAME}_data.tar.gz"
fi

# 清理旧备份
echo "Cleaning up old backups (older than ${RETENTION_DAYS} days)..."
find "${BACKUP_DIR}" -name "child_health_backup_*" -type f -mtime +${RETENTION_DAYS} -delete

# 显示备份统计
BACKUP_COUNT=$(find "${BACKUP_DIR}" -name "child_health_backup_*" -type f | wc -l)
BACKUP_SIZE=$(du -sh "${BACKUP_DIR}" | cut -f1)

echo "Backup completed at $(date)"
echo "Total backups: ${BACKUP_COUNT}"
echo "Total backup size: ${BACKUP_SIZE}"

# 验证备份完整性
if [ -f "${BACKUP_DIR}/${BACKUP_NAME}.db.gz" ]; then
    echo "Verifying database backup integrity..."
    gunzip -t "${BACKUP_DIR}/${BACKUP_NAME}.db.gz"
    if [ $? -eq 0 ]; then
        echo "Database backup integrity verified"
    else
        echo "Error: Database backup integrity check failed"
        exit 1
    fi
fi

echo "Backup process completed successfully"