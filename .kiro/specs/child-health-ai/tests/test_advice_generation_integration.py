"""
建议生成系统集成测试

测试ChildHealthAdviceGenerator和ChildHealthPromptManager的集成使用
"""

import unittest
from datetime import date
from app.services.child_health_advice_generator import ChildHealthAdviceGenerator
from app.services.child_health_prompt_manager import ChildHealthPromptManager


class TestAdviceGenerationIntegration(unittest.TestCase):
    """建议生成系统集成测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.advice_generator = ChildHealthAdviceGenerator()
        self.prompt_manager = ChildHealthPromptManager()
        
        # 测试用儿童档案
        self.child_profile = {
            'id': 'child_001',
            'name': '小明',
            'birth_date': date(2023, 6, 1),
            'current_age_months': 8,
            'age_group': '0-6',
            'gender': 'male',
            'special_conditions': {}
        }
    
    def test_complete_advice_generation_workflow(self):
        """测试完整的建议生成工作流程"""
        question = "8个月宝宝可以吃什么辅食？"
        
        # 1. 生成建议
        advice = self.advice_generator.generate_advice(self.child_profile, question)
        
        # 验证建议生成成功
        self.assertIsInstance(advice, dict)
        self.assertIn('main_content', advice)
        self.assertIn('child_info', advice)
        
        # 2. 基于建议生成提示词
        intent = {
            'intent': advice['metadata']['intent'],
            'confidence': advice['metadata'].get('confidence', 0.8)
        }
        
        prompt_result = self.prompt_manager.generate_prompt(intent, self.child_profile, question)
        
        # 验证提示词生成成功
        self.assertIsInstance(prompt_result, dict)
        self.assertIn('system_prompt', prompt_result)
        self.assertIn('user_prompt', prompt_result)
        
        # 验证提示词内容相关性
        system_prompt = prompt_result['system_prompt']
        user_prompt = prompt_result['user_prompt']
        
        self.assertIn('儿童健康成长AI助手', system_prompt)
        self.assertIn('0-6岁', system_prompt)
        self.assertIn(question, user_prompt)
        self.assertIn('小明', user_prompt)
    
    def test_different_age_groups_integration(self):
        """测试不同年龄段的集成处理"""
        test_cases = [
            {
                'profile': {
                    'name': '小红', 'current_age_months': 96, 'age_group': '6-12', 'gender': 'female'
                },
                'question': '孩子不爱学习怎么办？',
                'expected_intent': 'learning_education'
            },
            {
                'profile': {
                    'name': '小华', 'current_age_months': 158, 'age_group': '12-18', 'gender': 'male'
                },
                'question': '孩子进入青春期很叛逆怎么办？',
                'expected_intent': 'puberty_changes'
            }
        ]
        
        for case in test_cases:
            with self.subTest(age_group=case['profile']['age_group']):
                # 生成建议
                advice = self.advice_generator.generate_advice(case['profile'], case['question'])
                
                # 验证意图识别正确
                self.assertEqual(advice['metadata']['intent'], case['expected_intent'])
                
                # 生成提示词
                intent = {'intent': advice['metadata']['intent'], 'confidence': 0.8}
                prompt_result = self.prompt_manager.generate_prompt(intent, case['profile'], case['question'])
                
                # 验证年龄段特定内容
                age_group = case['profile']['age_group']
                self.assertIn(age_group, prompt_result['system_prompt'])
                self.assertIn(case['profile']['name'], prompt_result['user_prompt'])
    
    def test_emergency_situation_integration(self):
        """测试紧急情况的集成处理"""
        question = "宝宝发高烧39度怎么办？"
        
        # 生成建议
        advice = self.advice_generator.generate_advice(self.child_profile, question)
        
        # 验证紧急情况处理
        if advice['safety_info'].get('emergency_warning'):
            self.assertTrue(advice['safety_info']['emergency_warning']['is_emergency'])
        
        # 生成提示词
        intent = {'intent': advice['metadata']['intent'], 'confidence': 0.9}
        prompt_result = self.prompt_manager.generate_prompt(intent, self.child_profile, question)
        
        # 验证紧急情况提示词格式
        if intent['intent'] == 'emergency_child':
            self.assertIn('立即行动指导', prompt_result['user_prompt'])
            self.assertIn('专业医疗帮助', prompt_result['user_prompt'])
    
    def test_advice_and_prompt_consistency(self):
        """测试建议和提示词的一致性"""
        question = "孩子总是发脾气哭闹怎么办？"
        
        # 生成建议
        advice = self.advice_generator.generate_advice(self.child_profile, question)
        
        # 生成提示词
        intent = {'intent': advice['metadata']['intent'], 'confidence': 0.8}
        prompt_result = self.prompt_manager.generate_prompt(intent, self.child_profile, question)
        
        # 验证一致性
        advice_intent = advice['metadata']['intent']
        prompt_intent = prompt_result['metadata']['intent']
        self.assertEqual(advice_intent, prompt_intent)
        
        advice_age_group = advice['metadata']['age_group']
        prompt_age_group = prompt_result['metadata']['age_group']
        self.assertEqual(advice_age_group, prompt_age_group)
    
    def test_context_preservation_integration(self):
        """测试上下文信息在集成中的保持"""
        question = "孩子最近睡眠不好"
        context = {
            'previous_consultations': '之前咨询过营养问题',
            'current_concerns': '担心影响发育'
        }
        
        # 生成建议
        advice = self.advice_generator.generate_advice(self.child_profile, question)
        
        # 生成带上下文的提示词
        intent = {'intent': advice['metadata']['intent'], 'confidence': 0.8}
        prompt_result = self.prompt_manager.generate_prompt(intent, self.child_profile, question, context)
        
        # 验证上下文信息被保持
        user_prompt = prompt_result['user_prompt']
        self.assertIn('之前咨询过营养问题', user_prompt)
        self.assertIn('担心影响发育', user_prompt)
    
    def test_template_effectiveness_evaluation(self):
        """测试模板效果评估"""
        questions = [
            "宝宝不爱吃辅食怎么办？",
            "孩子注意力不集中",
            "如何培养孩子的社交能力？"
        ]
        
        for question in questions:
            with self.subTest(question=question):
                # 生成建议
                advice = self.advice_generator.generate_advice(self.child_profile, question)
                
                # 验证建议质量
                self.assertIn('main_content', advice)
                self.assertIn('key_recommendations', advice['main_content'])
                self.assertGreater(len(advice['main_content']['key_recommendations']), 0)
                
                # 生成提示词
                intent = {'intent': advice['metadata']['intent'], 'confidence': 0.8}
                prompt_result = self.prompt_manager.generate_prompt(intent, self.child_profile, question)
                
                # 验证提示词质量
                validation = self.prompt_manager.validate_prompt_completeness(prompt_result)
                self.assertTrue(validation['is_complete'])
    
    def test_error_handling_integration(self):
        """测试集成错误处理"""
        # 测试无效的儿童档案
        invalid_profile = {}
        question = "测试问题"
        
        # 建议生成应该有错误处理
        advice = self.advice_generator.generate_advice(invalid_profile, question)
        self.assertIsInstance(advice, dict)
        self.assertIn('main_content', advice)
        
        # 提示词生成应该有错误处理
        intent = {'intent': 'unknown', 'confidence': 0.0}
        prompt_result = self.prompt_manager.generate_prompt(intent, invalid_profile, question)
        self.assertIsInstance(prompt_result, dict)
        self.assertIn('system_prompt', prompt_result)
        self.assertIn('user_prompt', prompt_result)


if __name__ == '__main__':
    unittest.main()