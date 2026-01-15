"""
进度跟踪服务测试
"""
import unittest
import sqlite3
import tempfile
import os
from datetime import datetime, date, timedelta
from unittest.mock import Mock, patch, MagicMock

from app.services.progress_tracker import ProgressTracker
from app.models.progress_tracking import ProgressTracking
from app.models.child import Child

class TestProgressTracker(unittest.TestCase):
    """进度跟踪服务测试类"""
    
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
    
    def tearDown(self):
        """测试后清理"""
        pass
    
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
        # 创建并开始实施
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        self.tracker.start_implementation(tracking_id)
        
        # 再次尝试开始实施应该失败
        success = self.tracker.start_implementation(tracking_id)
        self.assertFalse(success)
    
    def test_complete_implementation_success(self):
        """测试成功完成实施"""
        # 创建并开始实施
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        self.tracker.start_implementation(tracking_id)
        
        # 完成实施
        rating = 4
        feedback = "效果很好"
        success = self.tracker.complete_implementation(tracking_id, rating, feedback)
        self.assertTrue(success)
        
        # 验证状态更新
        tracking = self.tracker.progress_repo.get_by_id(tracking_id)
        self.assertEqual(tracking.implementation_status, 'completed')
        self.assertEqual(tracking.effectiveness_rating, rating)
        self.assertEqual(tracking.parent_feedback, feedback)
        self.assertIsNotNone(tracking.completion_date)
    
    def test_complete_implementation_invalid_rating(self):
        """测试完成实施时评分无效"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        # 使用无效评分
        success = self.tracker.complete_implementation(tracking_id, 6, "测试")
        self.assertFalse(success)
        
        success = self.tracker.complete_implementation(tracking_id, 0, "测试")
        self.assertFalse(success)
    
    def test_abandon_implementation_success(self):
        """测试成功放弃实施"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        reason = "孩子不配合"
        success = self.tracker.abandon_implementation(tracking_id, reason)
        self.assertTrue(success)
        
        # 验证状态更新
        tracking = self.tracker.progress_repo.get_by_id(tracking_id)
        self.assertEqual(tracking.implementation_status, 'abandoned')
        self.assertIn(reason, tracking.parent_feedback)
    
    def test_add_milestone_success(self):
        """测试成功添加里程碑"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        milestone_desc = "孩子开始主动要求读书"
        success = self.tracker.add_milestone(tracking_id, milestone_desc)
        self.assertTrue(success)
        
        # 验证里程碑添加
        tracking = self.tracker.progress_repo.get_by_id(tracking_id)
        self.assertIsNotNone(tracking.milestones)
        
        if isinstance(tracking.milestones, str):
            milestones = tracking.deserialize_json_field(tracking.milestones)
        else:
            milestones = tracking.milestones
        
        self.assertEqual(len(milestones), 1)
        self.assertEqual(milestones[0]['description'], milestone_desc)
    
    def test_collect_feedback_success(self):
        """测试成功收集反馈"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        feedback = "孩子很喜欢这个活动"
        rating = 5
        success = self.tracker.collect_feedback(tracking_id, feedback, rating)
        self.assertTrue(success)
        
        # 验证反馈收集
        tracking = self.tracker.progress_repo.get_by_id(tracking_id)
        self.assertEqual(tracking.parent_feedback, feedback)
        self.assertEqual(tracking.effectiveness_rating, rating)
    
    def test_get_child_progress_summary(self):
        """测试获取儿童进度总结"""
        # 创建多个跟踪记录
        tracking_ids = []
        for i in range(3):
            tracking_id = self.tracker.create_tracking(
                self.test_child_id, f"测试建议{i}", 'general', 7
            )
            tracking_ids.append(tracking_id)
        
        # 开始一个实施
        self.tracker.start_implementation(tracking_ids[0])
        
        # 完成一个实施
        self.tracker.start_implementation(tracking_ids[1])
        self.tracker.complete_implementation(tracking_ids[1], 4, "不错")
        
        # 获取总结
        summary = self.tracker.get_child_progress_summary(self.test_child_id)
        
        self.assertIsNotNone(summary)
        self.assertEqual(summary['child_id'], self.test_child_id)
        self.assertIn('status_statistics', summary)
        self.assertIn('active_trackings_count', summary)
        self.assertEqual(summary['active_trackings_count'], 1)
    
    def test_get_tracking_details(self):
        """测试获取跟踪详情"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        details = self.tracker.get_tracking_details(tracking_id)
        
        self.assertIsNotNone(details)
        self.assertEqual(details['child_id'], self.test_child_id)
        self.assertIn('child_info', details)
        self.assertEqual(details['child_info']['name'], '测试儿童')
    
    def test_check_overdue_trackings(self):
        """测试检查过期跟踪"""
        # 创建过期的跟踪记录
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 1
        )
        
        # 手动设置过期日期
        past_date = (date.today() - timedelta(days=2)).isoformat()
        self.tracker.progress_repo.update(tracking_id, {'next_check_date': past_date})
        
        overdue_list = self.tracker.check_overdue_trackings()
        
        self.assertEqual(len(overdue_list), 1)
        self.assertEqual(overdue_list[0]['tracking']['id'], tracking_id)
        self.assertGreater(overdue_list[0]['overdue_days'], 0)
    
    def test_generate_progress_report(self):
        """测试生成进度报告"""
        # 创建并完成一些跟踪记录
        for i in range(3):
            tracking_id = self.tracker.create_tracking(
                self.test_child_id, f"测试建议{i}", 'general', 7
            )
            self.tracker.start_implementation(tracking_id)
            self.tracker.complete_implementation(tracking_id, 4, f"反馈{i}")
        
        report = self.tracker.generate_progress_report(self.test_child_id, 30)
        
        self.assertIsNotNone(report)
        self.assertEqual(report['child_info']['id'], self.test_child_id)
        self.assertEqual(report['total_trackings'], 3)
        self.assertEqual(report['completed_count'], 3)
        self.assertEqual(report['completion_rate'], 100.0)
        self.assertEqual(report['average_effectiveness'], 4.0)
    
    def test_update_check_schedule(self):
        """测试更新检查计划"""
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, "测试建议", 'general', 7
        )
        
        success = self.tracker.update_check_schedule(tracking_id, 14)
        self.assertTrue(success)
        
        # 验证日期更新
        tracking = self.tracker.progress_repo.get_by_id(tracking_id)
        expected_date = date.today() + timedelta(days=14)
        
        if isinstance(tracking.next_check_date, str):
            actual_date = datetime.strptime(tracking.next_check_date, '%Y-%m-%d').date()
        else:
            actual_date = tracking.next_check_date
        
        self.assertEqual(actual_date, expected_date)
    
    def test_get_effectiveness_trends(self):
        """测试获取效果趋势"""
        # 创建不同月份的完成记录
        for i in range(3):
            tracking_id = self.tracker.create_tracking(
                self.test_child_id, f"测试建议{i}", 'general', 7
            )
            self.tracker.start_implementation(tracking_id)
            self.tracker.complete_implementation(tracking_id, 3 + i, f"反馈{i}")
        
        trends = self.tracker.get_effectiveness_trends(self.test_child_id, 6)
        
        self.assertIsNotNone(trends)
        self.assertEqual(trends['child_id'], self.test_child_id)
        self.assertIn('monthly_averages', trends)
        self.assertIn('overall_trend', trends)
        self.assertEqual(trends['total_completed'], 3)
    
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