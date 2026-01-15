"""
儿童健康聊天API多渠道交互测试
"""
import pytest
import json
from unittest.mock import Mock, patch
from app import create_app
from app.database import create_tables


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['DATABASE'] = ':memory:'
    
    with app.app_context():
        create_tables()
        yield app


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture
def sample_child_profile():
    """示例儿童档案"""
    return {
        'id': 'test_child_001',
        'parent_id': 'test_parent_001',
        'name': '小明',
        'birth_date': '2018-05-15',
        'gender': 'male',
        'current_age_months': 66,
        'age_group': '0-6',
        'special_conditions': {},
        'development_stage': 'preschool'
    }


class TestMobileFormat:
    """移动端格式测试"""
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ChildHealthIntentRecognizer')
    @patch('app.api.chat.ChildHealthAdviceGenerator')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_mobile_format_response(self, mock_audit, mock_disclaimer, mock_safety,
                                  mock_emergency, mock_advice, mock_intent, mock_profile,
                                  client, sample_child_profile):
        """测试移动端格式响应"""
        # 设置模拟对象
        self._setup_mocks(mock_profile, mock_safety, mock_emergency, mock_intent, 
                         mock_advice, mock_disclaimer, mock_audit, sample_child_profile)
        
        # 发送移动端格式请求
        response = client.post('/api/chat',
                             json={
                                 'message': '孩子不爱吃饭怎么办？',
                                 'child_id': 'test_child_001',
                                 'parent_id': 'test_parent_001',
                                 'output_format': 'mobile'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证移动端格式特有字段
        assert data['format'] == 'mobile'
        assert 'main_message' in data
        assert 'key_points' in data
        assert 'quick_actions' in data
        assert len(data['key_points']) <= 3  # 移动端最多显示3条关键建议
        assert len(data['quick_actions']) <= 6  # 最多6个快速操作
        
        # 验证快速操作结构
        if data['quick_actions']:
            action = data['quick_actions'][0]
            assert 'type' in action
            assert 'label' in action
            assert 'action' in action
    
    def test_mobile_emergency_format(self, client):
        """测试移动端紧急情况格式"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.ContentSafetyFilter') as mock_safety, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置紧急情况模拟
            mock_safety_instance = Mock()
            mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
            mock_safety.return_value = mock_safety_instance
            
            mock_emergency_instance = Mock()
            mock_emergency_instance.detect_emergency.return_value = {
                'is_emergency': True,
                'emergency_type': '高热',
                'urgency_level': 'high',
                'immediate_actions': ['立即测量体温', '物理降温', '联系医生']
            }
            mock_emergency.return_value = mock_emergency_instance
            
            mock_disclaimer_instance = Mock()
            mock_disclaimer_instance.get_emergency_disclaimer.return_value = '紧急免责声明'
            mock_disclaimer.return_value = mock_disclaimer_instance
            
            mock_audit_instance = Mock()
            mock_audit.return_value = mock_audit_instance
            
            # 发送紧急情况的移动端请求
            response = client.post('/api/chat',
                                 json={
                                     'message': '孩子发高烧39度！',
                                     'parent_id': 'test_parent',
                                     'output_format': 'mobile',
                                     'is_emergency': True
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证紧急情况的移动端响应
            assert data['is_emergency'] is True
            assert 'emergency_actions' in data
            assert 'quick_actions' in data
            
            # 验证快速操作包含紧急联系方式
            quick_actions = data['quick_actions']
            emergency_actions = [action for action in quick_actions if action['type'] == 'emergency_call']
            assert len(emergency_actions) > 0
    
    def _setup_mocks(self, mock_profile, mock_safety, mock_emergency, mock_intent, 
                    mock_advice, mock_disclaimer, mock_audit, sample_child_profile):
        """设置模拟对象"""
        mock_profile_instance = Mock()
        mock_profile_instance.get_child_profile.return_value = sample_child_profile
        mock_profile.return_value = mock_profile_instance
        
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
        mock_safety.return_value = mock_safety_instance
        
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {'is_emergency': False}
        mock_emergency.return_value = mock_emergency_instance
        
        mock_intent_instance = Mock()
        mock_intent_instance.recognize_intent.return_value = {
            'intent': 'nutrition_feeding',
            'intent_description': '营养喂养',
            'confidence': 0.9
        }
        mock_intent.return_value = mock_intent_instance
        
        mock_advice_instance = Mock()
        mock_advice_instance.generate_advice.return_value = {
            'summary': '关于营养的建议',
            'main_content': {
                'key_recommendations': ['均衡饮食', '定时进餐', '多样化食物', '适量运动', '充足睡眠']
            },
            'additional_info': {'age_specific_tips': ['5-6岁营养特点']},
            'safety_info': {'safety_reminders': ['注意食物安全', '避免过敏食物']},
            'follow_up': {
                'next_steps': ['观察食欲变化', '记录饮食情况', '定期体检'],
                'related_topics': ['健康饮食习惯', '营养补充']
            }
        }
        mock_advice.return_value = mock_advice_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.add_disclaimer.return_value = mock_advice_instance.generate_advice.return_value
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance


class TestVoiceFormat:
    """语音格式测试"""
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ChildHealthIntentRecognizer')
    @patch('app.api.chat.ChildHealthAdviceGenerator')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_voice_format_response(self, mock_audit, mock_disclaimer, mock_safety,
                                 mock_emergency, mock_advice, mock_intent, mock_profile,
                                 client, sample_child_profile):
        """测试语音格式响应"""
        # 设置模拟对象
        self._setup_mocks(mock_profile, mock_safety, mock_emergency, mock_intent, 
                         mock_advice, mock_disclaimer, mock_audit, sample_child_profile)
        
        # 发送语音格式请求
        response = client.post('/api/chat',
                             json={
                                 'message': '孩子睡眠不好怎么办？',
                                 'child_id': 'test_child_001',
                                 'parent_id': 'test_parent_001',
                                 'output_format': 'voice'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证语音格式特有字段
        assert data['format'] == 'voice'
        assert 'speech_text' in data
        assert 'speech_segments' in data
        assert 'audio_settings' in data
        assert 'full_speech_text' in data
        
        # 验证语音段落结构
        if data['speech_segments']:
            segment = data['speech_segments'][0]
            assert 'type' in segment
            assert 'text' in segment
            assert 'priority' in segment
        
        # 验证音频设置
        audio_settings = data['audio_settings']
        assert 'speed' in audio_settings
        assert 'emphasis' in audio_settings
        assert 'pause_between_segments' in audio_settings
    
    def test_voice_emergency_format(self, client):
        """测试语音紧急情况格式"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.ContentSafetyFilter') as mock_safety, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置紧急情况模拟
            mock_safety_instance = Mock()
            mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
            mock_safety.return_value = mock_safety_instance
            
            mock_emergency_instance = Mock()
            mock_emergency_instance.detect_emergency.return_value = {
                'is_emergency': True,
                'emergency_type': '呼吸困难',
                'urgency_level': 'critical'
            }
            mock_emergency.return_value = mock_emergency_instance
            
            mock_disclaimer_instance = Mock()
            mock_disclaimer_instance.get_emergency_disclaimer.return_value = '紧急免责声明'
            mock_disclaimer.return_value = mock_disclaimer_instance
            
            mock_audit_instance = Mock()
            mock_audit.return_value = mock_audit_instance
            
            # 发送紧急情况的语音请求
            response = client.post('/api/chat',
                                 json={
                                     'message': '孩子呼吸困难！',
                                     'parent_id': 'test_parent',
                                     'output_format': 'voice',
                                     'is_emergency': True
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证紧急情况的语音响应
            assert data['is_emergency'] is True
            assert data['format'] == 'voice'
            
            # 验证语音设置针对紧急情况的调整
            audio_settings = data['audio_settings']
            assert audio_settings['speed'] == 'fast'  # 紧急情况语速加快
            assert audio_settings['emphasis'] == 'high'  # 高强调
            assert audio_settings['pause_between_segments'] == 0.5  # 减少停顿
            
            # 验证包含紧急警告段落
            speech_segments = data['speech_segments']
            emergency_segments = [s for s in speech_segments if s['type'] == 'emergency_alert']
            assert len(emergency_segments) > 0
            assert emergency_segments[0]['priority'] == 'critical'
    
    def _setup_mocks(self, mock_profile, mock_safety, mock_emergency, mock_intent, 
                    mock_advice, mock_disclaimer, mock_audit, sample_child_profile):
        """设置模拟对象"""
        mock_profile_instance = Mock()
        mock_profile_instance.get_child_profile.return_value = sample_child_profile
        mock_profile.return_value = mock_profile_instance
        
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
        mock_safety.return_value = mock_safety_instance
        
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {'is_emergency': False}
        mock_emergency.return_value = mock_emergency_instance
        
        mock_intent_instance = Mock()
        mock_intent_instance.recognize_intent.return_value = {
            'intent': 'sleep_habits',
            'intent_description': '睡眠习惯',
            'confidence': 0.8
        }
        mock_intent.return_value = mock_intent_instance
        
        mock_advice_instance = Mock()
        mock_advice_instance.generate_advice.return_value = {
            'summary': '关于睡眠的建议',
            'main_content': {
                'key_recommendations': ['规律作息', '睡前准备', '舒适环境']
            },
            'additional_info': {'age_specific_tips': ['学龄前睡眠特点']},
            'safety_info': {'safety_reminders': ['注意睡眠安全']},
            'follow_up': {
                'next_steps': ['观察睡眠质量', '调整作息时间'],
                'related_topics': ['睡眠环境', '睡前习惯']
            }
        }
        mock_advice.return_value = mock_advice_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.add_disclaimer.return_value = mock_advice_instance.generate_advice.return_value
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance


class TestEmergencyEndpoint:
    """紧急咨询接口测试"""
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_emergency_endpoint(self, mock_audit, mock_disclaimer, mock_emergency, mock_profile, client):
        """测试紧急咨询接口"""
        # 设置模拟对象
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {
            'emergency_type': '高热',
            'urgency_level': 'high',
            'immediate_actions': ['立即测量体温', '物理降温']
        }
        mock_emergency.return_value = mock_emergency_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.get_emergency_disclaimer.return_value = '紧急免责声明'
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
        
        # 发送紧急咨询请求
        response = client.post('/api/chat/emergency',
                             json={
                                 'message': '孩子发高烧不退！',
                                 'parent_id': 'test_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证紧急响应结构
        assert data['is_emergency'] is True
        assert 'emergency_type' in data
        assert 'urgency_level' in data
        assert 'immediate_actions' in data
        assert 'emergency_contacts' in data
        assert 'quick_actions' in data
        
        # 验证快速操作包含紧急联系
        quick_actions = data['quick_actions']
        call_actions = [action for action in quick_actions if action['action'] == 'call:120']
        assert len(call_actions) > 0
    
    def test_emergency_endpoint_error_handling(self, client):
        """测试紧急接口错误处理"""
        # 模拟服务异常
        with patch('app.api.chat.EmergencyDetector', side_effect=Exception('Service error')):
            response = client.post('/api/chat/emergency',
                                 json={
                                     'message': '紧急情况！',
                                     'parent_id': 'test_parent'
                                 },
                                 content_type='application/json')
            
            # 紧急情况下即使出错也要返回200，确保前端能处理
            assert response.status_code == 200
            data = json.loads(response.data)
            
            assert data['is_emergency'] is True
            assert '立即拨打急救电话120' in data['immediate_actions'][0]


class TestVoiceEndpoint:
    """语音接口测试"""
    
    def test_voice_endpoint_with_text(self, client):
        """测试语音接口文本输入"""
        response = client.post('/api/chat/voice',
                             json={
                                 'message': '孩子咳嗽怎么办？',
                                 'parent_id': 'test_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证语音响应基本结构
        assert 'session_id' in data
        assert 'response' in data
        assert 'format' in data
        assert 'timestamp' in data
    
    def test_voice_endpoint_with_audio_file(self, client):
        """测试语音接口音频文件输入"""
        response = client.post('/api/chat/voice',
                             json={
                                 'audio_file': {
                                     'filename': 'voice_message.wav',
                                     'duration': 5.2,
                                     'format': 'wav'
                                 },
                                 'parent_id': 'test_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 当前实现会提示语音识别功能未实现
        assert '语音识别功能暂未实现' in data['response']
    
    def test_voice_endpoint_empty_input(self, client):
        """测试语音接口空输入"""
        response = client.post('/api/chat/voice',
                             json={'parent_id': 'test_parent'},
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert '语音消息内容不能为空' in data['error']


class TestFormatUtilities:
    """格式化工具函数测试"""
    
    def test_convert_to_speech_text_normal(self):
        """测试普通文本转语音格式"""
        from app.api.chat import _convert_to_speech_text
        
        text = "建议您给孩子多喝水。如果您有疑虑，请咨询医生。"
        result = _convert_to_speech_text(text, False)
        
        # 验证书面语转口语
        assert '建议你' in result
        assert '如果你' in result
        assert '你的孩子' in result or '孩子' in result
        
        # 验证标点符号转换
        assert '，[pause]' in result
    
    def test_convert_to_speech_text_emergency(self):
        """测试紧急情况文本转语音格式"""
        from app.api.chat import _convert_to_speech_text
        
        text = "孩子发高烧，需要立即处理"
        result = _convert_to_speech_text(text, True)
        
        # 验证紧急情况前缀
        assert result.startswith('紧急提醒：')
        assert result.endswith('请立即采取行动！')
    
    def test_generate_mobile_quick_actions_emergency(self):
        """测试紧急情况移动端快速操作生成"""
        from app.api.chat import _generate_mobile_quick_actions
        
        response = {'intent_info': {'recognized_intent': 'emergency_child'}}
        actions = _generate_mobile_quick_actions(response, True)
        
        # 验证紧急操作
        action_types = [action['type'] for action in actions]
        assert 'emergency_call' in action_types
        assert 'hospital_location' in action_types
        assert 'emergency_guide' in action_types
    
    def test_generate_mobile_quick_actions_nutrition(self):
        """测试营养相关移动端快速操作生成"""
        from app.api.chat import _generate_mobile_quick_actions
        
        response = {'intent_info': {'recognized_intent': 'nutrition_feeding'}}
        actions = _generate_mobile_quick_actions(response, False)
        
        # 验证营养相关操作
        action_types = [action['type'] for action in actions]
        assert 'nutrition_guide' in action_types
        assert 'meal_planner' in action_types
        
        # 验证通用操作
        assert 'ask_more' in action_types
        assert 'save_advice' in action_types


if __name__ == '__main__':
    pytest.main([__file__])