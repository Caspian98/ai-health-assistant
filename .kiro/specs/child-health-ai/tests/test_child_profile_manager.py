"""
儿童档案管理核心类单元测试
"""
import unittest
import tempfile
import os
import sqlite3
from datetime import date, datetime, timedelta
from app.services.child_profile_manager import ChildProfileManager
from app.repositories.child_repository import ChildRepository
from app.models.child import Child


class TestChildRepository(ChildRepository):
    """测试用的儿童档案数据访问类"""
    
    def __init__(self, db_path):
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row


class TestChildProfileManager(unittest.TestCase):
    """儿童档案管理器测试类"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时数据库
        self.db_fd, self.db_path = tempfile.mkstemp()
        
        # 初始化数据库表
        self._init_test_db()
        
        # 创建测试用的repository和manager
        test_repo = TestChildRepository(self.db_path)
        self.manager = ChildProfileManager(test_repo)
        
        # 测试数据
        self.parent_id = "parent_123"
        self.child_data = {
            'name': '小明',
            'birth_date': '2020-01-15',
            'gender': 'male'
        }
    
    def _init_test_db(self):
        """初始化测试数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建儿童档案表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS children (
                id TEXT PRIMARY KEY,
                parent_id TEXT NOT NULL,
                name TEXT NOT NULL,
                birth_date DATE NOT NULL,
                gender TEXT CHECK(gender IN ('male', 'female')),
                current_age_months INTEGER NOT NULL,
                age_group TEXT CHECK(age_group IN ('0-6', '6-12', '12-18')),
                special_conditions TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建成长记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS growth_records (
                id TEXT PRIMARY KEY,
                child_id TEXT NOT NULL,
                record_type TEXT NOT NULL,
                content TEXT NOT NULL,
                advice_given TEXT,
                follow_up_needed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id)
            )
        ''')
        
        # 创建进度跟踪表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress_tracking (
                id TEXT PRIMARY KEY,
                child_id TEXT NOT NULL,
                advice_id TEXT NOT NULL,
                implementation_status TEXT CHECK(implementation_status IN ('not_started', 'in_progress', 'completed', 'abandoned')),
                effectiveness_rating INTEGER CHECK(effectiveness_rating BETWEEN 1 AND 5),
                parent_feedback TEXT,
                next_check_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (child_id) REFERENCES children(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def tearDown(self):
        """测试后清理"""
        os.close(self.db_fd)
        os.unlink(self.db_path)
    
    def test_create_child_profile_success(self):
        """测试成功创建儿童档案"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        self.assertNotEqual(child_id, "")
        self.assertTrue(len(child_id) > 0)
        
        # 验证档案是否正确保存
        profile = self.manager.get_child_profile(child_id)
        self.assertIsNotNone(profile)
        self.assertEqual(profile['name'], '小明')
        self.assertEqual(profile['parent_id'], self.parent_id)
        self.assertEqual(profile['gender'], 'male')
    
    def test_create_child_profile_invalid_data(self):
        """测试创建儿童档案时数据无效"""
        invalid_data = {
            'name': '',  # 空名称
            'birth_date': '2020-01-15',
            'gender': 'invalid'  # 无效性别
        }
        
        child_id = self.manager.create_child_profile(self.parent_id, invalid_data)
        self.assertEqual(child_id, "")
    
    def test_get_child_profile_exists(self):
        """测试获取存在的儿童档案"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        profile = self.manager.get_child_profile(child_id)
        
        self.assertIsNotNone(profile)
        self.assertEqual(profile['name'], '小明')
        self.assertIn('age_in_years', profile)
        self.assertIn('development_stage', profile)
    
    def test_get_child_profile_not_exists(self):
        """测试获取不存在的儿童档案"""
        profile = self.manager.get_child_profile("nonexistent_id")
        self.assertIsNone(profile)
    
    def test_update_child_profile_success(self):
        """测试成功更新儿童档案"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        updates = {
            'name': '小明明',
            'gender': 'female'
        }
        
        result = self.manager.update_child_profile(child_id, updates)
        self.assertTrue(result)
        
        # 验证更新结果
        profile = self.manager.get_child_profile(child_id)
        self.assertEqual(profile['name'], '小明明')
        self.assertEqual(profile['gender'], 'female')
    
    def test_update_child_profile_not_exists(self):
        """测试更新不存在的儿童档案"""
        result = self.manager.update_child_profile("nonexistent_id", {'name': '新名字'})
        self.assertFalse(result)
    
    def test_update_birth_date_recalculates_age(self):
        """测试更新出生日期时重新计算年龄"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        # 更新出生日期为更早的日期
        new_birth_date = '2018-01-15'
        result = self.manager.update_child_profile(child_id, {'birth_date': new_birth_date})
        self.assertTrue(result)
        
        # 验证年龄和年龄段是否更新
        profile = self.manager.get_child_profile(child_id)
        self.assertGreater(profile['current_age_months'], 48)  # 应该大于4岁
        # 2018年出生的孩子现在应该是6-7岁，属于6-12岁段
        self.assertEqual(profile['age_group'], '6-12')
    
    def test_list_children_by_parent(self):
        """测试获取家长的儿童列表"""
        # 创建多个儿童档案
        child1_data = self.child_data.copy()
        child1_data['name'] = '小明'
        child1_id = self.manager.create_child_profile(self.parent_id, child1_data)
        
        child2_data = self.child_data.copy()
        child2_data['name'] = '小红'
        child2_data['gender'] = 'female'
        child2_id = self.manager.create_child_profile(self.parent_id, child2_data)
        
        # 为另一个家长创建儿童档案
        other_parent_id = "parent_456"
        child3_data = self.child_data.copy()
        child3_data['name'] = '小刚'
        child3_id = self.manager.create_child_profile(other_parent_id, child3_data)
        
        # 获取第一个家长的儿童列表
        children = self.manager.list_children(self.parent_id)
        self.assertEqual(len(children), 2)
        
        names = [child['name'] for child in children]
        self.assertIn('小明', names)
        self.assertIn('小红', names)
        self.assertNotIn('小刚', names)
    
    def test_get_age_group(self):
        """测试获取儿童年龄段"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        age_group = self.manager.get_age_group(child_id)
        
        self.assertEqual(age_group, '0-6')  # 2020年出生的孩子应该在0-6岁段
    
    def test_calculate_age_months(self):
        """测试年龄计算功能"""
        # 测试不同格式的出生日期
        birth_date_str = '2020-01-15'
        age_months = self.manager.calculate_age_months(birth_date_str)
        self.assertGreater(age_months, 0)
        
        birth_date_obj = date(2020, 1, 15)
        age_months2 = self.manager.calculate_age_months(birth_date_obj)
        self.assertEqual(age_months, age_months2)
        
        # 测试未来日期
        future_date = date.today() + timedelta(days=30)
        age_months_future = self.manager.calculate_age_months(future_date)
        self.assertEqual(age_months_future, 0)
    
    def test_classify_age_group(self):
        """测试年龄段分类功能"""
        # 测试不同年龄的分类
        self.assertEqual(self.manager.classify_age_group(36), '0-6')  # 3岁
        self.assertEqual(self.manager.classify_age_group(72), '0-6')  # 6岁
        self.assertEqual(self.manager.classify_age_group(96), '6-12')  # 8岁
        self.assertEqual(self.manager.classify_age_group(144), '6-12')  # 12岁
        self.assertEqual(self.manager.classify_age_group(180), '12-18')  # 15岁
    
    def test_get_development_stage(self):
        """测试获取发展阶段"""
        # 创建不同年龄的儿童
        infant_data = self.child_data.copy()
        infant_data['birth_date'] = (date.today() - timedelta(days=180)).isoformat()  # 6个月
        infant_id = self.manager.create_child_profile(self.parent_id, infant_data)
        
        stage = self.manager.get_development_stage(infant_id)
        self.assertEqual(stage, 'infant')
    
    def test_search_children(self):
        """测试搜索儿童档案"""
        # 创建多个儿童档案
        names = ['小明', '小红', '明明', '红红']
        child_ids = []
        
        for name in names:
            child_data = self.child_data.copy()
            child_data['name'] = name
            child_id = self.manager.create_child_profile(self.parent_id, child_data)
            child_ids.append(child_id)
        
        # 搜索包含"明"的儿童
        results = self.manager.search_children(self.parent_id, '明')
        self.assertEqual(len(results), 2)
        
        result_names = [child['name'] for child in results]
        self.assertIn('小明', result_names)
        self.assertIn('明明', result_names)
    
    def test_delete_child_profile(self):
        """测试删除儿童档案"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        # 确认档案存在
        profile = self.manager.get_child_profile(child_id)
        self.assertIsNotNone(profile)
        
        # 删除档案
        result = self.manager.delete_child_profile(child_id)
        self.assertTrue(result)
        
        # 确认档案已删除
        profile = self.manager.get_child_profile(child_id)
        self.assertIsNone(profile)
    
    def test_special_conditions_management(self):
        """测试特殊情况管理"""
        child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        # 添加特殊情况
        result = self.manager.add_special_condition(child_id, '过敏体质')
        self.assertTrue(result)
        
        result = self.manager.add_special_condition(child_id, '早产儿')
        self.assertTrue(result)
        
        # 验证特殊情况已添加
        profile = self.manager.get_child_profile(child_id)
        self.assertIn('过敏体质', profile['special_conditions'])
        self.assertIn('早产儿', profile['special_conditions'])
        
        # 移除特殊情况
        result = self.manager.remove_special_condition(child_id, '过敏体质')
        self.assertTrue(result)
        
        # 验证特殊情况已移除
        profile = self.manager.get_child_profile(child_id)
        self.assertNotIn('过敏体质', profile['special_conditions'])
        self.assertIn('早产儿', profile['special_conditions'])
    
    def test_get_children_with_special_conditions(self):
        """测试获取有特殊情况的儿童"""
        # 创建普通儿童
        normal_child_id = self.manager.create_child_profile(self.parent_id, self.child_data)
        
        # 创建有特殊情况的儿童
        special_child_data = self.child_data.copy()
        special_child_data['name'] = '特殊儿童'
        special_child_id = self.manager.create_child_profile(self.parent_id, special_child_data)
        self.manager.add_special_condition(special_child_id, '发育迟缓')
        
        # 获取有特殊情况的儿童
        special_children = self.manager.get_children_with_special_conditions(self.parent_id)
        self.assertEqual(len(special_children), 1)
        self.assertEqual(special_children[0]['name'], '特殊儿童')
    
    def test_get_age_statistics(self):
        """测试获取年龄段统计"""
        # 创建不同年龄段的儿童
        ages_and_groups = [
            ('2022-01-01', '0-6'),  # 2岁
            ('2019-01-01', '0-6'),  # 5岁
            ('2015-01-01', '6-12'), # 9岁
            ('2010-01-01', '12-18') # 14岁
        ]
        
        for birth_date, expected_group in ages_and_groups:
            child_data = self.child_data.copy()
            child_data['birth_date'] = birth_date
            child_data['name'] = f'儿童_{birth_date}'
            self.manager.create_child_profile(self.parent_id, child_data)
        
        # 获取统计数据
        stats = self.manager.get_age_statistics()
        
        # 验证统计结果
        total_children = sum(stats.values())
        self.assertEqual(total_children, 4)  # 应该有4个儿童
        
        # 检查各年龄段都有儿童
        self.assertGreaterEqual(stats.get('0-6', 0), 1)
        self.assertGreaterEqual(stats.get('6-12', 0), 1)
        self.assertGreaterEqual(stats.get('12-18', 0), 1)


if __name__ == '__main__':
    unittest.main()