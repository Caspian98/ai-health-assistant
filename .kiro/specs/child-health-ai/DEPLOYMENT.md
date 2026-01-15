# 儿童健康AI助手部署指南

本文档提供了儿童健康AI助手的完整部署指南，包括开发环境和生产环境的部署方法。

## 目录

- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [生产环境部署](#生产环境部署)
- [性能优化](#性能优化)
- [监控和维护](#监控和维护)
- [故障排除](#故障排除)

## 系统要求

### 最低要求
- CPU: 2核心
- 内存: 4GB RAM
- 存储: 20GB 可用空间
- 操作系统: Linux (Ubuntu 20.04+ 推荐)

### 推荐配置
- CPU: 4核心或更多
- 内存: 8GB RAM 或更多
- 存储: 50GB SSD
- 网络: 稳定的互联网连接

### 软件依赖
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+ (开发环境)
- Git

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd child-health-ai
```

### 2. 配置环境变量

```bash
cp .env.template .env
# 编辑 .env 文件，填入实际配置值
nano .env
```

### 3. 开发环境启动

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python run.py

# 启动开发服务器
python run.py
```

应用将在 http://localhost:5000 启动。

## 生产环境部署

### 1. 准备部署环境

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 创建应用目录
sudo mkdir -p /opt/child-health-ai
cd /opt/child-health-ai
```

### 2. 配置环境

```bash
# 复制项目文件
# ... (上传项目文件到服务器)

# 配置环境变量
cp .env.template .env
nano .env
```

**重要**: 确保在生产环境中设置强密码和密钥：

```bash
# 生成安全的密钥
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. 部署应用

```bash
# 使用部署脚本
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

或手动部署：

```bash
# 构建和启动服务
docker-compose -f docker-compose.prod.yml up -d

# 检查服务状态
docker-compose -f docker-compose.prod.yml ps

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f
```

### 4. 验证部署

```bash
# 健康检查
curl http://localhost:8000/health

# 访问应用
curl http://localhost:8000/
```

## 性能优化

### 1. 数据库优化

系统已实现以下数据库优化：

- **索引优化**: 为常用查询字段创建索引
- **连接池**: 配置数据库连接池
- **WAL模式**: 启用SQLite WAL模式提高并发性能
- **查询优化**: 优化常用查询语句

### 2. 缓存优化

- **内存缓存**: 知识库内容缓存
- **Redis缓存**: 分布式缓存支持
- **缓存预热**: 应用启动时预加载常用数据
- **缓存清理**: 定期清理过期缓存

### 3. AI推理优化

- **请求批处理**: 批量处理AI推理请求
- **结果缓存**: 缓存AI推理结果
- **异步处理**: 异步处理非关键请求
- **负载均衡**: 支持多个AI服务实例

### 4. 系统级优化

```bash
# 调整系统参数
echo 'net.core.somaxconn = 65535' >> /etc/sysctl.conf
echo 'net.ipv4.tcp_max_syn_backlog = 65535' >> /etc/sysctl.conf
sysctl -p

# 调整文件描述符限制
echo '* soft nofile 65535' >> /etc/security/limits.conf
echo '* hard nofile 65535' >> /etc/security/limits.conf
```

## 监控和维护

### 1. 健康检查

系统提供多个健康检查端点：

- `/health` - 完整健康检查
- `/ready` - Kubernetes就绪探针
- `/live` - Kubernetes存活探针

### 2. 性能监控

使用内置的性能监控工具：

```bash
# 运行性能监控
python scripts/performance_monitor.py --duration 300 --interval 10

# 查看监控报告
cat performance_report_*.json
```

### 3. 日志管理

```bash
# 查看应用日志
docker-compose -f docker-compose.prod.yml logs app

# 查看Nginx日志
docker-compose -f docker-compose.prod.yml logs nginx

# 日志轮转配置
sudo nano /etc/logrotate.d/child-health-ai
```

### 4. 数据备份

```bash
# 手动备份
./scripts/backup.sh

# 设置定时备份
crontab -e
# 添加: 0 2 * * * /opt/child-health-ai/scripts/backup.sh
```

### 5. 更新部署

```bash
# 拉取最新代码
git pull origin main

# 重新部署
./scripts/deploy.sh
```

## 故障排除

### 常见问题

#### 1. 应用无法启动

```bash
# 检查Docker服务
sudo systemctl status docker

# 检查容器状态
docker-compose -f docker-compose.prod.yml ps

# 查看详细日志
docker-compose -f docker-compose.prod.yml logs app
```

#### 2. 数据库连接失败

```bash
# 检查数据库文件权限
ls -la child_health_prod.db

# 检查数据库完整性
sqlite3 child_health_prod.db "PRAGMA integrity_check;"
```

#### 3. 内存使用过高

```bash
# 检查内存使用
docker stats

# 重启服务释放内存
docker-compose -f docker-compose.prod.yml restart app
```

#### 4. 响应时间过慢

```bash
# 运行性能分析
python scripts/performance_monitor.py

# 检查缓存状态
curl http://localhost:8000/health | jq '.checks.cache'

# 清理缓存
docker-compose -f docker-compose.prod.yml restart redis
```

### 日志分析

```bash
# 查看错误日志
grep -i error /var/log/child_health/app.log

# 分析访问模式
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -nr

# 监控响应时间
tail -f /var/log/nginx/access.log | grep -o 'rt=[0-9.]*'
```

### 紧急恢复

```bash
# 停止所有服务
docker-compose -f docker-compose.prod.yml down

# 恢复数据库备份
cp /var/backups/child_health/child_health_prod_YYYYMMDD_HHMMSS.db child_health_prod.db

# 重启服务
docker-compose -f docker-compose.prod.yml up -d
```

## 安全配置

### 1. SSL/TLS配置

```bash
# 生成自签名证书（测试用）
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem \
  -out nginx/ssl/cert.pem

# 或使用Let's Encrypt
certbot --nginx -d your-domain.com
```

### 2. 防火墙配置

```bash
# 配置UFW防火墙
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. 定期安全更新

```bash
# 设置自动安全更新
sudo apt install unattended-upgrades
sudo dpkg-reconfigure unattended-upgrades
```

## 扩展部署

### Kubernetes部署

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: child-health-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: child-health-ai
  template:
    metadata:
      labels:
        app: child-health-ai
    spec:
      containers:
      - name: app
        image: child-health-ai:latest
        ports:
        - containerPort: 8000
        env:
        - name: FLASK_ENV
          value: "production"
        livenessProbe:
          httpGet:
            path: /live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### 负载均衡配置

```nginx
upstream child_health_backend {
    server app1:8000;
    server app2:8000;
    server app3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://child_health_backend;
    }
}
```

## 支持

如果遇到问题，请：

1. 查看本文档的故障排除部分
2. 检查应用日志和系统日志
3. 运行性能监控工具分析问题
4. 联系技术支持团队

---

**注意**: 在生产环境中部署前，请确保：
- 所有密钥和密码都已更改为安全值
- 已配置适当的备份策略
- 已设置监控和告警
- 已进行充分的测试