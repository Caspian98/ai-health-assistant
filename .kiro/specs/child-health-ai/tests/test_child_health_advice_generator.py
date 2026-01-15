"""
儿童健康建议生成器测试
"""

import unittest
from datetime import date, datetime
from app.services.child_health_advice_generator import ChildHealthAdviceGenerator


class TestChildHealthAdviceGenerator(unittest.TestCase):
    """儿童健康建议生成器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.generator = ChildHealthAdviceGenerator()
        
        # 测试用儿童档案
        self.child_profiles = {
            'infant': {
                'id': 'child_001',
                'name': '小明',
                'birth_date': date(2023, 6, 1),
                'current_age_months': 8,
                'age_group': '0-6',
                'gender': 'male',
                'special_conditions': {}
            },
            'school_age': {
                'id': 'child_002',
                'name': '小红',
                'birth_date': date(2016, 3, 15),
                'current_age_months': 96,
                'age_group': '6-12',
                'gender': 'female',
                'special_conditions': {}
            },
            'adolescent': {
                'id': 'child_003',
                'name': '小华',
                'birth_date': date(2010, 9, 20),
                'current_age_months': 158,
                'age_group': '12-18',
                'gender': 'male',
                'special_conditions': {}
            }
        }
    
    def test_generate_advice_for_infant_nutrition(self):
        """测试为婴儿生成营养建议"""
        child_profile = self.child_profiles['infant']
        question = "8个月宝宝可以吃什么辅食？"
        
        advice = self.generator.generate_advice(child_profile, question)
        
        # 验证基本结构
        self.assertIn('child_info', advice)
        self.assertIn('summary', advice)
        self.assertIn('main_content', advice)
        self.assertIn('safety_info', advice)
        self.assertIn('metadata', advice)
        
        # 验证儿童信息
        self.assertEqual(advice['child_info']['name'], '小明')
        self.assertEqual(advice['child_info']['age_group'], '0-6')
        
        # 验证建议内容
        self.assertIn('title', advice['main_content'])
        self.assertIn('key_recommendations', advice['main_content'])
        self.assertIn('detailed_guidance', advice['main_content'])
        
        # 验证安全信息
        self.assertIn('medical_disclaimer', advice['safety_info'])
        
        # 验证元数据
        self.assertIn('intent', advice['metadata'])
        self.assertIn('age_group', advice['metadata'])
        self.assertIn('generated_at', advice['metadata'])
    
    def test_generate_advice_for_school_age_learning(self):
        """测试为学龄儿童生成学习建议"""
        child_profile = self.child_profiles['school_age']
        question = "孩子不爱学习怎么办？"
        
        advice = self.generator.generate_advice(child_profile, question)
        
        # 验证年龄段特定内容
        self.assertEqual(advice['child_info']['age_group'], '6-12')
        
        # 验证建议内容包含学习相关要素
        content_str = str(advice['main_content'])
        self.assertTrue(any(keyword in content_str for keyword in ['学习', '兴趣', '习惯']))
        
        # 验证有后续建议
        self.assertIn('follow_up', advice)
        self.assertIn('monitoring_suggestions', advice['follow_up'])
    
    def test_generate_advice_for_adolescent_puberty(self):
        """测试为青少年生成青春期建议"""
        child_profile = self.child_profiles['adolescent']
        question = "孩子进入青春期很叛逆怎么办？"
        
        advice = self.generator.generate_advice(child_profile, question)
        
        # 验证年龄段
        self.assertEqual(advice['child_info']['age_group'], '12-18')
        
        # 验证青春期相关内容
        content_str = str(advice)
        self.assertTrue(any(keyword in content_str for keyword in ['青春期', '独立', '沟通']))
        
        # 验证有年龄段特定提示
        self.assertIn('additional_info', advice)
        self.assertIn('age_specific_tips', advice['additional_info'])
    
    def test_emergency_intent_handling(self):
        """测试紧急情况意图处理"""
        child_profile = self.child_profiles['infant']
        question = "宝宝发高烧39度怎么办？"
        
        advice = self.generator.generate_advice(child_profile, question)
        
        # 验证紧急警告
        if advice['safety_info'].get('emergency_warning'):
            self.assertTrue(advice['safety_info']['emergency_warning']['is_emergency'])
            self.assertIn('立即', advice['safety_info']['emergency_warning']['message'])
    
    def test_customize_for_age_group(self):
        """测试年龄段定制功能"""
        # 准备基础建议
        base_advice = {
            'intent': 'nutrition_feeding',
            'age_group': '0-6',
            'main_advice': '基础营养建议',
            'detailed_steps': ['步骤1', '步骤2']
        }
        
        # 测试0-6岁定制
        customized = self.generator.customize_for_age_group(base_advice, '0-6', 8)
        self.assertIn('age_specific_focus', customized)
        self.assertIn('age_specific_concerns', customized)
        
        # 测试6-12岁定制
        base_advice['age_group'] = '6-12'
        customized = self.generator.customize_for_age_group(base_advice, '6-12', 96)
        self.assertIn('age_specific_focus', customized)
        
        # 测试12-18岁定制
        base_advice['age_group'] = '12-18'
        customized = self.generator.customize_for_age_group(base_advice, '12-18', 158)
        self.assertIn('age_specific_focus', customized)
    
    def test_add_safety_warnings(self):
        """测试安全警告添加"""
        advice = {
            'intent': 'nutrition_feeding',
            'age_group': '0-6'
        }
        
        intent = {
            'intent': 'nutrition_feeding',
            'confidence': 0.8
        }
        
        advice_with_safety = self.generator.add_safety_warnings(advice, intent, '0-6')
        
        # 验证医疗免责声明
        self.assertIn('medical_disclaimer', advice_with_safety)
        self.assertIn('参考', advice_with_safety['medical_disclaimer'])
        
        # 测试紧急情况
        emergency_intent = {
            'intent': 'emergency_child',
            'confidence': 0.9
        }
        
        emergency_advice = self.generator.add_safety_warnings(advice, emergency_intent, '0-6')
        self.assertIn('emergency_warning', emergency_advice)
        if emergency_advice['emergency_warning']:
            self.assertTrue(emergency_advice['emergency_warning']['is_emergency'])
    
    def test_format_for_parents(self):
        """测试家长友好格式化"""
        advice = {
            'intent': 'nutrition_feeding',
            'intent_description': '营养喂养',
            'age_group': '0-6',
            'stage_name': '婴儿期',
            'main_advice': '测试建议',
            'detailed_steps': ['步骤1', '步骤2'],
            'key_points': ['要点1', '要点2'],
            'what_to_expect': '预期效果',
            'when_to_seek_help': ['情况1', '情况2'],
            'confidence': 0.8
        }
        
        child_profile = self.child_profiles['infant']
        
        formatted = self.generator.format_for_parents(advice, child_profile)
        
        # 验证格式化结构
        self.assertIn('child_info', formatted)
        self.assertIn('summary', formatted)
        self.assertIn('main_content', formatted)
        self.assertIn('additional_info', formatted)
        self.assertIn('safety_info', formatted)
        self.assertIn('metadata', formatted)
        
        # 验证内容包含孩子姓名
        self.assertIn('小明', formatted['summary'])
        self.assertIn('小明', formatted['main_content']['title'])
    
    def test_intent_to_knowledge_mapping(self):
        """测试意图到知识库主题的映射"""
        # 测试各种意图映射
        mappings = [
            ('growth_development', 'milestones'),
            ('nutrition_feeding', 'nutrition'),
            ('behavior_psychology', 'emotional'),
            ('safety_prevention', 'safety'),
            ('learning_education', 'learning'),
            ('puberty_changes', 'puberty')
        ]
        
        for intent_name, expected_topic in mappings:
            topic = self.generator._map_intent_to_knowledge_topic(intent_name)
            self.assertEqual(topic, expected_topic)
        
        # 测试未知意图
        unknown_topic = self.generator._map_intent_to_knowledge_topic('unknown_intent')
        self.assertEqual(unknown_topic, 'milestones')
    
    def test_fallback_advice_generation(self):
        """测试备用建议生成"""
        fallback = self.generator._generate_fallback_advice("测试问题", "6-12")
        
        # 验证备用建议结构
        self.assertIn('child_info', fallback)
        self.assertIn('summary', fallback)
        self.assertIn('main_content', fallback)
        self.assertIn('safety_info', fallback)
        self.assertIn('metadata', fallback)
        
        # 验证备用建议内容
        self.assertEqual(fallback['metadata']['intent'], 'fallback')
        self.assertEqual(fallback['child_info']['age_group'], '6-12')
        self.assertIn('通用', fallback['main_content']['title'])
    
    def test_advice_templates_completeness(self):
        """测试建议模板完整性"""
        # 验证所有意图都有对应模板
        expected_intents = [
            'growth_development', 'nutrition_feeding', 'behavior_psychology',
            'safety_prevention', 'learning_education', 'sleep_habits',
            'social_skills', 'puberty_changes', 'parent_guidance', 'emergency_child'
        ]
        
        for intent in expected_intents:
            self.assertIn(intent, self.generator.advice_templates)
            template = self.generator.advice_templates[intent]
            
            # 验证模板结构
            self.assertIn('main_advice', template)
            self.assertIn('detailed_steps', template)
            self.assertIn('key_points', template)
            self.assertIn('what_to_expect', template)
            self.assertIn('when_to_seek_help', template)
    
    def test_safety_warnings_completeness(self):
        """测试安全警告完整性"""
        # 验证主要意图都有安全警告
        main_intents = ['growth_development', 'nutrition_feeding', 'behavior_psychology', 'safety_prevention']
        age_groups = ['0-6', '6-12', '12-18']
        
        for intent in main_intents:
            if intent in self.generator.safety_warnings:
                for age_group in age_groups:
                    if age_group in self.generator.safety_warnings[intent]:
                        warnings = self.generator.safety_warnings[intent][age_group]
                        self.assertIsInstance(warnings, list)
                        self.assertGreater(len(warnings), 0)
    
    def test_error_handling(self):
        """测试错误处理"""
        # 测试无效的儿童档案
        invalid_profile = {}
        question = "测试问题"
        
        advice = self.generator.generate_advice(invalid_profile, question)
        
        # 应该返回备用建议而不是抛出异常
        self.assertIsInstance(advice, dict)
        self.assertIn('main_content', advice)
    
    def test_follow_up_suggestions(self):
        """测试后续建议生成"""
        intent = {'intent': 'nutrition_feeding', 'confidence': 0.8}
        development_info = {'stage': 'infant', 'stage_name': '婴儿期'}
        
        follow_up = self.generator._generate_follow_up_suggestions(intent, '0-6', development_info)
        
        # 验证后续建议结构
        self.assertIn('monitoring_suggestions', follow_up)
        self.assertIn('timeline_expectations', follow_up)
        self.assertIn('next_steps', follow_up)
        self.assertIn('professional_consultation', follow_up)
        self.assertIn('related_topics', follow_up)
        
        # 验证内容不为空
        self.assertGreater(len(follow_up['monitoring_suggestions']), 0)
        self.assertGreater(len(follow_up['next_steps']), 0)
        self.assertGreater(len(follow_up['related_topics']), 0)


if __name__ == '__main__':
    unittest.main()