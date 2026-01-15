"""
健康检查API路由
"""
from flask import jsonify
from . import api_bp
from ..database import get_db

@api_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    try:
        # 检查数据库连接
        db = get_db()
        cursor = db.execute("SELECT 1")
        cursor.fetchone()
        
        return jsonify({
            'status': 'healthy',
            'message': '儿童健康成长AI助手运行正常',
            'database': 'connected'
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'message': '服务异常',
            'error': str(e)
        }), 500

@api_bp.route('/version', methods=['GET'])
def get_version():
    """获取版本信息"""
    return jsonify({
        'name': '儿童健康成长AI助手',
        'version': '1.0.0',
        'description': '为0-18岁儿童提供个性化健康成长建议的AI助手'
    })