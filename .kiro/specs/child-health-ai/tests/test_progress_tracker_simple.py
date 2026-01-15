"""
进度跟踪服务简化测试
"""
import unittest
from unittest.mock import Mock, MagicMock
from datetime import datetime, date, timedelta

from app.services.progress_tracker import ProgressTracker
from app.models.progress_tracking import ProgressTracking
from app.models.child import Child

class TestProgressTrackerSimple(unittest.TestCase):
    """进度跟踪服务简化测试类"""
    
    def setUp(self):
        """测试前准备"""
        # 创建模拟的repositories
        self.mock_progress_repo = Mock()
        self.mock_child_repo = Mock()
        self.mock_child_manager = Mock()
        
        # 创建测试实例
        self.tracker = ProgressTracker()
        self.tracker.progress_repo = self.mock_progress_repo
        self.tracker.child_repo = self.mock_child_repo
        self.tracker.child_manager = self.mock_child_manager
        
        # 创建测试数据
        self.test_child_id = 'test_child_001'
        self.test_child = Child.from_dict({
            'id': self.test_child_id,
            'parent_id': 'test_parent_001',
            'name': '测试儿童',
            'birth_date': '2020-01-01',
            'gender': 'male',
            'current_age_months': 48,
            'age_group': '0-6'
        })
    
    def test_create_tracking_success(self):
        """测试成功创建跟踪记录"""
        advice_content = "每天给孩子读书30分钟"
        advice_type = "learning"
        
        # 模拟儿童存在
        self.mock_child_repo.get_by_id.return_value = self.test_child
        
        # 模拟创建成功
        self.mock_progress_repo.create.return_value = True
        
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, advice_content, advice_type, 7
        )
        
        self.assertIsNotNone(tracking_id)
        
        # 验证调用了正确的方法
        self.mock_child_repo.get_by_id.assert_called_once_with(self.test_child_id)
        self.mock_progress_repo.create.assert_called_once()
    
    def test_create_tracking_invalid_child(self):
        """测试创建跟踪记录时儿童不存在"""
        # 模拟儿童不存在
        self.mock_child_repo.get_by_id.return_value = None
        
        tracking_id = self.tracker.create_tracking(
            'invalid_child_id', "测试建议", 'general', 7
        )
        
        self.assertIsNone(tracking_id)
        self.mock_child_repo.get_by_id.assert_called_once_with('invalid_child_id')
    
    def test_start_implementation_success(self):
        """测试成功开始实施"""
        tracking_id = 'test_tracking_001'
        
        # 模拟跟踪记录存在且状态为未开始
        mock_tracking = Mock()
        mock_tracking.implementation_status = 'not_started'
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update_status.return_value = True
        self.mock_progress_repo.set_next_check_date.return_value = True
        
        # 开始实施
        success = self.tracker.start_implementation(tracking_id)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.get_by_id.assert_called_once_with(tracking_id)
        self.mock_progress_repo.update_status.assert_called_once_with(tracking_id, 'in_progress')
        self.mock_progress_repo.set_next_check_date.assert_called_once_with(tracking_id, 7)
    
    def test_start_implementation_invalid_status(self):
        """测试开始实施时状态不正确"""
        tracking_id = 'test_tracking_001'
        
        # 模拟跟踪记录存在但状态不是未开始
        mock_tracking = Mock()
        mock_tracking.implementation_status = 'in_progress'
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        
        # 尝试开始实施应该失败
        success = self.tracker.start_implementation(tracking_id)
        self.assertFalse(success)
        
        # 验证没有调用更新方法
        self.mock_progress_repo.update_status.assert_not_called()
    
    def test_complete_implementation_success(self):
        """测试成功完成实施"""
        tracking_id = 'test_tracking_001'
        rating = 4
        feedback = "效果很好"
        
        # 模拟跟踪记录存在
        mock_tracking = Mock()
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update_status.return_value = True
        
        # 完成实施
        success = self.tracker.complete_implementation(tracking_id, rating, feedback)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.get_by_id.assert_called_once_with(tracking_id)
        self.mock_progress_repo.update_status.assert_called_once_with(
            tracking_id, 'completed', rating, feedback
        )
    
    def test_complete_implementation_invalid_rating(self):
        """测试完成实施时评分无效"""
        tracking_id = 'test_tracking_001'
        
        # 使用无效评分
        success = self.tracker.complete_implementation(tracking_id, 6, "测试")
        self.assertFalse(success)
        
        success = self.tracker.complete_implementation(tracking_id, 0, "测试")
        self.assertFalse(success)
        
        # 验证没有调用任何repository方法
        self.mock_progress_repo.get_by_id.assert_not_called()
    
    def test_abandon_implementation_success(self):
        """测试成功放弃实施"""
        tracking_id = 'test_tracking_001'
        reason = "孩子不配合"
        
        # 模拟跟踪记录存在
        mock_tracking = Mock()
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update_status.return_value = True
        
        success = self.tracker.abandon_implementation(tracking_id, reason)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.get_by_id.assert_called_once_with(tracking_id)
        self.mock_progress_repo.update_status.assert_called_once_with(
            tracking_id, 'abandoned', feedback=reason
        )
    
    def test_add_milestone_success(self):
        """测试成功添加里程碑"""
        tracking_id = 'test_tracking_001'
        milestone_desc = "孩子开始主动要求读书"
        
        self.mock_progress_repo.add_milestone.return_value = True
        
        success = self.tracker.add_milestone(tracking_id, milestone_desc)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.add_milestone.assert_called_once_with(tracking_id, milestone_desc)
    
    def test_collect_feedback_success(self):
        """测试成功收集反馈"""
        tracking_id = 'test_tracking_001'
        feedback = "孩子很喜欢这个活动"
        rating = 5
        
        # 模拟跟踪记录存在
        mock_tracking = Mock()
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update.return_value = True
        
        success = self.tracker.collect_feedback(tracking_id, feedback, rating)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.get_by_id.assert_called_once_with(tracking_id)
        self.mock_progress_repo.update.assert_called_once_with(
            tracking_id, {'parent_feedback': feedback, 'effectiveness_rating': rating}
        )
    
    def test_get_child_progress_summary(self):
        """测试获取儿童进度总结"""
        # 模拟返回数据
        self.mock_progress_repo.get_status_statistics.return_value = {'completed': 2, 'in_progress': 1}
        self.mock_progress_repo.get_effectiveness_statistics.return_value = {'average_rating': 4.0}
        self.mock_progress_repo.get_active_trackings.return_value = [Mock()]
        self.mock_progress_repo.get_overdue_trackings.return_value = []
        self.mock_progress_repo.get_completed_trackings.return_value = [Mock(), Mock()]
        
        summary = self.tracker.get_child_progress_summary(self.test_child_id)
        
        self.assertIsNotNone(summary)
        self.assertEqual(summary['child_id'], self.test_child_id)
        self.assertIn('status_statistics', summary)
        self.assertIn('active_trackings_count', summary)
        self.assertEqual(summary['active_trackings_count'], 1)
    
    def test_get_tracking_details(self):
        """测试获取跟踪详情"""
        tracking_id = 'test_tracking_001'
        
        # 模拟跟踪记录
        mock_tracking = Mock()
        mock_tracking.child_id = self.test_child_id
        mock_tracking.to_dict.return_value = {'id': tracking_id, 'child_id': self.test_child_id}
        
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_child_repo.get_by_id.return_value = self.test_child
        
        details = self.tracker.get_tracking_details(tracking_id)
        
        self.assertIsNotNone(details)
        self.assertEqual(details['child_id'], self.test_child_id)
        self.assertIn('child_info', details)
    
    def test_update_check_schedule(self):
        """测试更新检查计划"""
        tracking_id = 'test_tracking_001'
        days = 14
        
        self.mock_progress_repo.set_next_check_date.return_value = True
        
        success = self.tracker.update_check_schedule(tracking_id, days)
        self.assertTrue(success)
        
        # 验证调用了正确的方法
        self.mock_progress_repo.set_next_check_date.assert_called_once_with(tracking_id, days)
    
    def test_calculate_trend_improving(self):
        """测试趋势计算 - 改善"""
        values = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5]
        trend = self.tracker._calculate_trend(values)
        self.assertEqual(trend, 'improving')
    
    def test_calculate_trend_declining(self):
        """测试趋势计算 - 下降"""
        values = [4.5, 4.0, 3.5, 3.0, 2.5, 2.0]
        trend = self.tracker._calculate_trend(values)
        self.assertEqual(trend, 'declining')
    
    def test_calculate_trend_stable(self):
        """测试趋势计算 - 稳定"""
        values = [3.0, 3.1, 2.9, 3.2, 2.8, 3.0]
        trend = self.tracker._calculate_trend(values)
        self.assertEqual(trend, 'stable')
    
    def test_calculate_trend_insufficient_data(self):
        """测试趋势计算 - 数据不足"""
        values = [3.0]
        trend = self.tracker._calculate_trend(values)
        self.assertEqual(trend, 'insufficient_data')

if __name__ == '__main__':
    unittest.main()