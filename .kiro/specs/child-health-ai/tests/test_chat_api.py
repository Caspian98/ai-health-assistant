"""
儿童健康聊天API测试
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
        'current_age_months': 66,  # 5.5岁
        'age_group': '0-6',
        'special_conditions': {},
        'development_stage': 'preschool'
    }


class TestChatAPI:
    """聊天API测试类"""
    
    def test_chat_without_message(self, client):
        """测试没有消息内容的请求"""
        response = client.post('/api/chat', 
                             json={},
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert '请求数据不能为空' in data['error']
    
    def test_chat_with_empty_message(self, client):
        """测试空消息内容的请求"""
        response = client.post('/api/chat',
                             json={'message': '   '},
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert '消息内容不能为空' in data['error']
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ChildHealthIntentRecognizer')
    @patch('app.api.chat.ChildHealthAdviceGenerator')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_chat_without_child_profile(self, mock_audit, mock_disclaimer, mock_safety,
                                      mock_emergency, mock_advice, mock_intent, mock_profile,
                                      client):
        """测试没有儿童档案的聊天"""
        # 设置模拟对象
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
        mock_safety.return_value = mock_safety_instance
        
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {'is_emergency': False}
        mock_emergency.return_value = mock_emergency_instance
        
        mock_intent_instance = Mock()
        mock_intent_instance.recognize_intent.return_value = {
            'intent': 'growth_development',
            'intent_description': '生长发育咨询',
            'confidence': 0.8,
            'matches': ['发育'],
            'keywords': ['孩子', '发育']
        }
        mock_intent.return_value = mock_intent_instance
        
        mock_advice_instance = Mock()
        mock_advice_instance.generate_advice.return_value = {
            'summary': '关于孩子发育的建议',
            'main_content': {
                'title': '生长发育建议',
                'key_recommendations': ['观察孩子发展', '提供营养支持']
            },
            'profile_suggestion': {
                'message': '建议创建儿童档案',
                'benefits': ['个性化建议']
            }
        }
        mock_advice.return_value = mock_advice_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.add_disclaimer.return_value = {
            'summary': '关于孩子发育的建议',
            'main_content': {
                'title': '生长发育建议',
                'key_recommendations': ['观察孩子发展', '提供营养支持']
            },
            'safety_info': {
                'medical_disclaimer': '本建议仅供参考'
            },
            'profile_suggestion': {
                'message': '建议创建儿童档案',
                'benefits': ['个性化建议']
            }
        }
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
        
        # 发送请求
        response = client.post('/api/chat',
                             json={
                                 'message': '我的孩子发育正常吗？',
                                 'parent_id': 'test_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证响应结构
        assert 'session_id' in data
        assert 'response' in data
        assert 'detailed_advice' in data
        assert 'intent_info' in data
        assert 'child_context' in data
        assert 'timestamp' in data
        
        # 验证没有儿童档案的情况
        assert data['child_context']['has_profile'] is False
        assert 'profile_suggestion' in data
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ChildHealthIntentRecognizer')
    @patch('app.api.chat.ChildHealthAdviceGenerator')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_chat_with_child_profile(self, mock_audit, mock_disclaimer, mock_safety,
                                   mock_emergency, mock_advice, mock_intent, mock_profile,
                                   client, sample_child_profile):
        """测试有儿童档案的聊天"""
        # 设置模拟对象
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
            'confidence': 0.9,
            'matches': ['营养', '吃饭'],
            'keywords': ['孩子', '营养', '吃饭']
        }
        mock_intent.return_value = mock_intent_instance
        
        mock_advice_instance = Mock()
        mock_advice_instance.generate_advice.return_value = {
            'summary': f'关于{sample_child_profile["name"]}的营养建议',
            'main_content': {
                'title': '营养喂养建议',
                'key_recommendations': ['均衡饮食', '定时进餐']
            },
            'additional_info': {
                'age_specific_tips': ['5-6岁孩子的营养特点']
            },
            'safety_info': {
                'safety_reminders': ['注意食物安全']
            },
            'follow_up': {
                'related_topics': ['健康饮食习惯'],
                'next_steps': ['观察孩子食欲变化']
            }
        }
        mock_advice.return_value = mock_advice_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.add_disclaimer.return_value = {
            'summary': f'关于{sample_child_profile["name"]}的营养建议',
            'main_content': {
                'title': '营养喂养建议',
                'key_recommendations': ['均衡饮食', '定时进餐']
            },
            'additional_info': {
                'age_specific_tips': ['5-6岁孩子的营养特点']
            },
            'safety_info': {
                'safety_reminders': ['注意食物安全'],
                'medical_disclaimer': '本建议仅供参考'
            },
            'follow_up': {
                'related_topics': ['健康饮食习惯'],
                'next_steps': ['观察孩子食欲变化']
            }
        }
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
        
        # 发送请求
        response = client.post('/api/chat',
                             json={
                                 'message': '孩子不爱吃饭怎么办？',
                                 'child_id': 'test_child_001',
                                 'parent_id': 'test_parent_001'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证响应结构
        assert 'session_id' in data
        assert 'response' in data
        assert 'detailed_advice' in data
        assert 'additional_info' in data
        assert 'safety_info' in data
        assert 'follow_up' in data
        assert 'intent_info' in data
        assert 'child_context' in data
        assert 'suggestions' in data
        assert 'timestamp' in data
        
        # 验证有儿童档案的情况
        assert data['child_context']['has_profile'] is True
        assert data['child_context']['child_name'] == sample_child_profile['name']
        assert data['child_context']['age_group'] == sample_child_profile['age_group']
        
        # 验证意图识别结果
        assert data['intent_info']['recognized_intent'] == 'nutrition_feeding'
        assert data['intent_info']['confidence'] == 0.9
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ChildHealthIntentRecognizer')
    @patch('app.api.chat.ChildHealthAdviceGenerator')
    @patch('app.api.chat.EmergencyDetector')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.MedicalDisclaimerManager')
    @patch('app.api.chat.AuditLogger')
    def test_chat_emergency_situation(self, mock_audit, mock_disclaimer, mock_safety,
                                    mock_emergency, mock_advice, mock_intent, mock_profile,
                                    client, sample_child_profile):
        """测试紧急情况处理"""
        # 设置模拟对象
        mock_profile_instance = Mock()
        mock_profile_instance.get_child_profile.return_value = sample_child_profile
        mock_profile.return_value = mock_profile_instance
        
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
        mock_safety.return_value = mock_safety_instance
        
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {
            'is_emergency': True,
            'emergency_type': '高热',
            'urgency_level': 'high',
            'immediate_actions': [
                '立即测量体温',
                '物理降温',
                '联系医生'
            ]
        }
        mock_emergency.return_value = mock_emergency_instance
        
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.get_emergency_disclaimer.return_value = '紧急情况免责声明'
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
        
        # 发送紧急情况请求
        response = client.post('/api/chat',
                             json={
                                 'message': '孩子发高烧39度，很急！',
                                 'child_id': 'test_child_001',
                                 'parent_id': 'test_parent_001'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证紧急情况响应
        assert data['is_emergency'] is True
        assert data['emergency_type'] == '高热'
        assert data['urgency_level'] == 'high'
        assert 'immediate_actions' in data
        assert 'emergency_contacts' in data
        assert 'safety_reminders' in data
        assert 'medical_disclaimer' in data
        assert len(data['immediate_actions']) > 0
    
    @patch('app.api.chat.ChildProfileManager')
    @patch('app.api.chat.ContentSafetyFilter')
    @patch('app.api.chat.AuditLogger')
    def test_chat_unsafe_content(self, mock_audit, mock_safety, mock_profile, client):
        """测试不安全内容处理"""
        # 设置模拟对象
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {
            'is_safe': False,
            'safe_response': '抱歉，我无法回答这个问题。请咨询专业人士。',
            'warning': '内容包含不适宜信息'
        }
        mock_safety.return_value = mock_safety_instance
        
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
        
        # 发送不安全内容请求
        response = client.post('/api/chat',
                             json={
                                 'message': '不适宜的内容',
                                 'parent_id': 'test_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证安全过滤响应
        assert 'response' in data
        assert 'safety_warning' in data
        assert '抱歉，我无法回答这个问题' in data['response']
    
    def test_chat_invalid_child_id(self, client):
        """测试无效的儿童ID"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile:
            mock_profile_instance = Mock()
            mock_profile_instance.get_child_profile.return_value = None
            mock_profile.return_value = mock_profile_instance
            
            response = client.post('/api/chat',
                                 json={
                                     'message': '孩子怎么样？',
                                     'child_id': 'invalid_child_id',
                                     'parent_id': 'test_parent'
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 404
            data = json.loads(response.data)
            assert 'error' in data
            assert '未找到指定的儿童档案' in data['error']
    
    @patch('app.api.chat.AuditLogger')
    def test_get_chat_history(self, mock_audit, client):
        """测试获取聊天历史"""
        mock_audit_instance = Mock()
        mock_audit_instance.get_chat_history.return_value = [
            {
                'id': '1',
                'message': '孩子发育正常吗？',
                'response': '孩子发育看起来正常',
                'timestamp': '2024-01-01T10:00:00'
            }
        ]
        mock_audit.return_value = mock_audit_instance
        
        response = client.get('/api/chat/history?parent_id=test_parent')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'history' in data
        assert 'total' in data
        assert len(data['history']) == 1
        assert data['total'] == 1
    
    def test_get_chat_history_without_parent_id(self, client):
        """测试没有家长ID的聊天历史请求"""
        response = client.get('/api/chat/history')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert '家长ID不能为空' in data['error']
    
    @patch('app.api.chat.AuditLogger')
    def test_get_chat_sessions(self, mock_audit, client):
        """测试获取聊天会话列表"""
        mock_audit_instance = Mock()
        mock_audit_instance.get_chat_sessions.return_value = [
            {
                'session_id': 'session_1',
                'start_time': '2024-01-01T10:00:00',
                'last_activity': '2024-01-01T10:30:00',
                'message_count': 5
            }
        ]
        mock_audit.return_value = mock_audit_instance
        
        response = client.get('/api/chat/sessions?parent_id=test_parent')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'sessions' in data
        assert 'total' in data
        assert len(data['sessions']) == 1
        assert data['total'] == 1
    
    def test_get_chat_sessions_without_parent_id(self, client):
        """测试没有家长ID的会话列表请求"""
        response = client.get('/api/chat/sessions')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert '家长ID不能为空' in data['error']


class TestChatContextBuilding:
    """聊天上下文构建测试"""
    
    def test_build_context_with_child_profile(self, sample_child_profile):
        """测试有儿童档案的上下文构建"""
        from app.api.chat import _build_chat_context
        
        context = _build_chat_context(sample_child_profile, 'test_parent', 'test_session')
        
        assert context['parent_id'] == 'test_parent'
        assert context['session_id'] == 'test_session'
        assert context['child_id'] == sample_child_profile['id']
        assert context['child_name'] == sample_child_profile['name']
        assert context['age_group'] == sample_child_profile['age_group']
        assert context['age_months'] == sample_child_profile['current_age_months']
        assert context['gender'] == sample_child_profile['gender']
        assert 'timestamp' in context
    
    def test_build_context_without_child_profile(self):
        """测试没有儿童档案的上下文构建"""
        from app.api.chat import _build_chat_context
        
        context = _build_chat_context(None, 'test_parent', 'test_session')
        
        assert context['parent_id'] == 'test_parent'
        assert context['session_id'] == 'test_session'
        assert 'child_id' not in context
        assert 'child_name' not in context
        assert 'age_group' not in context
        assert 'timestamp' in context


class TestEmergencyHandling:
    """紧急情况处理测试"""
    
    def test_handle_emergency_with_child_profile(self, sample_child_profile):
        """测试有儿童档案的紧急情况处理"""
        from app.api.chat import _handle_emergency_situation
        
        emergency_result = {
            'emergency_type': '高热',
            'urgency_level': 'high',
            'immediate_actions': ['立即测量体温', '物理降温']
        }
        
        mock_disclaimer = Mock()
        mock_disclaimer.get_emergency_disclaimer.return_value = '紧急免责声明'
        
        response = _handle_emergency_situation(
            emergency_result, sample_child_profile, 'test_session', mock_disclaimer
        )
        
        assert response['is_emergency'] is True
        assert response['emergency_type'] == '高热'
        assert response['urgency_level'] == 'high'
        assert len(response['immediate_actions']) == 2
        assert 'emergency_contacts' in response
        assert 'safety_reminders' in response
        assert 'medical_disclaimer' in response
        assert sample_child_profile['name'] in response['response']
    
    def test_handle_emergency_without_child_profile(self):
        """测试没有儿童档案的紧急情况处理"""
        from app.api.chat import _handle_emergency_situation
        
        emergency_result = {
            'emergency_type': '呼吸困难',
            'urgency_level': 'critical'
        }
        
        mock_disclaimer = Mock()
        mock_disclaimer.get_emergency_disclaimer.return_value = '紧急免责声明'
        
        response = _handle_emergency_situation(
            emergency_result, None, 'test_session', mock_disclaimer
        )
        
        assert response['is_emergency'] is True
        assert response['emergency_type'] == '呼吸困难'
        assert response['urgency_level'] == 'critical'
        assert '您的孩子' in response['response']


class TestGeneralAdvice:
    """通用建议生成测试"""
    
    def test_generate_general_advice(self):
        """测试通用建议生成"""
        from app.api.chat import _generate_general_advice
        
        intent_result = {
            'intent': 'growth_development',
            'confidence': 0.8
        }
        
        mock_advice_generator = Mock()
        mock_advice_generator.generate_advice.return_value = {
            'summary': '关于孩子发育的建议',
            'main_content': {'title': '发育建议'}
        }
        
        advice = _generate_general_advice('孩子发育问题', intent_result, mock_advice_generator)
        
        assert 'profile_suggestion' in advice
        assert 'message' in advice['profile_suggestion']
        assert 'benefits' in advice['profile_suggestion']
        assert 'create_profile_url' in advice['profile_suggestion']
        
        # 验证调用了建议生成器
        mock_advice_generator.generate_advice.assert_called_once()
        call_args = mock_advice_generator.generate_advice.call_args[0]
        assert call_args[0]['name'] == '您的孩子'
        assert call_args[0]['age_group'] == '6-12'


if __name__ == '__main__':
    pytest.main([__file__])