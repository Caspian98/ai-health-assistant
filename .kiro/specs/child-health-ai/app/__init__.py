"""
儿童健康成长AI助手应用初始化模块
"""
import time
from flask import Flask, jsonify
from .database import init_db
from .config import Config

def create_app(config_class=Config):
    """创建Flask应用实例"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化数据库
    init_db(app)
    
    # 注册蓝图
    from .api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # 注册主要前端路由蓝图
    from .main import main_bp
    app.register_blueprint(main_bp)
    
    # 添加健康检查端点
    @app.route('/health')
    def health_check():
        """应用健康检查端点"""
        try:
            from .monitoring.health_check import get_health_status
            status = get_health_status()
            
            if status['status'] == 'healthy':
                return jsonify(status), 200
            elif status['status'] == 'warning':
                return jsonify(status), 200
            else:
                return jsonify(status), 503
        except Exception as e:
            return jsonify({
                'status': 'unhealthy',
                'message': f'Health check failed: {str(e)}',
                'timestamp': time.time()
            }), 503
    
    @app.route('/ready')
    def readiness_check():
        """Kubernetes就绪探针端点"""
        try:
            from .monitoring.health_check import get_readiness_status
            status = get_readiness_status()
            
            if status['status'] == 'ready':
                return jsonify(status), 200
            else:
                return jsonify(status), 503
        except Exception as e:
            return jsonify({
                'status': 'not_ready',
                'message': f'Readiness check failed: {str(e)}',
                'timestamp': time.time()
            }), 503
    
    @app.route('/live')
    def liveness_check():
        """Kubernetes存活探针端点"""
        try:
            from .monitoring.health_check import get_liveness_status
            status = get_liveness_status()
            
            if status['status'] == 'alive':
                return jsonify(status), 200
            else:
                return jsonify(status), 503
        except Exception as e:
            return jsonify({
                'status': 'dead',
                'message': f'Liveness check failed: {str(e)}',
                'timestamp': time.time()
            }), 503
    
    # 初始化性能优化组件
    @app.before_first_request
    def initialize_performance_components():
        """初始化性能优化组件"""
        try:
            from .services.cache_manager import warm_up_cache, schedule_cache_cleanup
            from .services.ai_inference_optimizer import initialize_ai_optimizer
            
            # 预热缓存
            warm_up_cache()
            
            # 启动缓存清理
            schedule_cache_cleanup()
            
            # 初始化AI优化器
            initialize_ai_optimizer()
            
            app.logger.info("Performance optimization components initialized")
        except Exception as e:
            app.logger.error(f"Failed to initialize performance components: {e}")
    
    return app