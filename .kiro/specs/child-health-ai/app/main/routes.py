"""
主要前端路由
"""
from flask import render_template, request, redirect, url_for, flash, jsonify
from . import main_bp
from ..services.child_profile_manager import ChildProfileManager
from ..services.age_group_classifier import AgeGroupClassifier
from ..services.progress_tracker import ProgressTracker
from datetime import datetime, date
import json

@main_bp.route('/')
def index():
    """首页"""
    return render_template('index.html')

@main_bp.route('/children')
def children_list():
    """儿童档案列表页面"""
    parent_id = request.args.get('parent_id', 'default_parent')
    
    try:
        profile_manager = ChildProfileManager()
        children_data = profile_manager.list_children(parent_id)
        
        # 增强儿童数据，添加显示所需的信息
        enhanced_children = []
        age_classifier = AgeGroupClassifier()
        
        for child in children_data:
            # 计算年龄信息
            birth_date = datetime.strptime(child['birth_date'], '%Y-%m-%d').date()
            today = date.today()
            
            years = today.year - birth_date.year
            months = today.month - birth_date.month
            
            if months < 0:
                years -= 1
                months += 12
            
            total_months = years * 12 + months
            
            # 年龄显示
            if years > 0:
                age_display = f"{years}岁"
                if months > 0:
                    age_display += f"{months}个月"
            else:
                age_display = f"{months}个月"
            
            # 年龄段显示
            age_group_displays = {
                '0-6': '早期发展期 (0-6岁)',
                '6-12': '学龄期 (6-12岁)',
                '12-18': '青春期 (12-18岁)'
            }
            
            # 发展阶段
            development_stage_info = age_classifier.get_development_stage(total_months)
            development_stage = development_stage_info['stage_name']
            
            # 发展里程碑（示例数据）
            milestones = []
            if child['age_group'] == '0-6':
                milestones = ['语言发展', '运动技能', '社交互动', '认知能力']
            elif child['age_group'] == '6-12':
                milestones = ['学习能力', '社交技能', '情绪管理', '身体发育']
            else:
                milestones = ['独立性', '心理健康', '学业规划', '人际关系']
            
            enhanced_child = {
                **child,
                'age_display': age_display,
                'age_group_display': age_group_displays.get(child['age_group'], child['age_group']),
                'development_stage': development_stage,
                'milestones': milestones,
                'created_at': datetime.fromisoformat(child['created_at'].replace('Z', '+00:00'))
            }
            enhanced_children.append(enhanced_child)
        
        return render_template('children/list.html', children=enhanced_children)
        
    except Exception as e:
        flash(f'加载儿童档案失败: {str(e)}', 'error')
        return render_template('children/list.html', children=[])

@main_bp.route('/chat')
def chat():
    """聊天页面"""
    child_id = request.args.get('child_id')
    parent_id = request.args.get('parent_id', 'default_parent')
    
    child_info = None
    if child_id:
        try:
            profile_manager = ChildProfileManager()
            child_info = profile_manager.get_child_profile(child_id)
        except Exception as e:
            flash(f'获取儿童信息失败: {str(e)}', 'error')
    
    return render_template('chat/index.html', child_info=child_info, parent_id=parent_id)

@main_bp.route('/progress')
def progress():
    """进度跟踪页面"""
    child_id = request.args.get('child_id')
    parent_id = request.args.get('parent_id', 'default_parent')
    
    child_info = None
    progress_data = []
    
    if child_id:
        try:
            profile_manager = ChildProfileManager()
            child_info = profile_manager.get_child_profile(child_id)
            
            progress_tracker = ProgressTracker()
            progress_data = progress_tracker.get_child_progress(child_id)
            
        except Exception as e:
            flash(f'获取进度信息失败: {str(e)}', 'error')
    
    return render_template('progress/index.html', 
                         child_info=child_info, 
                         progress_data=progress_data,
                         parent_id=parent_id)