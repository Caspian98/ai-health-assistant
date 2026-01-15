"""
儿童健康聊天API集成测试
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


class TestChatIntegration:
    """聊天API集成测试"""
    
    def test_complete_chat_flow_standard_format(self, client):
        """测试完整的聊天流程 - 标准格式"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.ChildHealthIntentRecognizer') as mock_intent, \
             patch('app.api.chat.ChildHealthAdviceGenerator') as mock_advice, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.ContentSafetyFilter') as mock_safety, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置所有模拟服务
            self._setup_all_mocks(mock_profile, mock_intent, mock_advice, mock_emergency,
                                mock_safety, mock_disclaimer, mock_audit)
            
            # 发送标准聊天请求
            response = client.post('/api/chat',
                                 json={
                                     'message': '我的孩子最近不爱吃饭，应该怎么办？',
                                     'parent_id': 'test_parent_001'
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证标准响应结构
            self._verify_standard_response(data)
    
    def test_complete_chat_flow_mobile_format(self, client):
        """测试完整的聊天流程 - 移动端格式"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.ChildHealthIntentRecognizer') as mock_intent, \
             patch('app.api.chat.ChildHealthAdviceGenerator') as mock_advice, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.ContentSafetyFilter') as mock_safety, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置所有模拟服务
            self._setup_all_mocks(mock_profile, mock_intent, mock_advice, mock_emergency,
                                mock_safety, mock_disclaimer, mock_audit)
            
            # 发送移动端格式请求
            response = client.post('/api/chat',
                                 json={
                                     'message': '孩子睡眠不好，总是半夜醒来',
                                     'parent_id': 'test_parent_001',
                                     'output_format': 'mobile'
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证移动端响应结构
            self._verify_mobile_response(data)
    
    def test_complete_chat_flow_voice_format(self, client):
        """测试完整的聊天流程 - 语音格式"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.ChildHealthIntentRecognizer') as mock_intent, \
             patch('app.api.chat.ChildHealthAdviceGenerator') as mock_advice, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.ContentSafetyFilter') as mock_safety, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置所有模拟服务
            self._setup_all_mocks(mock_profile, mock_intent, mock_advice, mock_emergency,
                                mock_safety, mock_disclaimer, mock_audit)
            
            # 发送语音格式请求
            response = client.post('/api/chat',
                                 json={
                                     'message': '孩子发育是否正常？',
                                     'parent_id': 'test_parent_001',
                                     'output_format': 'voice'
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证语音响应结构
            self._verify_voice_response(data)
    
    def test_emergency_chat_endpoint(self, client):
        """测试紧急聊天接口"""
        with patch('app.api.chat.ChildProfileManager') as mock_profile, \
             patch('app.api.chat.EmergencyDetector') as mock_emergency, \
             patch('app.api.chat.MedicalDisclaimerManager') as mock_disclaimer, \
             patch('app.api.chat.AuditLogger') as mock_audit:
            
            # 设置紧急情况模拟
            mock_emergency_instance = Mock()
            mock_emergency_instance.detect_emergency.return_value = {
                'emergency_type': '高热',
                'urgency_level': 'high',
                'immediate_actions': ['立即测量体温', '物理降温', '联系医生']
            }
            mock_emergency.return_value = mock_emergency_instance
            
            mock_disclaimer_instance = Mock()
            mock_disclaimer_instance.get_emergency_disclaimer.return_value = '紧急情况免责声明'
            mock_disclaimer.return_value = mock_disclaimer_instance
            
            mock_audit_instance = Mock()
            mock_audit.return_value = mock_audit_instance
            
            # 发送紧急咨询请求
            response = client.post('/api/chat/emergency',
                                 json={
                                     'message': '孩子发高烧39.5度，很急！',
                                     'parent_id': 'emergency_parent'
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            # 验证紧急响应
            self._verify_emergency_response(data)
    
    def test_voice_chat_endpoint(self, client):
        """测试语音聊天接口"""
        # 测试文本输入
        response = client.post('/api/chat/voice',
                             json={
                                 'message': '孩子咳嗽怎么办？',
                                 'parent_id': 'voice_parent'
                             },
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # 验证语音接口基本响应
        assert 'session_id' in data
        assert 'response' in data
        assert 'format' in data
        assert 'timestamp' in data
    
    def test_chat_history_endpoint(self, client):
        """测试聊天历史接口"""
        with patch('app.api.chat.AuditLogger') as mock_audit:
            mock_audit_instance = Mock()
            mock_audit_instance.get_chat_history.return_value = [
                {
                    'id': '1',
                    'message': '孩子不爱吃饭',
                    'response': '建议调整饮食习惯',
                    'timestamp': '2024-01-01T10:00:00',
                    'intent': 'nutrition_feeding'
                },
                {
                    'id': '2',
                    'message': '孩子睡眠不好',
                    'response': '建立规律作息',
                    'timestamp': '2024-01-01T11:00:00',
                    'intent': 'sleep_habits'
                }
            ]
            mock_audit.return_value = mock_audit_instance
            
            response = client.get('/api/chat/history?parent_id=test_parent&limit=10')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            assert 'history' in data
            assert 'total' in data
            assert data['total'] == 2
            assert len(data['history']) == 2
    
    def test_chat_sessions_endpoint(self, client):
        """测试聊天会话接口"""
        with patch('app.api.chat.AuditLogger') as mock_audit:
            mock_audit_instance = Mock()
            mock_audit_instance.get_chat_sessions.return_value = [
                {
                    'session_id': 'session_001',
                    'start_time': '2024-01-01T10:00:00',
                    'last_activity': '2024-01-01T10:30:00',
                    'message_count': 5,
                    'topics': ['nutrition_feeding', 'sleep_habits']
                }
            ]
            mock_audit.return_value = mock_audit_instance
            
            response = client.get('/api/chat/sessions?parent_id=test_parent')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            
            assert 'sessions' in data
            assert 'total' in data
            assert data['total'] == 1
            assert len(data['sessions']) == 1
    
    def _setup_all_mocks(self, mock_profile, mock_intent, mock_advice, mock_emergency,
                        mock_safety, mock_disclaimer, mock_audit):
        """设置所有模拟服务"""
        # 档案管理器
        mock_profile_instance = Mock()
        mock_profile_instance.get_child_profile.return_value = None  # 没有儿童档案
        mock_profile.return_value = mock_profile_instance
        
        # 内容安全过滤器
        mock_safety_instance = Mock()
        mock_safety_instance.check_content_safety.return_value = {'is_safe': True}
        mock_safety.return_value = mock_safety_instance
        
        # 紧急情况检测器
        mock_emergency_instance = Mock()
        mock_emergency_instance.detect_emergency.return_value = {'is_emergency': False}
        mock_emergency.return_value = mock_emergency_instance
        
        # 意图识别器
        mock_intent_instance = Mock()
        mock_intent_instance.recognize_intent.return_value = {
            'intent': 'nutrition_feeding',
            'intent_description': '营养喂养',
            'confidence': 0.85,
            'matches': ['吃饭', '营养'],
            'keywords': ['孩子', '吃饭', '营养']
        }
        mock_intent.return_value = mock_intent_instance
        
        # 建议生成器
        mock_advice_instance = Mock()
        mock_advice_instance.generate_advice.return_value = {
            'summary': '关于孩子营养的专业建议',
            'main_content': {
                'title': '营养喂养建议',
                'introduction': '针对孩子不爱吃饭的问题，我为您提供以下建议',
                'key_recommendations': [
                    '建立规律的用餐时间',
                    '创造愉快的用餐环境',
                    '提供多样化的食物选择',
                    '避免强迫进食',
                    '以身作则，培养良好饮食习惯'
                ],
                'detailed_guidance': [
                    '每天固定用餐时间，帮助孩子建立生物钟',
                    '用餐时关闭电视，专心吃饭',
                    '让孩子参与食物准备过程',
                    '耐心引导，不要因为孩子不吃就发脾气'
                ]
            },
            'additional_info': {
                'age_specific_tips': [
                    '这个年龄段的孩子味觉正在发育',
                    '食物的颜色和形状对孩子很重要',
                    '适量的零食不会影响正餐'
                ],
                'development_context': '儿童的饮食习惯需要时间培养，家长要有耐心',
                'resources': [
                    '儿童营养指南',
                    '健康食谱推荐',
                    '营养师咨询'
                ]
            },
            'safety_info': {
                'safety_reminders': [
                    '注意食物过敏反应',
                    '避免给孩子过硬或过小的食物',
                    '确保食物新鲜卫生'
                ],
                'medical_disclaimer': '本建议仅供参考，如有营养不良等严重问题请咨询专业医生'
            },
            'follow_up': {
                'monitoring_suggestions': [
                    '观察孩子的食欲变化',
                    '记录孩子喜欢和不喜欢的食物',
                    '定期测量身高体重'
                ],
                'next_steps': [
                    '尝试新的食物搭配',
                    '调整用餐环境',
                    '如果问题持续，考虑咨询营养师'
                ],
                'related_topics': [
                    '健康零食选择',
                    '儿童营养补充',
                    '挑食问题解决'
                ]
            },
            'profile_suggestion': {
                'message': '为了获得更个性化的建议，建议您创建孩子的专属档案',
                'benefits': [
                    '根据孩子的具体年龄提供针对性建议',
                    '考虑孩子的特殊情况和需求',
                    '跟踪孩子的成长进展'
                ],
                'create_profile_url': '/api/children'
            }
        }
        mock_advice.return_value = mock_advice_instance
        
        # 免责声明管理器
        mock_disclaimer_instance = Mock()
        mock_disclaimer_instance.add_disclaimer.return_value = mock_advice_instance.generate_advice.return_value
        mock_disclaimer.return_value = mock_disclaimer_instance
        
        # 审计日志
        mock_audit_instance = Mock()
        mock_audit.return_value = mock_audit_instance
    
    def _verify_standard_response(self, data):
        """验证标准响应结构"""
        # 基本字段
        assert 'session_id' in data
        assert 'response' in data
        assert 'timestamp' in data
        
        # 详细建议
        assert 'detailed_advice' in data
        detailed_advice = data['detailed_advice']
        assert 'title' in detailed_advice
        assert 'key_recommendations' in detailed_advice
        
        # 意图信息
        assert 'intent_info' in data
        intent_info = data['intent_info']
        assert 'recognized_intent' in intent_info
        assert 'confidence' in intent_info
        
        # 儿童上下文
        assert 'child_context' in data
        child_context = data['child_context']
        assert 'has_profile' in child_context
        
        # 建议和后续步骤
        assert 'suggestions' in data
        assert 'additional_info' in data
        assert 'safety_info' in data
        assert 'follow_up' in data
        
        # 档案建议（因为没有儿童档案）
        assert 'profile_suggestion' in data
    
    def _verify_mobile_response(self, data):
        """验证移动端响应结构"""
        # 移动端特有字段
        assert data['format'] == 'mobile'
        assert 'main_message' in data
        assert 'key_points' in data
        assert 'quick_actions' in data
        
        # 验证关键建议数量限制
        assert len(data['key_points']) <= 3
        
        # 验证快速操作数量限制
        assert len(data['quick_actions']) <= 6
        
        # 验证快速操作结构
        if data['quick_actions']:
            action = data['quick_actions'][0]
            assert 'type' in action
            assert 'label' in action
            assert 'action' in action
    
    def _verify_voice_response(self, data):
        """验证语音响应结构"""
        # 语音特有字段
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
    
    def _verify_emergency_response(self, data):
        """验证紧急响应结构"""
        # 紧急情况标识
        assert data['is_emergency'] is True
        
        # 紧急信息
        assert 'emergency_type' in data
        assert 'urgency_level' in data
        assert 'immediate_actions' in data
        assert 'emergency_contacts' in data
        assert 'safety_reminders' in data
        assert 'medical_disclaimer' in data
        
        # 快速操作
        assert 'quick_actions' in data
        quick_actions = data['quick_actions']
        
        # 验证包含紧急联系操作
        call_actions = [action for action in quick_actions if 'call:120' in action.get('action', '')]
        assert len(call_actions) > 0


if __name__ == '__main__':
    pytest.main([__file__])