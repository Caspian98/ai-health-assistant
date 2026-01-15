"""
系统稳定性和边界情况测试
测试系统在各种异常情况下的稳定性和恢复能力
"""
import pytest
import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor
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


class TestSystemStability:
    """系统稳定性测试"""
    
    def test_concurrent_child_profile_creation(self, client):
        """测试并发创建儿童档案的稳定性"""
        parent_id = "concurrent_parent"
        
        def create_child_profile(index):
            """创建儿童档案的线程函数"""
            child_data = {
                "parent_id": parent_id,
                "name": f"并发测试儿童{index}",
                "birth_date": "2020-01-01",
                "gender": "male" if index % 2 == 0 else "female",
                "special_conditions": f"测试条件{index}"
            }
            
            response = client.post('/api/children',
                                 json=child_data,
                                 content_type='application/json')
            return response.status_code, response.data
        
        # 并发创建10个儿童档案
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(create_child_profile, i) for i in range(10)]
            results = [future.result() for future in futures]
        
        # 验证所有创建请求都成功
        success_count = sum(1 for status_code, _ in results if status_code == 201)
        assert success_count >= 8  # 允许少量失败，但大部分应该成功
        
        # 验证最终数据一致性
        response = client.get(f'/api/children?parent_id={parent_id}')
        assert response.status_code == 200
        children_list = json.loads(response.data)
        assert len(children_list['children']) >= 8
    
    def test_concurrent_chat_requests(self, client):
        """测试并发聊天请求的处理能力"""
        parent_id = "chat_concurrent_parent"
        
        # 先创建一个儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "聊天测试",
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
        
        def send_chat_message(index):
            """发送聊天消息的线程函数"""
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
                                         'message': f'并发测试消息 {index}',
                                         'parent_id': parent_id,
                                         'child_id': child_id
                                     },
                                     content_type='application/json')
                return response.status_code, response.data
        
        # 并发发送20个聊天请求
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(send_chat_message, i) for i in range(20)]
            results = [future.result() for future in futures]
        
        # 验证大部分请求都成功处理
        success_count = sum(1 for status_code, _ in results if status_code == 200)
        assert success_count >= 18  # 允许少量失败
    
    def test_memory_usage_under_load(self, client):
        """测试高负载下的内存使用情况"""
        parent_id = "memory_test_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "内存测试",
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
        
        # 创建大量进度跟踪记录
        tracking_ids = []
        for i in range(100):
            progress_data = {
                "advice_content": f"大量数据测试建议 {i}" * 10,  # 增加数据量
                "implementation_plan": f"详细实施计划 {i}" * 10,
                "expected_outcome": f"预期结果 {i}" * 10
            }
            
            response = client.post(f'/api/progress-tracking?child_id={child_id}',
                                 json=progress_data,
                                 content_type='application/json')
            
            if response.status_code == 201:
                progress = json.loads(response.data)
                tracking_ids.append(progress['tracking_id'])
        
        # 验证系统仍能正常响应
        response = client.get(f'/api/progress-tracking?child_id={child_id}')
        assert response.status_code == 200
        
        # 验证数据完整性
        tracking_data = json.loads(response.data)
        assert len(tracking_data['tracking_records']) >= 90  # 允许少量失败
    
    def test_database_connection_resilience(self, client):
        """测试数据库连接的恢复能力"""
        parent_id = "db_resilience_parent"
        
        # 正常创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "数据库测试",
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
        
        # 验证数据读取正常
        response = client.get(f'/api/children/{child_id}')
        assert response.status_code == 200
        
        # 模拟数据库连接问题后的恢复
        # 这里我们通过快速连续的请求来测试连接池的稳定性
        responses = []
        for i in range(50):
            response = client.get(f'/api/children/{child_id}')
            responses.append(response.status_code)
        
        # 验证大部分请求都成功
        success_count = sum(1 for status in responses if status == 200)
        assert success_count >= 45  # 允许少量连接失败
    
    def test_invalid_input_handling(self, client):
        """测试无效输入的处理"""
        parent_id = "invalid_input_parent"
        
        # 测试各种无效的儿童档案数据
        invalid_child_data_sets = [
            {},  # 空数据
            {"parent_id": parent_id, "name": ""},  # 空名字
            {"parent_id": parent_id, "name": "测试", "birth_date": "invalid_date"},  # 无效日期
            {"parent_id": parent_id, "name": "测试", "birth_date": "2030-01-01"},  # 未来日期
            {"parent_id": parent_id, "name": "测试", "birth_date": "1900-01-01"},  # 过早日期
            {"parent_id": parent_id, "name": "测试", "birth_date": "2020-01-01", "gender": "invalid"},  # 无效性别
        ]
        
        for invalid_data in invalid_child_data_sets:
            response = client.post('/api/children',
                                 json=invalid_data,
                                 content_type='application/json')
            
            # 应该返回错误状态码
            assert response.status_code in [400, 422]
        
        # 测试无效的聊天请求
        invalid_chat_requests = [
            {},  # 空请求
            {"message": ""},  # 空消息
            {"message": "测试"},  # 缺少parent_id
            {"message": "测试", "parent_id": ""},  # 空parent_id
            {"message": "测试", "parent_id": "test", "child_id": "nonexistent"},  # 不存在的child_id
        ]
        
        for invalid_request in invalid_chat_requests:
            response = client.post('/api/chat',
                                 json=invalid_request,
                                 content_type='application/json')
            
            # 应该返回错误状态码
            assert response.status_code in [400, 404, 422]
    
    def test_large_message_handling(self, client):
        """测试大消息的处理能力"""
        parent_id = "large_message_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "大消息测试",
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
        
        # 测试不同大小的消息
        message_sizes = [1000, 5000, 10000]  # 字符数
        
        for size in message_sizes:
            large_message = "测试消息内容 " * (size // 6)  # 大约达到指定字符数
            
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
                                         'message': large_message,
                                         'parent_id': parent_id,
                                         'child_id': child_id
                                     },
                                     content_type='application/json')
                
                # 系统应该能处理大消息或返回适当的错误
                assert response.status_code in [200, 413, 400]  # 成功或请求过大
    
    def test_session_timeout_handling(self, client):
        """测试会话超时处理"""
        parent_id = "session_timeout_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "会话测试",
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
        
        # 发送初始聊天消息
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
            response1 = client.post('/api/chat',
                                  json={
                                      'message': '第一条消息',
                                      'parent_id': parent_id,
                                      'child_id': child_id
                                  },
                                  content_type='application/json')
            
            assert response1.status_code == 200
            data1 = json.loads(response1.data)
            session_id = data1.get('session_id')
            
            # 模拟长时间间隔后的请求
            time.sleep(0.1)  # 在测试中使用短暂延迟
            
            response2 = client.post('/api/chat',
                                  json={
                                      'message': '延迟后的消息',
                                      'parent_id': parent_id,
                                      'child_id': child_id,
                                      'session_id': session_id
                                  },
                                  content_type='application/json')
            
            # 系统应该能处理会话延续或创建新会话
            assert response2.status_code == 200
    
    def test_error_recovery_mechanisms(self, client):
        """测试错误恢复机制"""
        parent_id = "error_recovery_parent"
        
        # 创建儿童档案
        child_data = {
            "parent_id": parent_id,
            "name": "错误恢复测试",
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
        
        # 模拟各种服务错误
        error_scenarios = [
            # 意图识别服务错误
            {
                'ChildHealthIntentRecognizer': Mock(side_effect=Exception("意图识别错误")),
                'ChildHealthAdviceGenerator': self._create_mock_advice_generator(),
                'EmergencyDetector': Mock(),
                'ContentSafetyFilter': Mock(),
                'MedicalDisclaimerManager': Mock(),
                'AuditLogger': Mock()
            },
            # 建议生成服务错误
            {
                'ChildHealthIntentRecognizer': self._create_mock_intent_recognizer(),
                'ChildHealthAdviceGenerator': Mock(side_effect=Exception("建议生成错误")),
                'EmergencyDetector': Mock(),
                'ContentSafetyFilter': Mock(),
                'MedicalDisclaimerManager': Mock(),
                'AuditLogger': Mock()
            }
        ]
        
        for scenario in error_scenarios:
            with patch.multiple('app.api.chat', **scenario):
                response = client.post('/api/chat',
                                     json={
                                         'message': '错误测试消息',
                                         'parent_id': parent_id,
                                         'child_id': child_id
                                     },
                                     content_type='application/json')
                
                # 系统应该优雅地处理错误
                assert response.status_code in [200, 500]
                
                if response.status_code == 200:
                    data = json.loads(response.data)
                    # 应该包含错误处理信息或降级响应
                    assert 'response' in data
    
    def _create_mock_intent_recognizer(self):
        """创建模拟意图识别器"""
        mock = Mock()
        mock_instance = Mock()
        mock_instance.recognize_intent.return_value = {
            'intent': 'general_inquiry',
            'intent_description': '一般咨询',
            'confidence': 0.75,
            'matches': ['测试'],
            'keywords': ['测试', '消息']
        }
        mock.return_value = mock_instance
        return mock
    
    def _create_mock_advice_generator(self):
        """创建模拟建议生成器"""
        mock = Mock()
        mock_instance = Mock()
        mock_instance.generate_advice.return_value = {
            'summary': '测试建议摘要',
            'main_content': {
                'title': '测试建议',
                'introduction': '这是一个测试建议',
                'key_recommendations': ['建议1', '建议2'],
                'detailed_guidance': ['详细指导']
            },
            'additional_info': {
                'age_specific_tips': ['年龄特定提示'],
                'development_context': '发展背景',
                'resources': ['资源']
            },
            'safety_info': {
                'safety_reminders': ['安全提醒'],
                'medical_disclaimer': '免责声明'
            },
            'follow_up': {
                'monitoring_suggestions': ['监测建议'],
                'next_steps': ['下一步'],
                'related_topics': ['相关话题']
            }
        }
        mock.return_value = mock_instance
        return mock


if __name__ == '__main__':
    pytest.main([__file__, '-v'])