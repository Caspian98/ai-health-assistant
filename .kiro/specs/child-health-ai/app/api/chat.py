"""
儿童健康聊天API接口
"""
from flask import request, jsonify, g
from . import api_bp
from ..services.child_profile_manager import ChildProfileManager
from ..services.child_health_intent_recognizer import ChildHealthIntentRecognizer
from ..services.child_health_advice_generator import ChildHealthAdviceGenerator
from ..services.emergency_detector import EmergencyDetector
from ..services.content_safety_filter import ContentSafetyFilter
from ..services.medical_disclaimer_manager import MedicalDisclaimerManager
from ..services.audit_logger import AuditLogger
from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime


@api_bp.route('/chat', methods=['POST'])
def child_health_chat():
    """
    儿童健康聊天接口
    
    支持基于儿童档案的个性化健康咨询
    支持多渠道交互（文字、语音）和移动端优化
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400
        
        # 必需参数验证
        message = data.get('message', '').strip()
        if not message:
            return jsonify({'error': '消息内容不能为空'}), 400
        
        # 可选参数
        child_id = data.get('child_id')  # 儿童ID，可选
        parent_id = data.get('parent_id', 'default_parent')  # 家长ID
        session_id = data.get('session_id', str(uuid.uuid4()))  # 会话ID
        input_type = data.get('input_type', 'text')  # 输入类型：text, voice
        output_format = data.get('output_format', 'standard')  # 输出格式：standard, mobile, voice
        is_emergency = data.get('is_emergency', False)  # 是否紧急咨询
        
        # 初始化服务
        profile_manager = ChildProfileManager()
        intent_recognizer = ChildHealthIntentRecognizer()
        advice_generator = ChildHealthAdviceGenerator()
        emergency_detector = EmergencyDetector()
        safety_filter = ContentSafetyFilter()
        disclaimer_manager = MedicalDisclaimerManager()
        audit_logger = AuditLogger()
        
        # 记录请求日志
        audit_logger.log_chat_request(parent_id, child_id, message, session_id)
        
        # 内容安全检查
        safety_check = safety_filter.check_content_safety(message)
        if not safety_check['is_safe']:
            response = {
                'session_id': session_id,
                'response': safety_check['safe_response'],
                'safety_warning': safety_check['warning'],
                'timestamp': datetime.now().isoformat()
            }
            audit_logger.log_chat_response(parent_id, child_id, response, session_id)
            return jsonify(response)
        
        # 获取儿童档案信息
        child_profile = None
        if child_id:
            child_profile = profile_manager.get_child_profile(child_id)
            if not child_profile:
                return jsonify({'error': '未找到指定的儿童档案'}), 404
        
        # 构建上下文信息
        context = _build_chat_context(child_profile, parent_id, session_id)
        
        # 紧急情况检测
        emergency_result = emergency_detector.detect_emergency(message, context)
        if emergency_result['is_emergency']:
            response = _handle_emergency_situation(
                emergency_result, child_profile, session_id, disclaimer_manager
            )
            audit_logger.log_chat_response(parent_id, child_id, response, session_id)
            return jsonify(response)
        
        # 意图识别
        intent_result = intent_recognizer.recognize_intent(message, context)
        
        # 生成建议
        if child_profile:
            advice = advice_generator.generate_advice(child_profile, message, intent_result)
        else:
            # 没有儿童档案时提供通用建议
            advice = _generate_general_advice(message, intent_result, advice_generator)
        
        # 添加医疗免责声明
        advice_with_disclaimer = disclaimer_manager.add_disclaimer(advice, intent_result)
        
        # 构建响应
        response = _build_chat_response(
            advice_with_disclaimer, intent_result, child_profile, session_id, 
            output_format, is_emergency
        )
        
        # 记录响应日志
        audit_logger.log_chat_response(parent_id, child_id, response, session_id)
        
        return jsonify(response)
        
    except Exception as e:
        # 错误处理
        error_response = {
            'error': '服务暂时不可用，请稍后重试',
            'session_id': session_id if 'session_id' in locals() else str(uuid.uuid4()),
            'timestamp': datetime.now().isoformat()
        }
        
        # 记录错误日志
        if 'audit_logger' in locals():
            audit_logger.log_error('chat_api_error', str(e), {
                'parent_id': parent_id if 'parent_id' in locals() else None,
                'child_id': child_id if 'child_id' in locals() else None,
                'message': message if 'message' in locals() else None
            })
        
        return jsonify(error_response), 500


@api_bp.route('/chat/history', methods=['GET'])
def get_chat_history():
    """
    获取聊天历史记录
    """
    try:
        # 获取查询参数
        parent_id = request.args.get('parent_id')
        child_id = request.args.get('child_id')
        session_id = request.args.get('session_id')
        limit = int(request.args.get('limit', 50))
        
        if not parent_id:
            return jsonify({'error': '家长ID不能为空'}), 400
        
        # 初始化审计日志服务
        audit_logger = AuditLogger()
        
        # 获取聊天历史
        history = audit_logger.get_chat_history(
            parent_id=parent_id,
            child_id=child_id,
            session_id=session_id,
            limit=limit
        )
        
        return jsonify({
            'history': history,
            'total': len(history),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': '获取聊天历史失败',
            'timestamp': datetime.now().isoformat()
        }), 500


@api_bp.route('/chat/sessions', methods=['GET'])
def get_chat_sessions():
    """
    获取用户的聊天会话列表
    """
    try:
        parent_id = request.args.get('parent_id')
        if not parent_id:
            return jsonify({'error': '家长ID不能为空'}), 400
        
        # 初始化审计日志服务
        audit_logger = AuditLogger()
        
        # 获取会话列表
        sessions = audit_logger.get_chat_sessions(parent_id)
        
        return jsonify({
            'sessions': sessions,
            'total': len(sessions),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': '获取会话列表失败',
            'timestamp': datetime.now().isoformat()
        }), 500


@api_bp.route('/chat/emergency', methods=['POST'])
def emergency_chat():
    """
    紧急咨询快速响应接口
    
    专门处理紧急情况，提供快速响应机制
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400
        
        message = data.get('message', '').strip()
        if not message:
            return jsonify({'error': '消息内容不能为空'}), 400
        
        child_id = data.get('child_id')
        parent_id = data.get('parent_id', 'emergency_parent')
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        # 初始化紧急服务
        profile_manager = ChildProfileManager()
        emergency_detector = EmergencyDetector()
        disclaimer_manager = MedicalDisclaimerManager()
        audit_logger = AuditLogger()
        
        # 记录紧急请求
        audit_logger.log_emergency_request(parent_id, child_id, message, session_id)
        
        # 获取儿童档案
        child_profile = None
        if child_id:
            child_profile = profile_manager.get_child_profile(child_id)
        
        # 构建紧急上下文
        context = _build_chat_context(child_profile, parent_id, session_id)
        context['is_emergency'] = True
        
        # 紧急情况检测
        emergency_result = emergency_detector.detect_emergency(message, context)
        
        # 强制标记为紧急情况
        emergency_result['is_emergency'] = True
        if 'urgency_level' not in emergency_result:
            emergency_result['urgency_level'] = 'high'
        if 'emergency_type' not in emergency_result:
            emergency_result['emergency_type'] = '紧急咨询'
        
        # 生成紧急响应
        response = _handle_emergency_situation(
            emergency_result, child_profile, session_id, disclaimer_manager
        )
        
        # 添加快速操作
        response['quick_actions'] = [
            {'type': 'emergency_call', 'label': '拨打120', 'action': 'call:120'},
            {'type': 'hospital_location', 'label': '附近医院', 'action': 'location:hospital'},
            {'type': 'emergency_guide', 'label': '急救指南', 'action': 'guide:emergency'},
            {'type': 'continue_chat', 'label': '继续咨询', 'action': 'chat:continue'}
        ]
        
        # 记录紧急响应
        audit_logger.log_emergency_response(parent_id, child_id, response, session_id)
        
        return jsonify(response)
        
    except Exception as e:
        # 紧急情况下的错误处理
        emergency_response = {
            'session_id': session_id if 'session_id' in locals() else str(uuid.uuid4()),
            'is_emergency': True,
            'response': '系统暂时无法处理您的紧急咨询，请立即拨打120或前往最近的医院！',
            'immediate_actions': [
                '立即拨打急救电话120',
                '前往最近的医院急诊科',
                '保持冷静，观察患者状况'
            ],
            'emergency_contacts': ['急救电话: 120', '儿童医院急诊科'],
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(emergency_response), 200  # 紧急情况返回200确保前端能正常处理


@api_bp.route('/chat/voice', methods=['POST'])
def voice_chat():
    """
    语音聊天接口
    
    支持语音输入和语音输出优化
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400
        
        # 语音输入可能是转录后的文本或音频文件信息
        message = data.get('message', '').strip()
        audio_file = data.get('audio_file')  # 音频文件信息
        
        if not message and not audio_file:
            return jsonify({'error': '语音消息内容不能为空'}), 400
        
        # 如果有音频文件但没有文本，这里可以集成语音识别服务
        if audio_file and not message:
            # TODO: 集成语音识别服务（如Azure Speech Service, Google Speech-to-Text等）
            message = "语音识别功能暂未实现，请使用文字输入"
        
        child_id = data.get('child_id')
        parent_id = data.get('parent_id', 'voice_parent')
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        # 调用标准聊天接口，但指定语音输出格式
        chat_data = {
            'message': message,
            'child_id': child_id,
            'parent_id': parent_id,
            'session_id': session_id,
            'input_type': 'voice',
            'output_format': 'voice'
        }
        
        # 重用现有的聊天逻辑
        return child_health_chat_internal(chat_data)
        
    except Exception as e:
        return jsonify({
            'error': '语音服务暂时不可用',
            'session_id': session_id if 'session_id' in locals() else str(uuid.uuid4()),
            'timestamp': datetime.now().isoformat()
        }), 500


def child_health_chat_internal(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    内部聊天处理函数，供不同接口复用
    
    Args:
        data: 请求数据
        
    Returns:
        dict: 响应数据
    """
    # 这里可以复用child_health_chat的核心逻辑
    # 为了简化，暂时返回基本响应
    return {
        'session_id': data.get('session_id', str(uuid.uuid4())),
        'response': '语音聊天功能正在开发中',
        'format': data.get('output_format', 'standard'),
        'timestamp': datetime.now().isoformat()
    }


def _build_chat_context(child_profile: Optional[Dict], parent_id: str, session_id: str) -> Dict[str, Any]:
    """
    构建聊天上下文信息
    
    Args:
        child_profile: 儿童档案信息
        parent_id: 家长ID
        session_id: 会话ID
        
    Returns:
        dict: 上下文信息
    """
    context = {
        'parent_id': parent_id,
        'session_id': session_id,
        'timestamp': datetime.now().isoformat()
    }
    
    if child_profile:
        context.update({
            'child_id': child_profile.get('id'),
            'child_name': child_profile.get('name'),
            'age_group': child_profile.get('age_group'),
            'age_months': child_profile.get('current_age_months'),
            'gender': child_profile.get('gender'),
            'special_conditions': child_profile.get('special_conditions', {}),
            'development_stage': child_profile.get('development_stage', '')
        })
    
    return context


def _handle_emergency_situation(emergency_result: Dict, child_profile: Optional[Dict], 
                               session_id: str, disclaimer_manager) -> Dict[str, Any]:
    """
    处理紧急情况
    
    Args:
        emergency_result: 紧急情况检测结果
        child_profile: 儿童档案
        session_id: 会话ID
        disclaimer_manager: 免责声明管理器
        
    Returns:
        dict: 紧急情况响应
    """
    child_name = child_profile.get('name', '您的孩子') if child_profile else '您的孩子'
    
    response = {
        'session_id': session_id,
        'is_emergency': True,
        'emergency_type': emergency_result.get('emergency_type', '未知紧急情况'),
        'urgency_level': emergency_result.get('urgency_level', 'high'),
        'response': f'这是关于{child_name}的紧急情况！请立即采取以下行动：',
        'immediate_actions': emergency_result.get('immediate_actions', [
            '立即联系儿科医生或拨打急救电话',
            '如果情况严重，直接前往医院急诊科',
            '在等待专业帮助时，保持冷静并观察孩子状况'
        ]),
        'emergency_contacts': [
            '急救电话: 120',
            '儿童医院急诊科',
            '您的儿科医生'
        ],
        'safety_reminders': [
            '保持冷静，不要惊慌',
            '如实告知医生孩子的症状和情况',
            '准备好孩子的基本信息和病史'
        ],
        'medical_disclaimer': disclaimer_manager.get_emergency_disclaimer(),
        'timestamp': datetime.now().isoformat()
    }
    
    return response


def _generate_general_advice(message: str, intent_result: Dict, advice_generator) -> Dict[str, Any]:
    """
    生成通用建议（当没有儿童档案时）
    
    Args:
        message: 用户消息
        intent_result: 意图识别结果
        advice_generator: 建议生成器
        
    Returns:
        dict: 通用建议
    """
    # 创建虚拟的儿童档案用于生成通用建议
    general_profile = {
        'name': '您的孩子',
        'age_group': '6-12',  # 使用中间年龄段作为默认
        'current_age_months': 96,  # 8岁
        'gender': '',
        'special_conditions': {}
    }
    
    advice = advice_generator.generate_advice(general_profile, message, intent_result)
    
    # 添加提示信息，建议创建儿童档案
    advice['profile_suggestion'] = {
        'message': '为了获得更个性化的建议，建议您创建孩子的专属档案',
        'benefits': [
            '根据孩子的具体年龄提供针对性建议',
            '考虑孩子的特殊情况和需求',
            '跟踪孩子的成长进展',
            '获得更准确的发展指导'
        ],
        'create_profile_url': '/api/children'
    }
    
    return advice


def _build_chat_response(advice: Dict, intent_result: Dict, child_profile: Optional[Dict], 
                        session_id: str, output_format: str = 'standard', 
                        is_emergency: bool = False) -> Dict[str, Any]:
    """
    构建聊天响应
    
    Args:
        advice: 建议内容
        intent_result: 意图识别结果
        child_profile: 儿童档案
        session_id: 会话ID
        
    Returns:
        dict: 聊天响应
    """
    # 基础响应结构
    base_response = {
        'session_id': session_id,
        'response': advice.get('summary', ''),
        'detailed_advice': advice.get('main_content', {}),
        'additional_info': advice.get('additional_info', {}),
        'safety_info': advice.get('safety_info', {}),
        'follow_up': advice.get('follow_up', {}),
        'intent_info': {
            'recognized_intent': intent_result.get('intent', 'unknown'),
            'intent_description': intent_result.get('intent_description', ''),
            'confidence': intent_result.get('confidence', 0.0)
        },
        'child_context': {
            'has_profile': child_profile is not None,
            'child_name': child_profile.get('name', '') if child_profile else '',
            'age_group': child_profile.get('age_group', '') if child_profile else ''
        },
        'suggestions': {
            'related_topics': advice.get('follow_up', {}).get('related_topics', []),
            'next_steps': advice.get('follow_up', {}).get('next_steps', [])
        },
        'timestamp': datetime.now().isoformat()
    }
    
    # 根据输出格式调整响应
    if output_format == 'mobile':
        response = _format_for_mobile(base_response, is_emergency)
    elif output_format == 'voice':
        response = _format_for_voice(base_response, is_emergency)
    else:
        response = base_response
    
    # 如果没有儿童档案，添加创建档案的建议
    if not child_profile and 'profile_suggestion' in advice:
        response['profile_suggestion'] = advice['profile_suggestion']
    
    return response


def _format_for_mobile(response: Dict[str, Any], is_emergency: bool = False) -> Dict[str, Any]:
    """
    格式化为移动端友好的响应
    
    Args:
        response: 基础响应
        is_emergency: 是否紧急情况
        
    Returns:
        dict: 移动端优化的响应
    """
    mobile_response = {
        'session_id': response['session_id'],
        'format': 'mobile',
        'is_emergency': is_emergency,
        'timestamp': response['timestamp']
    }
    
    # 简化的主要回复
    mobile_response['main_message'] = response['response']
    
    # 关键建议（移动端显示前3条）
    detailed_advice = response.get('detailed_advice', {})
    key_recommendations = detailed_advice.get('key_recommendations', [])
    mobile_response['key_points'] = key_recommendations[:3] if key_recommendations else []
    
    # 紧急情况特殊处理
    if is_emergency:
        mobile_response['priority'] = 'high'
        mobile_response['action_required'] = True
        safety_info = response.get('safety_info', {})
        if 'emergency_warning' in safety_info:
            mobile_response['emergency_actions'] = safety_info['emergency_warning'].get('actions', [])
    
    # 安全提醒（移动端只显示最重要的）
    safety_info = response.get('safety_info', {})
    safety_reminders = safety_info.get('safety_reminders', [])
    if safety_reminders:
        mobile_response['safety_reminder'] = safety_reminders[0]  # 只显示第一条
    
    # 医疗免责声明（简化版）
    medical_disclaimer = safety_info.get('medical_disclaimer', '')
    if medical_disclaimer:
        mobile_response['disclaimer'] = '本建议仅供参考，如有疑虑请咨询专业医生'
    
    # 后续建议（移动端只显示2条）
    suggestions = response.get('suggestions', {})
    next_steps = suggestions.get('next_steps', [])
    mobile_response['next_steps'] = next_steps[:2] if next_steps else []
    
    # 儿童信息
    child_context = response.get('child_context', {})
    if child_context.get('has_profile'):
        mobile_response['child_info'] = {
            'name': child_context.get('child_name', ''),
            'age_group': child_context.get('age_group', '')
        }
    
    # 快速操作按钮
    mobile_response['quick_actions'] = _generate_mobile_quick_actions(response, is_emergency)
    
    return mobile_response


def _format_for_voice(response: Dict[str, Any], is_emergency: bool = False) -> Dict[str, Any]:
    """
    格式化为语音友好的响应
    
    Args:
        response: 基础响应
        is_emergency: 是否紧急情况
        
    Returns:
        dict: 语音优化的响应
    """
    voice_response = {
        'session_id': response['session_id'],
        'format': 'voice',
        'is_emergency': is_emergency,
        'timestamp': response['timestamp']
    }
    
    # 语音回复文本（优化为口语化）
    main_message = response['response']
    voice_response['speech_text'] = _convert_to_speech_text(main_message, is_emergency)
    
    # 语音回复的结构化内容
    voice_response['speech_segments'] = []
    
    # 主要建议段落
    if main_message:
        voice_response['speech_segments'].append({
            'type': 'main_advice',
            'text': voice_response['speech_text'],
            'priority': 'high' if is_emergency else 'normal'
        })
    
    # 关键要点（语音版本，最多3个）
    detailed_advice = response.get('detailed_advice', {})
    key_recommendations = detailed_advice.get('key_recommendations', [])
    if key_recommendations:
        key_points_text = '主要建议包括：' + '；'.join(key_recommendations[:3])
        voice_response['speech_segments'].append({
            'type': 'key_points',
            'text': key_points_text,
            'priority': 'normal'
        })
    
    # 安全提醒（语音版本）
    safety_info = response.get('safety_info', {})
    safety_reminders = safety_info.get('safety_reminders', [])
    if safety_reminders and not is_emergency:  # 非紧急情况才播报安全提醒
        safety_text = '请注意：' + safety_reminders[0]
        voice_response['speech_segments'].append({
            'type': 'safety_reminder',
            'text': safety_text,
            'priority': 'low'
        })
    
    # 紧急情况特殊处理
    if is_emergency:
        voice_response['speech_segments'].insert(0, {
            'type': 'emergency_alert',
            'text': '这是紧急情况！请立即采取行动！',
            'priority': 'critical'
        })
    
    # 语音播放设置
    voice_response['audio_settings'] = {
        'speed': 'normal' if not is_emergency else 'fast',
        'emphasis': 'high' if is_emergency else 'normal',
        'pause_between_segments': 1.0 if not is_emergency else 0.5
    }
    
    # 完整的语音文本（用于TTS）
    full_speech_text = ' '.join([segment['text'] for segment in voice_response['speech_segments']])
    voice_response['full_speech_text'] = full_speech_text
    
    # 儿童信息（语音版本）
    child_context = response.get('child_context', {})
    if child_context.get('has_profile'):
        child_name = child_context.get('child_name', '')
        if child_name:
            voice_response['child_reference'] = f'关于{child_name}的建议'
    
    return voice_response


def _generate_mobile_quick_actions(response: Dict[str, Any], is_emergency: bool = False) -> List[Dict[str, str]]:
    """
    生成移动端快速操作按钮
    
    Args:
        response: 响应数据
        is_emergency: 是否紧急情况
        
    Returns:
        list: 快速操作按钮列表
    """
    quick_actions = []
    
    if is_emergency:
        quick_actions.extend([
            {'type': 'emergency_call', 'label': '拨打急救电话', 'action': 'call:120'},
            {'type': 'hospital_location', 'label': '查找附近医院', 'action': 'location:hospital'},
            {'type': 'emergency_guide', 'label': '急救指南', 'action': 'guide:emergency'}
        ])
    else:
        # 根据意图添加相关快速操作
        intent_info = response.get('intent_info', {})
        intent = intent_info.get('recognized_intent', '')
        
        if intent == 'nutrition_feeding':
            quick_actions.extend([
                {'type': 'nutrition_guide', 'label': '营养指南', 'action': 'guide:nutrition'},
                {'type': 'meal_planner', 'label': '制定食谱', 'action': 'tool:meal_planner'}
            ])
        elif intent == 'growth_development':
            quick_actions.extend([
                {'type': 'growth_tracker', 'label': '成长记录', 'action': 'tool:growth_tracker'},
                {'type': 'milestone_check', 'label': '发育里程碑', 'action': 'guide:milestones'}
            ])
        elif intent == 'behavior_psychology':
            quick_actions.extend([
                {'type': 'behavior_tips', 'label': '行为指导', 'action': 'guide:behavior'},
                {'type': 'emotion_support', 'label': '情绪支持', 'action': 'guide:emotion'}
            ])
        elif intent == 'safety_prevention':
            quick_actions.extend([
                {'type': 'safety_checklist', 'label': '安全检查', 'action': 'tool:safety_checklist'},
                {'type': 'first_aid', 'label': '急救知识', 'action': 'guide:first_aid'}
            ])
        
        # 通用快速操作
        quick_actions.extend([
            {'type': 'ask_more', 'label': '继续咨询', 'action': 'chat:continue'},
            {'type': 'save_advice', 'label': '保存建议', 'action': 'save:advice'},
            {'type': 'share', 'label': '分享', 'action': 'share:advice'}
        ])
    
    return quick_actions[:6]  # 最多显示6个快速操作


def _convert_to_speech_text(text: str, is_emergency: bool = False) -> str:
    """
    将文本转换为语音友好的格式
    
    Args:
        text: 原始文本
        is_emergency: 是否紧急情况
        
    Returns:
        str: 语音友好的文本
    """
    if not text:
        return ''
    
    # 紧急情况的语音处理
    if is_emergency:
        return f'紧急提醒：{text}请立即采取行动！'
    
    # 常规文本的语音优化
    speech_text = text
    
    # 替换一些书面语为口语
    replacements = {
        '建议您': '建议你',
        '请您': '请你',
        '您的孩子': '你的孩子',
        '您可以': '你可以',
        '如果您': '如果你',
        '。': '，',  # 句号改为逗号，语音更自然
        '；': '，',  # 分号改为逗号
    }
    
    for old, new in replacements.items():
        speech_text = speech_text.replace(old, new)
    
    # 添加语音停顿标记
    speech_text = speech_text.replace('，', '，[pause]')
    
    return speech_text