"""
进度跟踪系统集成测试
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, date, timedelta

from app.services.progress_tracker import ProgressTracker
from app.models.progress_tracking import ProgressTracking
from app.models.child import Child

class TestProgressTrackingIntegration(unittest.TestCase):
    """进度跟踪系统集成测试类"""
    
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
    
    def test_complete_progress_tracking_workflow(self):
        """测试完整的进度跟踪工作流程"""
        # 1. 创建跟踪记录
        self.mock_child_repo.get_by_id.return_value = self.test_child
        self.mock_progress_repo.create.return_value = True
        
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, 
            "每天给孩子读书30分钟，培养阅读习惯", 
            'learning', 
            7
        )
        
        self.assertIsNotNone(tracking_id)
        
        # 2. 开始实施
        mock_tracking = Mock()
        mock_tracking.implementation_status = 'not_started'
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update_status.return_value = True
        self.mock_progress_repo.set_next_check_date.return_value = True
        
        success = self.tracker.start_implementation(tracking_id)
        self.assertTrue(success)
        
        # 3. 添加里程碑
        self.mock_progress_repo.add_milestone.return_value = True
        
        success = self.tracker.add_milestone(tracking_id, "孩子开始主动要求读书")
        self.assertTrue(success)
        
        # 4. 收集中期反馈
        self.mock_progress_repo.update.return_value = True
        
        success = self.tracker.collect_feedback(tracking_id, "孩子很喜欢这个活动", 4)
        self.assertTrue(success)
        
        # 5. 完成实施
        success = self.tracker.complete_implementation(tracking_id, 5, "效果非常好，孩子养成了阅读习惯")
        self.assertTrue(success)
        
        # 验证所有步骤都被正确调用
        self.mock_child_repo.get_by_id.assert_called()
        self.mock_progress_repo.create.assert_called()
        self.mock_progress_repo.update_status.assert_called()
        self.mock_progress_repo.add_milestone.assert_called()
        self.mock_progress_repo.update.assert_called()
    
    def test_progress_tracking_with_abandonment(self):
        """测试包含放弃的进度跟踪流程"""
        # 1. 创建跟踪记录
        self.mock_child_repo.get_by_id.return_value = self.test_child
        self.mock_progress_repo.create.return_value = True
        
        tracking_id = self.tracker.create_tracking(
            self.test_child_id, 
            "每天晚上9点准时睡觉", 
            'sleep_habits', 
            7
        )
        
        self.assertIsNotNone(tracking_id)
        
        # 2. 开始实施
        mock_tracking = Mock()
        mock_tracking.implementation_status = 'not_started'
        self.mock_progress_repo.get_by_id.return_value = mock_tracking
        self.mock_progress_repo.update_status.return_value = True
        self.mock_progress_repo.set_next_check_date.return_value = True
        
        success = self.tracker.start_implementation(tracking_id)
        self.assertTrue(success)
        
        # 3. 收集负面反馈
        self.mock_progress_repo.update.return_value = True
        
        success = self.tracker.collect_feedback(tracking_id, "孩子强烈抗拒，每天都哭闹", 1)
        self.assertTrue(success)
        
        # 4. 放弃实施
        success = self.tracker.abandon_implementation(tracking_id, "孩子抗拒太强烈，需要调整策略")
        self.assertTrue(success)
        
        # 验证放弃操作被正确调用
        self.mock_progress_repo.update_status.assert_called_with(
            tracking_id, 'abandoned', feedback="孩子抗拒太强烈，需要调整策略"
        )
    
    def test_progress_summary_and_reporting(self):
        """测试进度总结和报告功能"""
        # 模拟多个跟踪记录的统计数据
        self.mock_progress_repo.get_status_statistics.return_value = {
            'completed': 5,
            'in_progress': 2,
            'abandoned': 1,
            'not_started': 1
        }
        
        self.mock_progress_repo.get_effectiveness_statistics.return_value = {
            'average_rating': 4.2,
            'success_rate': 83.3,
            'total_rated': 6
        }
        
        # 模拟活跃跟踪
        mock_active_tracking = Mock()
        mock_active_tracking.to_dict.return_value = {
            'id': 'active_001',
            'advice_content': '正在进行的建议',
            'implementation_status': 'in_progress'
        }
        self.mock_progress_repo.get_active_trackings.return_value = [mock_active_tracking]
        
        # 模拟过期跟踪
        self.mock_progress_repo.get_overdue_trackings.return_value = []
        
        # 模拟最近完成的跟踪
        mock_completed_tracking = Mock()
        mock_completed_tracking.to_dict.return_value = {
            'id': 'completed_001',
            'advice_content': '已完成的建议',
            'implementation_status': 'completed',
            'effectiveness_rating': 5
        }
        self.mock_progress_repo.get_completed_trackings.return_value = [mock_completed_tracking]
        
        # 获取进度总结
        summary = self.tracker.get_child_progress_summary(self.test_child_id)
        
        # 验证总结内容
        self.assertIsNotNone(summary)
        self.assertEqual(summary['child_id'], self.test_child_id)
        self.assertEqual(summary['active_trackings_count'], 1)
        self.assertEqual(summary['overdue_trackings_count'], 0)
        self.assertEqual(summary['recent_completed_count'], 1)
        
        # 验证统计数据
        self.assertIn('status_statistics', summary)
        self.assertIn('effectiveness_statistics', summary)
        self.assertEqual(summary['status_statistics']['completed'], 5)
        self.assertEqual(summary['effectiveness_statistics']['average_rating'], 4.2)
    
    def test_effectiveness_trends_analysis(self):
        """测试效果趋势分析"""
        # 模拟已完成的跟踪记录
        mock_trackings = []
        
        # 创建不同月份的跟踪记录，显示改善趋势
        ratings_by_month = [
            (datetime(2024, 1, 15), 3),
            (datetime(2024, 1, 25), 3),
            (datetime(2024, 2, 10), 4),
            (datetime(2024, 2, 20), 4),
            (datetime(2024, 3, 5), 5),
            (datetime(2024, 3, 15), 5)
        ]
        
        for created_date, rating in ratings_by_month:
            mock_tracking = Mock()
            mock_tracking.effectiveness_rating = rating
            mock_tracking.created_at = created_date.isoformat()
            mock_trackings.append(mock_tracking)
        
        self.mock_progress_repo.get_by_child_id.return_value = mock_trackings
        
        # 获取趋势分析
        trends = self.tracker.get_effectiveness_trends(self.test_child_id, 6)
        
        # 验证趋势分析结果
        self.assertIsNotNone(trends)
        self.assertEqual(trends['child_id'], self.test_child_id)
        self.assertIn('monthly_averages', trends)
        self.assertIn('overall_trend', trends)
        self.assertEqual(trends['total_completed'], 6)
        
        # 验证月度平均值
        monthly_averages = trends['monthly_averages']
        self.assertEqual(monthly_averages.get('2024-01'), 3.0)
        self.assertEqual(monthly_averages.get('2024-02'), 4.0)
        self.assertEqual(monthly_averages.get('2024-03'), 5.0)
        
        # 验证趋势方向
        self.assertEqual(trends['overall_trend'], 'improving')
    
    def test_overdue_tracking_detection(self):
        """测试过期跟踪检测"""
        # 模拟过期的跟踪记录
        mock_overdue_tracking = Mock()
        mock_overdue_tracking.to_dict.return_value = {
            'id': 'overdue_001',
            'child_id': self.test_child_id,
            'advice_content': '过期的建议',
            'next_check_date': (date.today() - timedelta(days=3)).isoformat()
        }
        mock_overdue_tracking.next_check_date = date.today() - timedelta(days=3)
        
        self.mock_progress_repo.get_overdue_trackings.return_value = [mock_overdue_tracking]
        self.mock_child_repo.get_by_id.return_value = self.test_child
        
        # 检查过期跟踪
        overdue_list = self.tracker.check_overdue_trackings()
        
        # 验证过期检测结果
        self.assertEqual(len(overdue_list), 1)
        self.assertEqual(overdue_list[0]['overdue_days'], 3)
        self.assertEqual(overdue_list[0]['tracking']['id'], 'overdue_001')
        self.assertEqual(overdue_list[0]['child']['id'], self.test_child_id)
    
    def test_progress_report_generation(self):
        """测试进度报告生成"""
        # 模拟不同状态的跟踪记录
        mock_trackings = []
        
        # 创建不同状态的跟踪记录
        statuses_and_ratings = [
            ('completed', 5),
            ('completed', 4),
            ('completed', 3),
            ('in_progress', None),
            ('abandoned', None)
        ]
        
        for i, (status, rating) in enumerate(statuses_and_ratings):
            mock_tracking = Mock()
            mock_tracking.implementation_status = status
            mock_tracking.effectiveness_rating = rating
            mock_tracking.created_at = (datetime.now() - timedelta(days=i*5)).isoformat()
            mock_tracking.to_dict.return_value = {
                'id': f'tracking_{i}',
                'implementation_status': status,
                'effectiveness_rating': rating
            }
            mock_trackings.append(mock_tracking)
        
        self.mock_progress_repo.get_by_child_id.return_value = mock_trackings
        self.mock_child_repo.get_by_id.return_value = self.test_child
        
        # 生成进度报告
        report = self.tracker.generate_progress_report(self.test_child_id, 30)
        
        # 验证报告内容
        self.assertIsNotNone(report)
        self.assertEqual(report['child_info']['id'], self.test_child_id)
        self.assertEqual(report['total_trackings'], 5)
        self.assertEqual(report['completed_count'], 3)
        self.assertEqual(report['in_progress_count'], 1)
        self.assertEqual(report['abandoned_count'], 1)
        self.assertEqual(report['completion_rate'], 60.0)  # 3/5 * 100
        self.assertEqual(report['average_effectiveness'], 4.0)  # (5+4+3)/3
        
        # 验证报告包含所有跟踪记录
        self.assertEqual(len(report['recent_trackings']), 5)

if __name__ == '__main__':
    unittest.main()