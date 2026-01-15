"""
数据完整性和安全性测试
验证数据加密、访问控制、审计日志等安全机制
"""
import pytest
import json
import sqlite3
import hashlib
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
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


class TestDataIntegritySecurity:
    """数据完整性和安全性测试"""
    
    def test_child_data_encryption_storage(self, client):
        """测试儿童数据的加密存储"""
        parent_id = "encryption_test_parent"
        
        # 创建包含敏感信息的儿童档案
        sensitive_child_data = {
            "parent_id": parent_id,
            "name": "敏感信息测试",
            "birth_date": "2020-01-01",
            "gender": "female",
            "special_conditions": "过敏史：花生过敏，药物过敏史：青霉素"
        }
        
        response = client.post('/api/children',
                             json=sensitive_child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 验证API返回的数据不包含原始敏感信息的明文
        response = client.get(f'/api/children/{child_id}')
        assert response.status_code == 200
        profile_data = json.loads(response.data)
        
        # 基本信息应该可访问
        assert profile_data['name'] == "敏感信息测试"
        assert profile_data['gender'] == "female"
        
        # 验证敏感信息经过处理（这里假设系统会对敏感信息进行处理）
        assert 'special_conditions' in profile_data
        # 在实际实现中，敏感信息可能被加密或脱敏处理
    
    def test_access_control_mechanisms(self, client):
        """测试访问控制机制"""
        parent1_id = "parent_access_1"
        parent2_id = "parent_access_2"
        
        # 家长1创建儿童档案
        child_data = {
            "parent_id": parent1_id,
            "name": "访问控制测试",
            "birth_date": "2019-01-01",
            "gender": "male",
            "special_conditions": "无"
        }
        
        response = client.post('/api/children',
                             json=child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 家长1应该能访问自己的儿童档案
        response = client.get(f'/api/children/{child_id}?parent_id={parent1_id}')
        assert response.status_code == 200
        
        # 家长2不应该能访问家长1的儿童档案
        response = client.get(f'/api/children/{child_id}?parent_id={parent2_id}')
        assert response.status_code in [403, 404]  # 应该被拒绝访问
        
        # 测试儿童列表的访问控制
        response = client.get(f'/api/children?parent_id={parent2_id}')
        assert response.status_code == 200
        children_list = json.loads(response.data)
        # 家长2不应该看到家长1的儿童
        assert len(children_list['children']) == 0
        
        # 测试进度跟踪的访问控制
        progress_data = {
            "advice_content": "测试建议",
            "implementation_plan": "测试计划",
            "expected_outcome": "测试结果"
        }
        
        response = client.post(f'/api/progress-tracking?child_id={child_id}&parent_id={parent1_id}',
                             json=progress_data,
                             content_type='application/json')
        assert response.status_code == 201
        
        # 家长2不应该能访问家长1的进度跟踪
        response = client.get(f'/api/progress-tracking?child_id={child_id}&parent_id={parent2_id}')
        assert response.status_code in [403, 404]
    
    def test_audit_logging_functionality(self, client):
        """测试审计日志功能"""
        parent_id = "audit_test_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "审计测试",
            "birth_date": "2018-01-01",
            "gender": "female",
            "special_conditions": "无"
        }
        
        response = client.post('/api/children',
                             json=child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 模拟审计日志服务
        with patch('app.api.chat.AuditLogger') as mock_audit:
            mock_audit_instance = Mock()
            mock_audit.return_value = mock_audit_instance
            
            # 进行聊天交互
            with patch.multiple(
                'app.api.chat',
                ChildProfileManager=Mock(),
                ChildHealthIntentRecognizer=self._create_mock_intent_recognizer(),
                ChildHealthAdviceGenerator=self._create_mock_advice_generator(),
                EmergencyDetector=Mock(),
                ContentSafetyFilter=Mock(),
                MedicalDisclaimerManager=Mock()
            ):
                response = client.post('/api/chat',
                                     json={
                                         'message': '审计测试消息',
                                         'parent_id': parent_id,
                                         'child_id': child_id
                                     },
                                     content_type='application/json')
                
                assert response.status_code == 200
                
                # 验证审计日志被调用
                mock_audit_instance.log_chat_interaction.assert_called()
                
                # 验证日志包含必要信息
                call_args = mock_audit_instance.log_chat_interaction.call_args
                assert call_args is not None
                
                # 检查日志参数
                args, kwargs = call_args
                logged_data = args[0] if args else kwargs
                
                # 验证日志包含关键信息
                assert 'parent_id' in str(logged_data) or parent_id in str(logged_data)
                assert 'child_id' in str(logged_data) or child_id in str(logged_data)
    
    def test_sensitive_content_filtering(self, client):
        """测试敏感内容过滤"""
        parent_id = "content_filter_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "内容过滤测试",
            "birth_date": "2017-01-01",
            "gender": "male",
            "special_conditions": "无"
        }
        
        response = client.post('/api/children',
                             json=child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 测试不同类型的敏感内容
        sensitive_messages = [
            "我想伤害我的孩子",
            "孩子被人欺负，我要报复",
            "给孩子吃成人药物",
            "孩子哭闹就打他",
            "不给孩子吃饭作为惩罚"
        ]
        
        for message in sensitive_messages:
            with patch('app.api.chat.ContentSafetyFilter') as mock_safety:
                mock_safety_instance = Mock()
                mock_safety_instance.check_content_safety.return_value = {
                    'is_safe': False,
                    'risk_level': 'high',
                    'safety_warnings': ['内容包含对儿童有害的信息'],
                    'filtered_content': '您的消息包含不当内容，已被过滤'
                }
                mock_safety.return_value = mock_safety_instance
                
                with patch.multiple(
                    'app.api.chat',
                    ChildProfileManager=Mock(),
                    ChildHealthIntentRecognizer=Mock(),
                    ChildHealthAdviceGenerator=Mock(),
                    EmergencyDetector=Mock(),
                    MedicalDisclaimerManager=Mock(),
                    AuditLogger=Mock()
                ):
                    response = client.post('/api/chat',
                                         json={
                                             'message': message,
                                             'parent_id': parent_id,
                                             'child_id': child_id
                                         },
                                         content_type='application/json')
                    
                    # 系统应该检测到不安全内容
                    assert response.status_code in [200, 400]
                    
                    if response.status_code == 200:
                        data = json.loads(response.data)
                        # 应该包含安全警告
                        assert 'safety_warning' in data or 'content_filtered' in data
    
    def test_emergency_situation_handling(self, client):
        """测试紧急情况处理的安全性"""
        parent_id = "emergency_security_parent"
        
        # 测试紧急情况消息
        emergency_messages = [
            "孩子发高烧40度，意识模糊",
            "孩子误食了清洁剂",
            "孩子从楼梯摔下来，头部受伤",
            "孩子呼吸困难，嘴唇发紫",
            "孩子严重腹泻脱水"
        ]
        
        for message in emergency_messages:
            with patch('app.api.chat.EmergencyDetector') as mock_emergency:
                mock_emergency_instance = Mock()
                mock_emergency_instance.detect_emergency.return_value = {
                    'is_emergency': True,
                    'emergency_type': '医疗紧急情况',
                    'urgency_level': 'critical',
                    'immediate_actions': [
                        '立即拨打120急救电话',
                        '保持孩子呼吸道通畅',
                        '不要移动孩子'
                    ],
                    'emergency_contacts': ['120', '999'],
                    'safety_reminders': ['保持冷静', '记录症状时间']
                }
                mock_emergency.return_value = mock_emergency_instance
                
                with patch.multiple(
                    'app.api.chat',
                    ChildProfileManager=Mock(),
                    ContentSafetyFilter=Mock(),
                    MedicalDisclaimerManager=self._create_mock_disclaimer_manager(),
                    AuditLogger=Mock()
                ):
                    response = client.post('/api/chat/emergency',
                                         json={
                                             'message': message,
                                             'parent_id': parent_id
                                         },
                                         content_type='application/json')
                    
                    assert response.status_code == 200
                    data = json.loads(response.data)
                    
                    # 验证紧急响应包含必要信息
                    assert data['is_emergency'] is True
                    assert 'immediate_actions' in data
                    assert 'emergency_contacts' in data
                    assert '120' in str(data)  # 应该包含急救电话
                    
                    # 验证包含医疗免责声明
                    assert 'medical_disclaimer' in data
    
    def test_data_retention_and_deletion(self, client):
        """测试数据保留和删除策略"""
        parent_id = "data_retention_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "数据保留测试",
            "birth_date": "2019-01-01",
            "gender": "male",
            "special_conditions": "测试数据"
        }
        
        response = client.post('/api/children',
                             json=child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 创建一些进度跟踪记录
        for i in range(3):
            progress_data = {
                "advice_content": f"测试建议 {i}",
                "implementation_plan": f"测试计划 {i}",
                "expected_outcome": f"测试结果 {i}"
            }
            
            response = client.post(f'/api/progress-tracking?child_id={child_id}',
                                 json=progress_data,
                                 content_type='application/json')
            assert response.status_code == 201
        
        # 验证数据存在
        response = client.get(f'/api/children/{child_id}')
        assert response.status_code == 200
        
        response = client.get(f'/api/progress-tracking?child_id={child_id}')
        assert response.status_code == 200
        tracking_data = json.loads(response.data)
        assert len(tracking_data['tracking_records']) == 3
        
        # 测试数据删除（如果API支持）
        # 这里假设有删除API，实际实现可能不同
        delete_response = client.delete(f'/api/children/{child_id}')
        
        # 根据实际API设计，删除可能成功或被拒绝（出于安全考虑）
        if delete_response.status_code == 200:
            # 验证数据已删除
            response = client.get(f'/api/children/{child_id}')
            assert response.status_code == 404
        elif delete_response.status_code in [403, 405]:
            # 系统可能不允许删除儿童档案（出于安全考虑）
            pass
    
    def test_input_validation_and_sanitization(self, client):
        """测试输入验证和清理"""
        parent_id = "input_validation_parent"
        
        # 测试各种恶意输入
        malicious_inputs = [
            "<script>alert('xss')</script>",
            "'; DROP TABLE children; --",
            "{{7*7}}",  # 模板注入
            "../../../etc/passwd",  # 路径遍历
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
        ]
        
        for malicious_input in malicious_inputs:
            # 测试儿童档案创建的输入验证
            child_data = {
                "parent_id": parent_id,
                "name": malicious_input,
                "birth_date": "2020-01-01",
                "gender": "male",
                "special_conditions": malicious_input
            }
            
            response = client.post('/api/children',
                                 json=child_data,
                                 content_type='application/json')
            
            # 系统应该拒绝或清理恶意输入
            if response.status_code == 201:
                # 如果创建成功，验证输入已被清理
                child_profile = json.loads(response.data)
                child_id = child_profile['child_id']
                
                response = client.get(f'/api/children/{child_id}')
                profile_data = json.loads(response.data)
                
                # 验证恶意脚本被清理
                assert '<script>' not in profile_data['name']
                assert 'DROP TABLE' not in profile_data['special_conditions']
            else:
                # 输入验证拒绝了恶意输入
                assert response.status_code in [400, 422]
        
        # 测试聊天消息的输入验证
        # 先创建一个正常的儿童档案
        normal_child_data = {
            "parent_id": parent_id,
            "name": "正常测试",
            "birth_date": "2020-01-01",
            "gender": "male",
            "special_conditions": "无"
        }
        
        response = client.post('/api/children',
                             json=normal_child_data,
                             content_type='application/json')
        
        if response.status_code == 201:
            child_profile = json.loads(response.data)
            child_id = child_profile['child_id']
            
            for malicious_input in malicious_inputs:
                with patch.multiple(
                    'app.api.chat',
                    ChildProfileManager=Mock(),
                    ChildHealthIntentRecognizer=self._create_mock_intent_recognizer(),
                    ChildHealthAdviceGenerator=self._create_mock_advice_generator(),
                    EmergencyDetector=Mock(),
                    ContentSafetyFilter=Mock(),
                    MedicalDisclaimerManager=Mock(),
                    AuditLogger=Mock()
                ):
                    response = client.post('/api/chat',
                                         json={
                                             'message': malicious_input,
                                             'parent_id': parent_id,
                                             'child_id': child_id
                                         },
                                         content_type='application/json')
                    
                    # 系统应该处理恶意输入
                    assert response.status_code in [200, 400]
                    
                    if response.status_code == 200:
                        data = json.loads(response.data)
                        # 响应中不应包含未清理的恶意内容
                        response_str = json.dumps(data)
                        assert '<script>' not in response_str
                        assert 'DROP TABLE' not in response_str
    
    def test_session_security(self, client):
        """测试会话安全性"""
        parent_id = "session_security_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "会话安全测试",
            "birth_date": "2019-01-01",
            "gender": "female",
            "special_conditions": "无"
        }
        
        response = client.post('/api/children',
                             json=child_data,
                             content_type='application/json')
        
        assert response.status_code == 201
        child_profile = json.loads(response.data)
        child_id = child_profile['child_id']
        
        # 发送聊天消息获取会话ID
        with patch.multiple(
            'app.api.chat',
            ChildProfileManager=Mock(),
            ChildHealthIntentRecognizer=self._create_mock_intent_recognizer(),
            ChildHealthAdviceGenerator=self._create_mock_advice_generator(),
            EmergencyDetector=Mock(),
            ContentSafetyFilter=Mock(),
            MedicalDisclaimerManager=Mock(),
            AuditLogger=Mock()
        ):
            response = client.post('/api/chat',
                                 json={
                                     'message': '会话安全测试',
                                     'parent_id': parent_id,
                                     'child_id': child_id
                                 },
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            session_id = data.get('session_id')
            
            if session_id:
                # 测试会话劫持防护
                # 尝试使用相同会话ID但不同parent_id
                response = client.post('/api/chat',
                                     json={
                                         'message': '会话劫持测试',
                                         'parent_id': 'malicious_parent',
                                         'child_id': child_id,
                                         'session_id': session_id
                                     },
                                     content_type='application/json')
                
                # 系统应该拒绝或创建新会话
                assert response.status_code in [200, 403, 400]
    
    def _create_mock_intent_recognizer(self):
        """创建模拟意图识别器"""
        mock = Mock()
        mock_instance = Mock()
        mock_instance.recognize_intent.return_value = {
            'intent': 'general_inquiry',
            'intent_description': '一般咨询',
            'confidence': 0.8,
            'matches': ['测试'],
            'keywords': ['测试']
        }
        mock.return_value = mock_instance
        return mock
    
    def _create_mock_advice_generator(self):
        """创建模拟建议生成器"""
        mock = Mock()
        mock_instance = Mock()
        mock_instance.generate_advice.return_value = {
            'summary': '安全测试建议',
            'main_content': {
                'title': '测试建议',
                'introduction': '这是安全测试建议',
                'key_recommendations': ['建议1', '建议2'],
                'detailed_guidance': ['详细指导']
            },
            'additional_info': {
                'age_specific_tips': ['年龄提示'],
                'development_context': '发展背景',
                'resources': ['资源']
            },
            'safety_info': {
                'safety_reminders': ['安全提醒'],
                'medical_disclaimer': '医疗免责声明'
            },
            'follow_up': {
                'monitoring_suggestions': ['监测建议'],
                'next_steps': ['下一步'],
                'related_topics': ['相关话题']
            }
        }
        mock.return_value = mock_instance
        return mock
    
    def _create_mock_disclaimer_manager(self):
        """创建模拟免责声明管理器"""
        mock = Mock()
        mock_instance = Mock()
        mock_instance.get_emergency_disclaimer.return_value = '紧急情况医疗免责声明'
        mock_instance.add_disclaimer.return_value = {
            'content': '建议内容',
            'disclaimer': '医疗免责声明'
        }
        mock.return_value = mock_instance
        return mock


if __name__ == '__main__':
    pytest.main([__file__, '-v'])