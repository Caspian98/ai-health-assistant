"""
儿童档案API路由
"""
from flask import request, jsonify
from . import api_bp
from ..services.child_profile_manager import ChildProfileManager
from ..models.child import Child

@api_bp.route('/children', methods=['POST'])
def create_child():
    """创建儿童档案"""
    try:
        manager = ChildProfileManager()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        # 验证必需字段
        required_fields = ['parent_id', 'name', 'birth_date']
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'缺少必需字段: {", ".join(missing_fields)}'
            }), 400
        
        # 验证数据格式
        if not isinstance(data.get('name'), str) or not data['name'].strip():
            return jsonify({'error': '儿童姓名不能为空'}), 400
        
        if data.get('gender') and data['gender'] not in ['male', 'female']:
            return jsonify({'error': '性别必须是 male 或 female'}), 400
        
        # 创建儿童档案
        child_id = manager.create_child_profile(data['parent_id'], data)
        
        if child_id:
            # 获取创建的档案信息
            child_profile = manager.get_child_profile(child_id)
            return jsonify({
                'message': '儿童档案创建成功',
                'child_id': child_id,
                'child': child_profile
            }), 201
        else:
            return jsonify({'error': '创建儿童档案失败，请检查输入数据'}), 400
            
    except ValueError as e:
        return jsonify({'error': f'数据验证错误: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'创建儿童档案时发生错误: {str(e)}'}), 500

@api_bp.route('/children/<child_id>', methods=['GET'])
def get_child(child_id):
    """获取儿童档案"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        manager = ChildProfileManager()
        child_profile = manager.get_child_profile(child_id)
        
        if child_profile:
            return jsonify({
                'child': child_profile
            })
        else:
            return jsonify({'error': '儿童档案不存在'}), 404
            
    except Exception as e:
        return jsonify({'error': f'获取儿童档案时发生错误: {str(e)}'}), 500

@api_bp.route('/children/<child_id>', methods=['PUT'])
def update_child(child_id):
    """更新儿童档案"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求体不能为空'}), 400
        
        manager = ChildProfileManager()
        
        # 检查儿童是否存在
        existing_profile = manager.get_child_profile(child_id)
        if not existing_profile:
            return jsonify({'error': '儿童档案不存在'}), 404
        
        # 验证更新数据
        if 'name' in data and (not isinstance(data['name'], str) or not data['name'].strip()):
            return jsonify({'error': '儿童姓名不能为空'}), 400
        
        if 'gender' in data and data['gender'] not in ['male', 'female']:
            return jsonify({'error': '性别必须是 male 或 female'}), 400
        
        # 更新档案
        if manager.update_child_profile(child_id, data):
            updated_profile = manager.get_child_profile(child_id)
            return jsonify({
                'message': '儿童档案更新成功',
                'child': updated_profile
            })
        else:
            return jsonify({'error': '更新儿童档案失败'}), 500
            
    except ValueError as e:
        return jsonify({'error': f'数据验证错误: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'更新儿童档案时发生错误: {str(e)}'}), 500

@api_bp.route('/children', methods=['GET'])
def list_children():
    """获取儿童列表"""
    try:
        manager = ChildProfileManager()
        parent_id = request.args.get('parent_id')
        age_group = request.args.get('age_group')
        search_name = request.args.get('search')
        
        # 验证年龄段参数
        if age_group and age_group not in ['0-6', '6-12', '12-18']:
            return jsonify({'error': '年龄段参数无效，必须是 0-6, 6-12 或 12-18'}), 400
        
        if parent_id and search_name:
            # 按家长ID和姓名搜索
            children = manager.search_children(parent_id, search_name)
        elif parent_id:
            # 按家长ID获取
            children = manager.list_children(parent_id)
        elif age_group:
            # 按年龄段获取
            children = manager.get_children_by_age_group(age_group)
        else:
            # 获取所有儿童（需要管理员权限，这里暂时允许）
            children = manager.child_repo.list_all()
            children = [child.to_dict() for child in children]
        
        return jsonify({
            'children': children,
            'count': len(children),
            'filters': {
                'parent_id': parent_id,
                'age_group': age_group,
                'search': search_name
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'获取儿童列表时发生错误: {str(e)}'}), 500

@api_bp.route('/children/<child_id>', methods=['DELETE'])
def delete_child(child_id):
    """删除儿童档案"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        manager = ChildProfileManager()
        
        # 检查儿童是否存在
        existing_profile = manager.get_child_profile(child_id)
        if not existing_profile:
            return jsonify({'error': '儿童档案不存在'}), 404
        
        # 删除档案
        if manager.delete_child_profile(child_id):
            return jsonify({
                'message': '儿童档案删除成功',
                'deleted_child_id': child_id
            })
        else:
            return jsonify({'error': '删除儿童档案失败'}), 500
            
    except Exception as e:
        return jsonify({'error': f'删除儿童档案时发生错误: {str(e)}'}), 500


# 额外的API接口

@api_bp.route('/children/<child_id>/age-group', methods=['GET'])
def get_child_age_group(child_id):
    """获取儿童年龄段"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        manager = ChildProfileManager()
        age_group = manager.get_age_group(child_id)
        
        if age_group:
            development_stage = manager.get_development_stage(child_id)
            return jsonify({
                'child_id': child_id,
                'age_group': age_group,
                'development_stage': development_stage
            })
        else:
            return jsonify({'error': '儿童档案不存在'}), 404
            
    except Exception as e:
        return jsonify({'error': f'获取儿童年龄段时发生错误: {str(e)}'}), 500


@api_bp.route('/children/<child_id>/special-conditions', methods=['POST'])
def add_special_condition(child_id):
    """为儿童添加特殊情况"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        data = request.get_json()
        if not data or 'condition' not in data:
            return jsonify({'error': '请提供特殊情况描述'}), 400
        
        condition = data['condition'].strip()
        if not condition:
            return jsonify({'error': '特殊情况描述不能为空'}), 400
        
        manager = ChildProfileManager()
        
        if manager.add_special_condition(child_id, condition):
            updated_profile = manager.get_child_profile(child_id)
            return jsonify({
                'message': '特殊情况添加成功',
                'child': updated_profile
            })
        else:
            return jsonify({'error': '添加特殊情况失败'}), 500
            
    except Exception as e:
        return jsonify({'error': f'添加特殊情况时发生错误: {str(e)}'}), 500


@api_bp.route('/children/<child_id>/special-conditions', methods=['DELETE'])
def remove_special_condition(child_id):
    """移除儿童的特殊情况"""
    try:
        if not child_id or not child_id.strip():
            return jsonify({'error': '儿童ID不能为空'}), 400
        
        data = request.get_json()
        if not data or 'condition' not in data:
            return jsonify({'error': '请提供要移除的特殊情况描述'}), 400
        
        condition = data['condition'].strip()
        if not condition:
            return jsonify({'error': '特殊情况描述不能为空'}), 400
        
        manager = ChildProfileManager()
        
        if manager.remove_special_condition(child_id, condition):
            updated_profile = manager.get_child_profile(child_id)
            return jsonify({
                'message': '特殊情况移除成功',
                'child': updated_profile
            })
        else:
            return jsonify({'error': '移除特殊情况失败'}), 500
            
    except Exception as e:
        return jsonify({'error': f'移除特殊情况时发生错误: {str(e)}'}), 500


@api_bp.route('/children/statistics', methods=['GET'])
def get_children_statistics():
    """获取儿童档案统计信息"""
    try:
        manager = ChildProfileManager()
        stats = manager.get_age_statistics()
        
        # 计算总数
        total_children = sum(stats.values())
        
        return jsonify({
            'total_children': total_children,
            'age_group_distribution': stats,
            'age_groups': {
                '0-6': '0-6岁（早期发展期）',
                '6-12': '6-12岁（学龄期）',
                '12-18': '12-18岁（青春期）'
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'获取统计信息时发生错误: {str(e)}'}), 500