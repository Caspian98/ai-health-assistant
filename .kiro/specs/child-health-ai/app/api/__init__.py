"""
API蓝图模块
"""
from flask import Blueprint

# 创建API蓝图
api_bp = Blueprint('api', __name__)

# 导入路由模块
from . import children
from . import health
from . import chat
from . import progress_tracking

__all__ = ['api_bp']