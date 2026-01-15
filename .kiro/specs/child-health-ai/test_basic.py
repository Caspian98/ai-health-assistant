"""
基础功能测试
"""
import unittest
import tempfile
import os
from datetime import date, datetime
from app import create_app
from app.config import TestingConfig
from app.models.child import Child
from app.models.growth_record import GrowthRecord
from app.models.progress_tracking import ProgressTracking

class BasicTestCase(unittest.TestCase):
    """基础测试用例"""
    
    def setUp(self):
        """测试前设置"""
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        
        # 创建测试数据库表
        from app.database import create_tables
        create_tables()
    
    def tearDown(self):
        """测试后清理"""
        self.app_context.pop()
    
    def test_child_model(self):
        """测试儿童模型"""
        # 创建儿童实例
        child_data = {
            'parent_id': 'parent_123',
            'name': '小明',
            'birth_date': '2020-01-15',
            'gender': 'male'
        }
        
        child = Child.from_dict(child_data)
        
        # 验证基本属性
        self.assertEqual(child.name, '小明')
        self.assertEqual(child.gender, 'male')
        self.assertTrue(child.validate())
        
        # 验证年龄计算
        self.assertGreater(child.current_age_months, 0)
        self.assertEqual(child.age_group, '0-6')
        self.assertEqual(child.get_development_stage(), 'preschool')
    
    def test_growth_record_model(self):
        """测试成长记录模型"""
        record_data = {
            'child_id': 'child_123',
            'record_type': 'consultation',
            'content': '孩子最近食欲不振',
            'advice_given': '建议增加户外活动',
            'follow_up_needed': True
        }
        
        record = GrowthRecord.from_dict(record_data)
        
        # 验证基本属性
        self.assertEqual(record.content, '孩子最近食欲不振')
        self.assertTrue(record.follow_up_needed)
        self.assertTrue(record.validate())
        
        # 测试标签功能
        record.add_tag('营养')
        record.add_tag('食欲')
        self.assertIn('营养', record.tags)
        self.assertIn('食欲', record.tags)
    
    def test_progress_tracking_model(self):
        """测试进度跟踪模型"""
        tracking_data = {
            'child_id': 'child_123',
            'advice_id': 'advice_123',
            'implementation_status': 'not_started'
        }
        
        tracking = ProgressTracking.from_dict(tracking_data)
        
        # 验证基本属性
        self.assertEqual(tracking.implementation_status, 'not_started')
        self.assertTrue(tracking.validate())
        
        # 测试状态变更
        tracking.start_implementation()
        self.assertEqual(tracking.implementation_status, 'in_progress')
        self.assertIsNotNone(tracking.start_date)
        
        # 测试完成
        tracking.complete_implementation(rating=4, feedback='效果很好')
        self.assertEqual(tracking.implementation_status, 'completed')
        self.assertEqual(tracking.effectiveness_rating, 4)
        self.assertIsNotNone(tracking.completion_date)
    
    def test_health_api(self):
        """测试健康检查API"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertEqual(data['status'], 'healthy')
    
    def test_version_api(self):
        """测试版本API"""
        response = self.client.get('/api/version')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertIn('name', data)
        self.assertIn('version', data)

if __name__ == '__main__':
    unittest.main()