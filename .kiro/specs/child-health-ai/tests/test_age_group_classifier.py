"""
年龄段分类器测试模块
"""

import unittest
from datetime import date, timedelta
from app.services.age_group_classifier import AgeGroupClassifier, AgeGroup, DevelopmentStage


class TestAgeGroupClassifier(unittest.TestCase):
    """年龄段分类器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.classifier = AgeGroupClassifier()
    
    def test_calculate_age_in_months(self):
        """测试年龄计算功能"""
        # 测试1岁儿童
        birth_date = date.today() - timedelta(days=365)
        age_months = self.classifier.calculate_age_in_months(birth_date)
        self.assertEqual(age_months, 12)
        
        # 测试6个月儿童
        birth_date = date.today() - timedelta(days=180)
        age_months = self.classifier.calculate_age_in_months(birth_date)
        self.assertAlmostEqual(age_months, 6, delta=1)
        
        # 测试新生儿
        birth_date = date.today()
        age_months = self.classifier.calculate_age_in_months(birth_date)
        self.assertEqual(age_months, 0)
        
        # 测试未来日期（应该返回0）
        future_date = date.today() + timedelta(days=30)
        age_months = self.classifier.calculate_age_in_months(future_date)
        self.assertEqual(age_months, 0)
    
    def test_classify_age_group_early_childhood(self):
        """测试早期发展期（0-6岁）分类"""
        # 测试边界值
        self.assertEqual(self.classifier.classify_age_group(0), "0-6")
        self.assertEqual(self.classifier.classify_age_group(72), "0-6")
        
        # 测试中间值
        self.assertEqual(self.classifier.classify_age_group(36), "0-6")
        self.assertEqual(self.classifier.classify_age_group(60), "0-6")
    
    def test_classify_age_group_school_age(self):
        """测试学龄期（6-12岁）分类"""
        # 测试边界值
        self.assertEqual(self.classifier.classify_age_group(73), "6-12")
        self.assertEqual(self.classifier.classify_age_group(144), "6-12")
        
        # 测试中间值
        self.assertEqual(self.classifier.classify_age_group(100), "6-12")
        self.assertEqual(self.classifier.classify_age_group(120), "6-12")
    
    def test_classify_age_group_adolescence(self):
        """测试青春期（12-18岁）分类"""
        # 测试边界值
        self.assertEqual(self.classifier.classify_age_group(145), "12-18")
        self.assertEqual(self.classifier.classify_age_group(216), "12-18")
        
        # 测试中间值
        self.assertEqual(self.classifier.classify_age_group(180), "12-18")
        self.assertEqual(self.classifier.classify_age_group(200), "12-18")
    
    def test_classify_age_group_invalid_input(self):
        """测试无效输入处理"""
        # 测试负数
        with self.assertRaises(ValueError):
            self.classifier.classify_age_group(-1)
        
        # 测试超出范围
        with self.assertRaises(ValueError):
            self.classifier.classify_age_group(250)
    
    def test_get_development_stage_infant(self):
        """测试婴儿期发展阶段识别"""
        stage_info = self.classifier.get_development_stage(6)
        
        self.assertEqual(stage_info["stage"], "infant")
        self.assertEqual(stage_info["stage_name"], "婴儿期")
        self.assertEqual(stage_info["age_group"], "0-6")
        self.assertEqual(stage_info["age_months"], 6)
        self.assertEqual(stage_info["age_years"], 0.5)
        self.assertIsInstance(stage_info["key_characteristics"], list)
        self.assertIsInstance(stage_info["typical_concerns"], list)
    
    def test_get_development_stage_toddler(self):
        """测试幼儿期发展阶段识别"""
        stage_info = self.classifier.get_development_stage(24)
        
        self.assertEqual(stage_info["stage"], "toddler")
        self.assertEqual(stage_info["stage_name"], "幼儿期")
        self.assertEqual(stage_info["age_group"], "0-6")
        self.assertEqual(stage_info["age_months"], 24)
        self.assertEqual(stage_info["age_years"], 2.0)
    
    def test_get_development_stage_preschool(self):
        """测试学龄前期发展阶段识别"""
        stage_info = self.classifier.get_development_stage(60)
        
        self.assertEqual(stage_info["stage"], "preschool")
        self.assertEqual(stage_info["stage_name"], "学龄前期")
        self.assertEqual(stage_info["age_group"], "0-6")
        self.assertEqual(stage_info["age_months"], 60)
        self.assertEqual(stage_info["age_years"], 5.0)
    
    def test_get_development_stage_school_age(self):
        """测试学龄期发展阶段识别"""
        stage_info = self.classifier.get_development_stage(100)
        
        self.assertEqual(stage_info["stage"], "school_age")
        self.assertEqual(stage_info["stage_name"], "学龄期")
        self.assertEqual(stage_info["age_group"], "6-12")
        self.assertEqual(stage_info["age_months"], 100)
        self.assertAlmostEqual(stage_info["age_years"], 8.3, places=1)
    
    def test_get_development_stage_adolescence(self):
        """测试青春期发展阶段识别"""
        stage_info = self.classifier.get_development_stage(180)
        
        self.assertEqual(stage_info["stage"], "adolescence")
        self.assertEqual(stage_info["stage_name"], "青春期")
        self.assertEqual(stage_info["age_group"], "12-18")
        self.assertEqual(stage_info["age_months"], 180)
        self.assertEqual(stage_info["age_years"], 15.0)
    
    def test_get_development_stage_boundary_cases(self):
        """测试边界情况的发展阶段识别"""
        # 测试边界值
        stage_info = self.classifier.get_development_stage(12)
        self.assertEqual(stage_info["stage"], "infant")
        
        stage_info = self.classifier.get_development_stage(13)
        self.assertEqual(stage_info["stage"], "toddler")
        
        stage_info = self.classifier.get_development_stage(36)
        self.assertEqual(stage_info["stage"], "toddler")
        
        stage_info = self.classifier.get_development_stage(37)
        self.assertEqual(stage_info["stage"], "preschool")
    
    def test_get_development_stage_invalid_input(self):
        """测试无效输入的发展阶段识别"""
        with self.assertRaises(ValueError):
            self.classifier.get_development_stage(-5)
    
    def test_get_age_specific_concerns_early_childhood(self):
        """测试早期发展期关注点"""
        concerns = self.classifier.get_age_specific_concerns("0-6")
        
        self.assertIsInstance(concerns, list)
        self.assertGreater(len(concerns), 0)
        self.assertIn("生长发育里程碑", concerns)
        self.assertIn("营养和喂养", concerns)
        self.assertIn("睡眠习惯", concerns)
    
    def test_get_age_specific_concerns_school_age(self):
        """测试学龄期关注点"""
        concerns = self.classifier.get_age_specific_concerns("6-12")
        
        self.assertIsInstance(concerns, list)
        self.assertGreater(len(concerns), 0)
        self.assertIn("学习能力发展", concerns)
        self.assertIn("社交技能", concerns)
        self.assertIn("情绪管理", concerns)
    
    def test_get_age_specific_concerns_adolescence(self):
        """测试青春期关注点"""
        concerns = self.classifier.get_age_specific_concerns("12-18")
        
        self.assertIsInstance(concerns, list)
        self.assertGreater(len(concerns), 0)
        self.assertIn("青春期身体变化", concerns)
        self.assertIn("心理健康", concerns)
        self.assertIn("独立性发展", concerns)
    
    def test_get_age_specific_concerns_invalid_age_group(self):
        """测试无效年龄段的关注点"""
        concerns = self.classifier.get_age_specific_concerns("invalid")
        self.assertEqual(concerns, [])
    
    def test_is_transition_period(self):
        """测试过渡期判断"""
        # 测试过渡期
        self.assertTrue(self.classifier.is_transition_period(12))  # 婴儿期到幼儿期
        self.assertTrue(self.classifier.is_transition_period(36))  # 幼儿期到学龄前期
        self.assertTrue(self.classifier.is_transition_period(72))  # 学龄前期到学龄期
        self.assertTrue(self.classifier.is_transition_period(144)) # 学龄期到青春期
        
        # 测试非过渡期
        self.assertFalse(self.classifier.is_transition_period(6))   # 婴儿期中期
        self.assertFalse(self.classifier.is_transition_period(24))  # 幼儿期中期
        self.assertFalse(self.classifier.is_transition_period(60))  # 学龄前期中期
        self.assertFalse(self.classifier.is_transition_period(100)) # 学龄期中期
        self.assertFalse(self.classifier.is_transition_period(180)) # 青春期中期
    
    def test_stage_characteristics_completeness(self):
        """测试发展阶段特征的完整性"""
        for age_months in [6, 24, 60, 100, 180]:
            stage_info = self.classifier.get_development_stage(age_months)
            
            # 确保所有字段都存在
            required_fields = [
                "stage", "stage_name", "age_group", "age_months", 
                "age_years", "key_characteristics", "typical_concerns"
            ]
            for field in required_fields:
                self.assertIn(field, stage_info)
            
            # 确保列表字段不为空
            self.assertGreater(len(stage_info["key_characteristics"]), 0)
            self.assertGreater(len(stage_info["typical_concerns"]), 0)
    
    def test_age_group_consistency(self):
        """测试年龄段分类的一致性"""
        # 测试相同年龄段内的一致性
        for age_months in range(0, 73):
            age_group = self.classifier.classify_age_group(age_months)
            self.assertEqual(age_group, "0-6")
        
        for age_months in range(73, 145):
            age_group = self.classifier.classify_age_group(age_months)
            self.assertEqual(age_group, "6-12")
        
        for age_months in range(145, 217):
            age_group = self.classifier.classify_age_group(age_months)
            self.assertEqual(age_group, "12-18")


if __name__ == '__main__':
    unittest.main()