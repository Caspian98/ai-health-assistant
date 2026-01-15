"""
进度跟踪API接口
"""
from flask import request, jsonify
from datetime import datetime, date
from . import api_bp
from ..services.progress_tracker import ProgressTracker
from ..database import get_db

# 创建进度跟踪服务实例
def get_progress_tracker():
    """获取进度跟踪服务实例"""
    return ProgressTracker()

@api_bp.route('/progress-tracking', methods=['POST'])
def create_tracking():
    """
    创建进度跟踪记录
    
    请求体:
    {
        "child_id": "儿童ID",
        "advice_content": "建议内容",
        "advice_type": "建议类型",
        "check_interval_days": 7
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['child_id', 'advice_content']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需字段: {field}'
                }), 400
        
        child_id = data['child_id']
        advice_content = data['advice_content']
        advice_type = data.get('advice_type', 'general')
        check_interval_days = data.get('check_interval_days', 7)
        
        # 创建跟踪记录
        tracker = get_progress_tracker()
        tracking_id = tracker.create_tracking(
            child_id, advice_content, advice_type, check_interval_days
        )
        
        if tracking_id:
            return jsonify({
                'success': True,
                'tracking_id': tracking_id,
                'message': '进度跟踪记录创建成功'
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': '创建进度跟踪记录失败'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>', methods=['GET'])
def get_tracking_details(tracking_id):
    """
    获取跟踪记录详情
    """
    try:
        tracker = get_progress_tracker()
        details = tracker.get_tracking_details(tracking_id)
        
        if details:
            return jsonify({
                'success': True,
                'data': details
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '跟踪记录不存在'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/start', methods=['POST'])
def start_implementation(tracking_id):
    """
    开始实施建议
    """
    try:
        tracker = get_progress_tracker()
        success = tracker.start_implementation(tracking_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': '开始实施建议成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '开始实施建议失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/complete', methods=['POST'])
def complete_implementation(tracking_id):
    """
    完成建议实施
    
    请求体:
    {
        "effectiveness_rating": 4,
        "feedback": "效果很好"
    }
    """
    try:
        data = request.get_json()
        
        # 验证必需字段
        if 'effectiveness_rating' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段: effectiveness_rating'
            }), 400
        
        rating = data['effectiveness_rating']
        feedback = data.get('feedback', '')
        
        # 验证评分范围
        if not isinstance(rating, int) or not (1 <= rating <= 5):
            return jsonify({
                'success': False,
                'error': '效果评分必须是1-5之间的整数'
            }), 400
        
        tracker = get_progress_tracker()
        success = tracker.complete_implementation(tracking_id, rating, feedback)
        
        if success:
            return jsonify({
                'success': True,
                'message': '完成建议实施成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '完成建议实施失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/abandon', methods=['POST'])
def abandon_implementation(tracking_id):
    """
    放弃建议实施
    
    请求体:
    {
        "reason": "放弃原因"
    }
    """
    try:
        data = request.get_json() or {}
        reason = data.get('reason', '')
        
        tracker = get_progress_tracker()
        success = tracker.abandon_implementation(tracking_id, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': '放弃建议实施成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '放弃建议实施失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/milestone', methods=['POST'])
def add_milestone(tracking_id):
    """
    添加里程碑
    
    请求体:
    {
        "description": "里程碑描述"
    }
    """
    try:
        data = request.get_json()
        
        if 'description' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段: description'
            }), 400
        
        description = data['description']
        
        tracker = get_progress_tracker()
        success = tracker.add_milestone(tracking_id, description)
        
        if success:
            return jsonify({
                'success': True,
                'message': '添加里程碑成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '添加里程碑失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/feedback', methods=['POST'])
def collect_feedback(tracking_id):
    """
    收集反馈
    
    请求体:
    {
        "feedback": "反馈内容",
        "rating": 4  // 可选
    }
    """
    try:
        data = request.get_json()
        
        if 'feedback' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段: feedback'
            }), 400
        
        feedback = data['feedback']
        rating = data.get('rating')
        
        # 验证评分（如果提供）
        if rating is not None:
            if not isinstance(rating, int) or not (1 <= rating <= 5):
                return jsonify({
                    'success': False,
                    'error': '效果评分必须是1-5之间的整数'
                }), 400
        
        tracker = get_progress_tracker()
        success = tracker.collect_feedback(tracking_id, feedback, rating)
        
        if success:
            return jsonify({
                'success': True,
                'message': '收集反馈成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '收集反馈失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/<tracking_id>/schedule', methods=['PUT'])
def update_check_schedule(tracking_id):
    """
    更新检查计划
    
    请求体:
    {
        "days_from_now": 14
    }
    """
    try:
        data = request.get_json()
        
        if 'days_from_now' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必需字段: days_from_now'
            }), 400
        
        days = data['days_from_now']
        
        # 验证天数
        if not isinstance(days, int) or days < 1:
            return jsonify({
                'success': False,
                'error': '天数必须是大于0的整数'
            }), 400
        
        tracker = get_progress_tracker()
        success = tracker.update_check_schedule(tracking_id, days)
        
        if success:
            return jsonify({
                'success': True,
                'message': '更新检查计划成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '更新检查计划失败'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/children/<child_id>/progress-summary', methods=['GET'])
def get_child_progress_summary(child_id):
    """
    获取儿童进度总结
    """
    try:
        tracker = get_progress_tracker()
        summary = tracker.get_child_progress_summary(child_id)
        
        if summary:
            return jsonify({
                'success': True,
                'data': summary
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '获取进度总结失败'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/children/<child_id>/progress-report', methods=['GET'])
def generate_progress_report(child_id):
    """
    生成进度报告
    
    查询参数:
    - days: 报告时间范围（天数），默认30天
    """
    try:
        days = request.args.get('days', 30, type=int)
        
        # 验证天数范围
        if days < 1 or days > 365:
            return jsonify({
                'success': False,
                'error': '天数范围必须在1-365之间'
            }), 400
        
        tracker = get_progress_tracker()
        report = tracker.generate_progress_report(child_id, days)
        
        if report:
            return jsonify({
                'success': True,
                'data': report
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '生成进度报告失败'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/children/<child_id>/effectiveness-trends', methods=['GET'])
def get_effectiveness_trends(child_id):
    """
    获取效果趋势分析
    
    查询参数:
    - months: 分析月数，默认6个月
    """
    try:
        months = request.args.get('months', 6, type=int)
        
        # 验证月数范围
        if months < 1 or months > 24:
            return jsonify({
                'success': False,
                'error': '月数范围必须在1-24之间'
            }), 400
        
        tracker = get_progress_tracker()
        trends = tracker.get_effectiveness_trends(child_id, months)
        
        if trends:
            return jsonify({
                'success': True,
                'data': trends
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '获取效果趋势失败'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/overdue', methods=['GET'])
def check_overdue_trackings():
    """
    检查过期的跟踪记录
    """
    try:
        tracker = get_progress_tracker()
        overdue_list = tracker.check_overdue_trackings()
        
        return jsonify({
            'success': True,
            'data': {
                'overdue_count': len(overdue_list),
                'overdue_trackings': overdue_list
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

@api_bp.route('/progress-tracking/statistics', methods=['GET'])
def get_system_statistics():
    """
    获取系统统计信息
    """
    try:
        tracker = get_progress_tracker()
        
        # 获取系统级别的统计
        overdue_list = tracker.check_overdue_trackings()
        
        # 这里可以添加更多系统级别的统计信息
        statistics = {
            'total_overdue': len(overdue_list),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'data': statistics
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500

# Error handlers are handled by the main api_bp blueprint