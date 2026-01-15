"""
WSGI入口文件 - 生产环境
"""
import os
import sys
from app import create_app
from app.database import create_tables
from app.config.production import get_config

# 获取环境配置
env = os.environ.get('FLASK_ENV', 'production')
config = get_config(env)

# 创建应用实例
app = create_app(config)

# 初始化数据库（仅在需要时）
if os.environ.get('INIT_DB', 'false').lower() == 'true':
    with app.app_context():
        create_tables()

if __name__ == "__main__":
    app.run()