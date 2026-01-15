#!/bin/bash

# 儿童健康AI助手部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 配置
PROJECT_NAME="child-health-ai"
DOCKER_COMPOSE_FILE="docker-compose.prod.yml"
BACKUP_DIR="/var/backups/child_health"
LOG_FILE="/var/log/child_health/deploy.log"

# 函数定义
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1" >> "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1" >> "$LOG_FILE"
}

check_requirements() {
    log "检查部署要求..."
    
    # 检查Docker
    if ! command -v docker &> /dev/null; then
        error "Docker未安装，请先安装Docker"
        exit 1
    fi
    
    # 检查Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose未安装，请先安装Docker Compose"
        exit 1
    fi
    
    # 检查环境变量文件
    if [ ! -f ".env" ]; then
        error "环境变量文件 .env 不存在，请创建该文件"
        exit 1
    fi
    
    # 检查必需的环境变量
    source .env
    required_vars=("SECRET_KEY" "CHILD_DATA_ENCRYPTION_KEY" "AI_MODEL_ENDPOINT" "AI_MODEL_API_KEY")
    
    for var in "${required_vars[@]}"; do
        if [ -z "${!var}" ]; then
            error "环境变量 $var 未设置"
            exit 1
        fi
    done
    
    log "部署要求检查通过"
}

backup_data() {
    log "备份现有数据..."
    
    # 创建备份目录
    mkdir -p "$BACKUP_DIR"
    
    # 备份数据库
    if [ -f "child_health_prod.db" ]; then
        timestamp=$(date +"%Y%m%d_%H%M%S")
        cp child_health_prod.db "$BACKUP_DIR/child_health_prod_${timestamp}.db"
        log "数据库已备份到 $BACKUP_DIR/child_health_prod_${timestamp}.db"
    fi
    
    # 备份配置文件
    if [ -f ".env" ]; then
        cp .env "$BACKUP_DIR/.env.backup.$(date +%Y%m%d_%H%M%S)"
        log "环境配置已备份"
    fi
}

build_images() {
    log "构建Docker镜像..."
    
    # 构建应用镜像
    docker-compose -f "$DOCKER_COMPOSE_FILE" build --no-cache
    
    log "Docker镜像构建完成"
}

deploy_application() {
    log "部署应用..."
    
    # 停止现有服务
    if docker-compose -f "$DOCKER_COMPOSE_FILE" ps | grep -q "Up"; then
        log "停止现有服务..."
        docker-compose -f "$DOCKER_COMPOSE_FILE" down
    fi
    
    # 启动新服务
    log "启动新服务..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d
    
    # 等待服务启动
    log "等待服务启动..."
    sleep 30
    
    # 检查服务状态
    if ! docker-compose -f "$DOCKER_COMPOSE_FILE" ps | grep -q "Up"; then
        error "服务启动失败"
        docker-compose -f "$DOCKER_COMPOSE_FILE" logs
        exit 1
    fi
    
    log "应用部署完成"
}

run_health_check() {
    log "运行健康检查..."
    
    # 等待应用完全启动
    sleep 10
    
    # 检查健康端点
    max_attempts=30
    attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f -s http://localhost:8000/health > /dev/null; then
            log "健康检查通过"
            return 0
        fi
        
        log "健康检查失败，重试中... ($attempt/$max_attempts)"
        sleep 10
        ((attempt++))
    done
    
    error "健康检查失败，应用可能未正常启动"
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs app
    return 1
}

run_smoke_tests() {
    log "运行冒烟测试..."
    
    # 测试主页
    if ! curl -f -s http://localhost:8000/ > /dev/null; then
        warn "主页访问失败"
    else
        log "主页访问正常"
    fi
    
    # 测试API端点
    if ! curl -f -s http://localhost:8000/api/children > /dev/null; then
        warn "API端点访问失败"
    else
        log "API端点访问正常"
    fi
    
    log "冒烟测试完成"
}

cleanup_old_images() {
    log "清理旧的Docker镜像..."
    
    # 删除未使用的镜像
    docker image prune -f
    
    # 删除未使用的容器
    docker container prune -f
    
    log "Docker清理完成"
}

show_status() {
    log "显示部署状态..."
    
    echo ""
    echo "=== 服务状态 ==="
    docker-compose -f "$DOCKER_COMPOSE_FILE" ps
    
    echo ""
    echo "=== 资源使用情况 ==="
    docker stats --no-stream
    
    echo ""
    echo "=== 应用访问地址 ==="
    echo "主应用: http://localhost:8000"
    echo "健康检查: http://localhost:8000/health"
    echo "API文档: http://localhost:8000/api"
}

rollback() {
    error "部署失败，开始回滚..."
    
    # 停止当前服务
    docker-compose -f "$DOCKER_COMPOSE_FILE" down
    
    # 这里可以添加回滚到上一个版本的逻辑
    # 例如：恢复备份的数据库，使用上一个镜像版本等
    
    log "回滚完成"
}

main() {
    log "开始部署儿童健康AI助手..."
    
    # 创建日志目录
    mkdir -p "$(dirname "$LOG_FILE")"
    
    # 检查部署要求
    check_requirements
    
    # 备份数据
    backup_data
    
    # 构建镜像
    build_images
    
    # 部署应用
    deploy_application
    
    # 运行健康检查
    if ! run_health_check; then
        rollback
        exit 1
    fi
    
    # 运行冒烟测试
    run_smoke_tests
    
    # 清理旧镜像
    cleanup_old_images
    
    # 显示状态
    show_status
    
    log "部署完成！"
    echo ""
    echo -e "${GREEN}🎉 儿童健康AI助手部署成功！${NC}"
    echo "应用地址: http://localhost:8000"
    echo "健康检查: http://localhost:8000/health"
}

# 处理中断信号
trap 'error "部署被中断"; exit 1' INT TERM

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-backup)
            SKIP_BACKUP=true
            shift
            ;;
        --skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        --help)
            echo "用法: $0 [选项]"
            echo "选项:"
            echo "  --skip-backup    跳过数据备份"
            echo "  --skip-tests     跳过冒烟测试"
            echo "  --help          显示帮助信息"
            exit 0
            ;;
        *)
            error "未知选项: $1"
            exit 1
            ;;
    esac
done

# 运行主函数
main