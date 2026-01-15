"""
生产环境配置
"""
import os
from datetime import timedelta


class ProductionConfig:
    """生产环境配置类"""
    
    # 基础配置
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    # 数据库配置
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///child_health_prod.db')
    DATABASE_POOL_SIZE = int(os.environ.get('DATABASE_POOL_SIZE', '10'))
    DATABASE_POOL_TIMEOUT = int(os.environ.get('DATABASE_POOL_TIMEOUT', '30'))
    
    # 缓存配置
    CACHE_TYPE = os.environ.get('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = int(os.environ.get('CACHE_DEFAULT_TIMEOUT', '3600'))
    REDIS_URL = os.environ.get('REDIS_URL')
    
    # 安全配置
    CHILD_DATA_ENCRYPTION_KEY = os.environ.get('CHILD_DATA_ENCRYPTION_KEY')
    SESSION_TIMEOUT = timedelta(hours=int(os.environ.get('SESSION_TIMEOUT_HOURS', '2')))
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # AI模型配置
    AI_MODEL_ENDPOINT = os.environ.get('AI_MODEL_ENDPOINT')
    AI_MODEL_API_KEY = os.environ.get('AI_MODEL_API_KEY')
    AI_MODEL_TIMEOUT = int(os.environ.get('AI_MODEL_TIMEOUT', '30'))
    AI_MODEL_MAX_RETRIES = int(os.environ.get('AI_MODEL_MAX_RETRIES', '3'))
    
    # 性能配置
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', '16777216'))  # 16MB
    SEND_FILE_MAX_AGE_DEFAULT = int(os.environ.get('SEND_FILE_MAX_AGE_DEFAULT', '31536000'))  # 1年
    
    # 日志配置
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', '/var/log/child_health/app.log')
    LOG_MAX_BYTES = int(os.environ.get('LOG_MAX_BYTES', '10485760'))  # 10MB
    LOG_BACKUP_COUNT = int(os.environ.get('LOG_BACKUP_COUNT', '5'))
    
    # 监控配置
    ENABLE_METRICS = os.environ.get('ENABLE_METRICS', 'true').lower() == 'true'
    METRICS_PORT = int(os.environ.get('METRICS_PORT', '9090'))
    
    # 限流配置
    RATELIMIT_ENABLED = os.environ.get('RATELIMIT_ENABLED', 'true').lower() == 'true'
    RATELIMIT_DEFAULT = os.environ.get('RATELIMIT_DEFAULT', '100 per hour')
    RATELIMIT_STORAGE_URL = os.environ.get('RATELIMIT_STORAGE_URL', REDIS_URL)
    
    # 健康检查配置
    HEALTH_CHECK_ENABLED = True
    HEALTH_CHECK_ENDPOINT = '/health'
    
    # 备份配置
    BACKUP_ENABLED = os.environ.get('BACKUP_ENABLED', 'true').lower() == 'true'
    BACKUP_INTERVAL_HOURS = int(os.environ.get('BACKUP_INTERVAL_HOURS', '24'))
    BACKUP_RETENTION_DAYS = int(os.environ.get('BACKUP_RETENTION_DAYS', '30'))
    BACKUP_STORAGE_PATH = os.environ.get('BACKUP_STORAGE_PATH', '/var/backups/child_health')
    
    # 邮件配置（用于错误通知）
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', '587'))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL')
    
    @staticmethod
    def validate_config():
        """验证生产环境配置"""
        required_vars = [
            'SECRET_KEY',
            'CHILD_DATA_ENCRYPTION_KEY',
            'AI_MODEL_ENDPOINT',
            'AI_MODEL_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.environ.get(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True


class StagingConfig(ProductionConfig):
    """预发布环境配置"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///child_health_staging.db')


class DevelopmentConfig:
    """开发环境配置"""
    DEBUG = True
    TESTING = False
    SECRET_KEY = 'dev-secret-key-change-in-production'
    DATABASE_URL = 'sqlite:///child_health_dev.db'
    
    # 缓存配置
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # 安全配置（开发环境使用默认值）
    CHILD_DATA_ENCRYPTION_KEY = 'dev-encryption-key'
    SESSION_TIMEOUT = timedelta(hours=8)
    SESSION_COOKIE_SECURE = False
    
    # AI模型配置
    AI_MODEL_ENDPOINT = 'http://localhost:8000'
    AI_MODEL_API_KEY = 'dev-api-key'
    AI_MODEL_TIMEOUT = 10
    
    # 日志配置
    LOG_LEVEL = 'DEBUG'
    LOG_FILE = 'child_health_dev.log'
    
    # 性能配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 监控配置
    ENABLE_METRICS = False
    RATELIMIT_ENABLED = False
    
    # 健康检查配置
    HEALTH_CHECK_ENABLED = True
    HEALTH_CHECK_ENDPOINT = '/health'


def get_config(env: str = None):
    """获取配置类
    
    Args:
        env: 环境名称 ('development', 'staging', 'production')
        
    Returns:
        配置类
    """
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    
    config_map = {
        'development': DevelopmentConfig,
        'staging': StagingConfig,
        'production': ProductionConfig
    }
    
    config_class = config_map.get(env, DevelopmentConfig)
    
    # 验证生产环境配置
    if env == 'production':
        config_class.validate_config()
    
    return config_class