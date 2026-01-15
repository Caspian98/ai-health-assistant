"""
应用配置模块
"""
import os
from datetime import timedelta

class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///child_health.db'
    
    # 儿童隐私保护相关配置
    CHILD_DATA_ENCRYPTION_KEY = os.environ.get('CHILD_DATA_ENCRYPTION_KEY') or 'default-encryption-key'
    SESSION_TIMEOUT = timedelta(hours=2)
    
    # AI模型配置
    AI_MODEL_ENDPOINT = os.environ.get('AI_MODEL_ENDPOINT')
    AI_MODEL_API_KEY = os.environ.get('AI_MODEL_API_KEY')
    
    # 日志配置
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
    LOG_FILE = os.environ.get('LOG_FILE') or 'child_health.log'

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    DATABASE_URL = 'sqlite:///child_health_dev.db'

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    # 生产环境应使用更安全的数据库配置
    
class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'