"""
进度跟踪API测试
"""
import unittest
import json
from unittest.mock import Mock, patch, MagicMock
from flask import Flask

from app.api.progress_tracking import progress_tracking_bp

class TestProgressTrackingAPI(unittest.TestCase):
    """进度跟踪API测试类"""
    
    def setUp(self):
        """测试前准备"""
        # 创建Flask测试应用
        self.app = Flask(__name__)
        self.app.register_blueprint(progress_tracking_bp)
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # 测试数据
        self.test_child_id = 'test_child_001'
        self.test_tracking_id = 'test_tracking_001'
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_create_tracking_success(self, mock_get_tracker):
        """测试成功创建跟踪记录"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_tracker.create_tracking.return_value = self.test_tracking_id
        mock_get_tracker.return_value = mock_tracker
        
        # 请求数据
        data = {
            'child_id': self.test_child_id,
            'advice_content': '每天给孩子读书30分钟',
            'advice_type': 'learning',
            'check_interval_days': 7
        }
        
        # 发送请求
        response = self.client.post('/api/progress-tracking',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        # 验证响应
        self.assertEqual(response.status_code, 201)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['tracking_id'], self.test_tracking_id)
        
        # 验证服务调用
        mock_tracker.create_tracking.assert_called_once_with(
            self.test_child_id, '每天给孩子读书30分钟', 'learning', 7
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_create_tracking_missing_field(self, mock_get_tracker):
        """测试创建跟踪记录时缺少必需字段"""
        # 缺少child_id字段
        data = {
            'advice_content': '每天给孩子读书30分钟'
        }
        
        response = self.client.post('/api/progress-tracking',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertFalse(response_data['success'])
        self.assertIn('缺少必需字段', response_data['error'])
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_create_tracking_failure(self, mock_get_tracker):
        """测试创建跟踪记录失败"""
        # 模拟服务返回失败
        mock_tracker = Mock()
        mock_tracker.create_tracking.return_value = None
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'child_id': self.test_child_id,
            'advice_content': '测试建议'
        }
        
        response = self.client.post('/api/progress-tracking',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 500)
        response_data = json.loads(response.data)
        self.assertFalse(response_data['success'])
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_get_tracking_details_success(self, mock_get_tracker):
        """测试成功获取跟踪详情"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_details = {
            'id': self.test_tracking_id,
            'child_id': self.test_child_id,
            'advice_content': '测试建议'
        }
        mock_tracker.get_tracking_details.return_value = mock_details
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get(f'/api/progress-tracking/{self.test_tracking_id}')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['id'], self.test_tracking_id)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_get_tracking_details_not_found(self, mock_get_tracker):
        """测试获取不存在的跟踪详情"""
        # 模拟服务返回None
        mock_tracker = Mock()
        mock_tracker.get_tracking_details.return_value = None
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get('/api/progress-tracking/invalid_id')
        
        self.assertEqual(response.status_code, 404)
        response_data = json.loads(response.data)
        self.assertFalse(response_data['success'])
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_start_implementation_success(self, mock_get_tracker):
        """测试成功开始实施"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.start_implementation.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/start')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.start_implementation.assert_called_once_with(self.test_tracking_id)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_complete_implementation_success(self, mock_get_tracker):
        """测试成功完成实施"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.complete_implementation.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'effectiveness_rating': 4,
            'feedback': '效果很好'
        }
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/complete',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.complete_implementation.assert_called_once_with(
            self.test_tracking_id, 4, '效果很好'
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_complete_implementation_invalid_rating(self, mock_get_tracker):
        """测试完成实施时评分无效"""
        data = {
            'effectiveness_rating': 6,  # 无效评分
            'feedback': '测试'
        }
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/complete',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertFalse(response_data['success'])
        self.assertIn('效果评分必须是1-5之间的整数', response_data['error'])
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_abandon_implementation_success(self, mock_get_tracker):
        """测试成功放弃实施"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.abandon_implementation.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'reason': '孩子不配合'
        }
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/abandon',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.abandon_implementation.assert_called_once_with(
            self.test_tracking_id, '孩子不配合'
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_add_milestone_success(self, mock_get_tracker):
        """测试成功添加里程碑"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.add_milestone.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'description': '孩子开始主动要求读书'
        }
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/milestone',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.add_milestone.assert_called_once_with(
            self.test_tracking_id, '孩子开始主动要求读书'
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_collect_feedback_success(self, mock_get_tracker):
        """测试成功收集反馈"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.collect_feedback.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'feedback': '孩子很喜欢这个活动',
            'rating': 5
        }
        
        response = self.client.post(f'/api/progress-tracking/{self.test_tracking_id}/feedback',
                                  data=json.dumps(data),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.collect_feedback.assert_called_once_with(
            self.test_tracking_id, '孩子很喜欢这个活动', 5
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_update_check_schedule_success(self, mock_get_tracker):
        """测试成功更新检查计划"""
        # 模拟服务返回成功
        mock_tracker = Mock()
        mock_tracker.update_check_schedule.return_value = True
        mock_get_tracker.return_value = mock_tracker
        
        data = {
            'days_from_now': 14
        }
        
        response = self.client.put(f'/api/progress-tracking/{self.test_tracking_id}/schedule',
                                 data=json.dumps(data),
                                 content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        
        # 验证服务调用
        mock_tracker.update_check_schedule.assert_called_once_with(
            self.test_tracking_id, 14
        )
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_get_child_progress_summary_success(self, mock_get_tracker):
        """测试成功获取儿童进度总结"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_summary = {
            'child_id': self.test_child_id,
            'active_trackings_count': 2,
            'completed_count': 5
        }
        mock_tracker.get_child_progress_summary.return_value = mock_summary
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get(f'/api/children/{self.test_child_id}/progress-summary')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['child_id'], self.test_child_id)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_generate_progress_report_success(self, mock_get_tracker):
        """测试成功生成进度报告"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_report = {
            'child_id': self.test_child_id,
            'total_trackings': 10,
            'completion_rate': 80.0
        }
        mock_tracker.generate_progress_report.return_value = mock_report
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get(f'/api/children/{self.test_child_id}/progress-report?days=30')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['child_id'], self.test_child_id)
        
        # 验证服务调用
        mock_tracker.generate_progress_report.assert_called_once_with(self.test_child_id, 30)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_get_effectiveness_trends_success(self, mock_get_tracker):
        """测试成功获取效果趋势"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_trends = {
            'child_id': self.test_child_id,
            'overall_trend': 'improving',
            'monthly_averages': {'2024-01': 3.5, '2024-02': 4.0}
        }
        mock_tracker.get_effectiveness_trends.return_value = mock_trends
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get(f'/api/children/{self.test_child_id}/effectiveness-trends?months=6')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['child_id'], self.test_child_id)
        
        # 验证服务调用
        mock_tracker.get_effectiveness_trends.assert_called_once_with(self.test_child_id, 6)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_check_overdue_trackings_success(self, mock_get_tracker):
        """测试成功检查过期跟踪"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_overdue_list = [
            {'tracking': {'id': 'track1'}, 'overdue_days': 3},
            {'tracking': {'id': 'track2'}, 'overdue_days': 5}
        ]
        mock_tracker.check_overdue_trackings.return_value = mock_overdue_list
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get('/api/progress-tracking/overdue')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['overdue_count'], 2)
        self.assertEqual(len(response_data['data']['overdue_trackings']), 2)
    
    @patch('app.api.progress_tracking.get_progress_tracker')
    def test_get_system_statistics_success(self, mock_get_tracker):
        """测试成功获取系统统计"""
        # 模拟服务返回
        mock_tracker = Mock()
        mock_tracker.check_overdue_trackings.return_value = [{'id': 'track1'}]
        mock_get_tracker.return_value = mock_tracker
        
        response = self.client.get('/api/progress-tracking/statistics')
        
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['total_overdue'], 1)
        self.assertIn('timestamp', response_data['data'])
    
    def test_invalid_json_request(self):
        """测试无效JSON请求"""
        response = self.client.post('/api/progress-tracking',
                                  data='invalid json',
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 500)
        response_data = json.loads(response.data)
        self.assertFalse(response_data['success'])
    
    def test_method_not_allowed(self):
        """测试不允许的HTTP方法"""
        response = self.client.delete('/api/progress-tracking/test_id')
        
        self.assertEqual(response.status_code, 405)
        # Flask默认的405响应可能不是JSON格式，所以我们只检查状态码

if __name__ == '__main__':
    unittest.main()