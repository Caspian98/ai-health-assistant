"""
儿童健康提示词管理器测试
"""

import unittest
from datetime import date
from app.services.child_health_prompt_manager import ChildHealthPromptManager


class TestChildHealthPromptManager(unittest.TestCase):
    """儿童健康提示词管理器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.prompt_manager = ChildHealthPromptManager()
        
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
                'special_conditions': {'过敏': '花粉过敏'}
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
        
        # 测试用意图
        self.test_intents = {
            'nutrition': {
                'intent': 'nutrition_feeding',
                'confidence': 0.85,
                'matches': ['营养', '喂养']
            },
            'behavior': {
                'intent': 'behavior_psychology',
                'confidence': 0.78,
                'matches': ['行为', '心理']
            },
            'emergency': {
                'intent': 'emergency_child',
                'confidence': 0.95,
                'matches': ['紧急', '发烧']
            }
        }
    
    def test_generate_prompt_for_infant_nutrition(self):
        """测试为婴儿营养问题生成提示词"""
        child_profile = self.child_profiles['infant']
        intent = self.test_intents['nutrition']
        question = "8个月宝宝可以吃什么辅食？"
        
        prompt_result = self.prompt_manager.generate_prompt(intent, child_profile, question)
        
        # 验证基本结构
        self.assertIn('system_prompt', prompt_result)
        self.assertIn('user_prompt', prompt_result)
        self.assertIn('metadata', prompt_result)
        
        # 验证系统提示词包含相关内容
        system_prompt = prompt_result['system_prompt']
        self.assertIn('儿童健康成长AI助手', system_prompt)
        self.assertIn('0-6岁', system_prompt)
        self.assertIn('营养', system_prompt)
        
        # 验证用户提示词包含问题和儿童信息
        user_prompt = prompt_result['user_prompt']
        self.assertIn(question, user_prompt)
        self.assertIn('小明', user_prompt)
        self.assertIn('8个月', user_prompt)
        
        # 验证元数据
        metadata = prompt_result['metadata']
        self.assertEqual(metadata['intent'], 'nutrition_feeding')
        self.assertEqual(metadata['age_group'], '0-6')
        self.assertEqual(metadata['age_months'], 8)
    
    def test_generate_prompt_for_school_age_behavior(self):
        """测试为学龄儿童行为问题生成提示词"""
        child_profile = self.child_profiles['school_age']
        intent = self.test_intents['behavior']
        question = "孩子在学校不听话怎么办？"
        
        prompt_result = self.prompt_manager.generate_prompt(intent, child_profile, question)
        
        # 验证年龄段特定内容
        system_prompt = prompt_result['system_prompt']
        self.assertIn('6-12岁', system_prompt)
        self.assertIn('学龄期', system_prompt)
        
        # 验证意图特定内容
        user_prompt = prompt_result['user_prompt']
        self.assertIn('行为心理', user_prompt)
        self.assertIn('情绪调节', user_prompt)
        
        # 验证儿童特殊情况
        self.assertIn('过敏', user_prompt)
        self.assertIn('花粉过敏', user_prompt)
    
    def test_generate_prompt_for_adolescent_puberty(self):
        """测试为青少年青春期问题生成提示词"""
        child_profile = self.child_profiles['adolescent']
        intent = {'intent': 'puberty_changes', 'confidence': 0.82}
        question = "孩子进入青春期很叛逆怎么办？"
        
        prompt_result = self.prompt_manager.generate_prompt(intent, child_profile, question)
        
        # 验证青春期特定内容
        system_prompt = prompt_result['system_prompt']
        self.assertIn('12-18岁', system_prompt)
        self.assertIn('青春期', system_prompt)
        
        user_prompt = prompt_result['user_prompt']
        self.assertIn('青春期变化', user_prompt)
        self.assertIn('独立性', user_prompt)
    
    def test_emergency_intent_prompt(self):
        """测试紧急情况意图的提示词生成"""
        child_profile = self.child_profiles['infant']
        intent = self.test_intents['emergency']
        question = "宝宝发高烧39度怎么办？"
        
        prompt_result = self.prompt_manager.generate_prompt(intent, child_profile, question)
        
        # 验证紧急情况特殊格式
        user_prompt = prompt_result['user_prompt']
        self.assertIn('紧急情况回答格式', user_prompt)
        self.assertIn('立即行动指导', user_prompt)
        self.assertIn('专业医疗帮助', user_prompt)
    
    def test_generate_prompt_with_context(self):
        """测试带上下文信息的提示词生成"""
        child_profile = self.child_profiles['school_age']
        intent = self.test_intents['behavior']
        question = "孩子最近情绪不稳定"
        context = {
            'previous_consultations': '之前咨询过学习问题',
            'current_concerns': '担心影响学习成绩',
            'family_situation': '父母工作较忙'
        }
        
        prompt_result = self.prompt_manager.generate_prompt(intent, child_profile, question, context)
        
        # 验证上下文信息被包含
        user_prompt = prompt_result['user_prompt']
        self.assertIn('之前咨询过学习问题', user_prompt)
        self.assertIn('担心影响学习成绩', user_prompt)
        self.assertIn('父母工作较忙', user_prompt)
    
    def test_system_prompt_generation(self):
        """测试系统提示词生成"""
        child_profile = self.child_profiles['infant']
        
        system_prompt = self.prompt_manager._generate_system_prompt(
            'nutrition_feeding', '0-6', child_profile
        )
        
        # 验证包含基础角色
        self.assertIn('儿童健康成长AI助手', system_prompt)
        
        # 验证包含年龄段特定角色
        self.assertIn('0-6岁', system_prompt)
        self.assertIn('婴幼儿', system_prompt)
        
        # 验证包含意图特定角色
        self.assertIn('营养学', system_prompt)
        
        # 验证包含安全指导原则
        self.assertIn('安全指导原则', system_prompt)
        
        # 验证包含儿童特定信息
        self.assertIn('小明', system_prompt)
    
    def test_user_prompt_generation(self):
        """测试用户提示词生成"""
        child_profile = self.child_profiles['school_age']
        question = "孩子不爱学习怎么办？"
        
        user_prompt = self.prompt_manager._generate_user_prompt(
            'learning_education', '6-12', child_profile, question
        )
        
        # 验证包含问题
        self.assertIn(question, user_prompt)
        
        # 验证包含儿童信息
        self.assertIn('小红', user_prompt)
        self.assertIn('8岁', user_prompt)
        
        # 验证包含年龄段特定要求
        self.assertIn('6-12岁', user_prompt)
        
        # 验证包含意图特定要求
        self.assertIn('学习教育', user_prompt)
        
        # 验证包含输出格式要求
        self.assertIn('回答格式要求', user_prompt)
    
    def test_child_context_generation(self):
        """测试儿童上下文信息生成"""
        child_profile = self.child_profiles['school_age']
        
        context = self.prompt_manager._generate_child_context(child_profile)
        
        # 验证包含基本信息
        self.assertIn('小红', context)
        self.assertIn('8.0岁', context)
        self.assertIn('96个月', context)
        self.assertIn('女孩', context)
        self.assertIn('6-12', context)
        
        # 验证包含特殊情况
        self.assertIn('过敏', context)
        self.assertIn('花粉过敏', context)
    
    def test_child_info_formatting(self):
        """测试儿童信息格式化"""
        child_profile = self.child_profiles['infant']
        
        info = self.prompt_manager._format_child_info(child_profile)
        
        # 验证格式化结果
        self.assertIn('小明', info)
        self.assertIn('0.7岁', info)
        self.assertIn('男孩', info)
    
    def test_context_info_formatting(self):
        """测试上下文信息格式化"""
        context = {
            'previous_consultations': '营养咨询',
            'current_concerns': '发育迟缓',
            'family_situation': '单亲家庭'
        }
        
        formatted = self.prompt_manager._format_context_info(context)
        
        # 验证格式化结果
        self.assertIn('历史咨询：营养咨询', formatted)
        self.assertIn('当前关注：发育迟缓', formatted)
        self.assertIn('家庭情况：单亲家庭', formatted)
    
    def test_output_format_requirements(self):
        """测试输出格式要求"""
        # 测试普通意图
        normal_format = self.prompt_manager._get_output_format_requirements('nutrition_feeding', '0-6')
        self.assertIn('问题理解和分析', normal_format)
        self.assertIn('专业建议和指导', normal_format)
        
        # 测试紧急意图
        emergency_format = self.prompt_manager._get_output_format_requirements('emergency_child', '0-6')
        self.assertIn('立即行动指导', emergency_format)
        self.assertIn('紧急联系方式', emergency_format)
    
    def test_template_retrieval(self):
        """测试模板检索功能"""
        # 测试按意图获取模板
        nutrition_template = self.prompt_manager.get_template_by_intent('nutrition_feeding')
        self.assertIsNotNone(nutrition_template)
        self.assertIn('user_prompt', nutrition_template)
        self.assertIn('key_elements', nutrition_template)
        
        # 测试按年龄段获取模板
        infant_template = self.prompt_manager.get_template_by_age_group('0-6')
        self.assertIsNotNone(infant_template)
        self.assertIn('user_prompt', infant_template)
        self.assertIn('focus_areas', infant_template)
        
        # 测试不存在的模板
        unknown_template = self.prompt_manager.get_template_by_intent('unknown_intent')
        self.assertIsNone(unknown_template)
    
    def test_prompt_completeness_validation(self):
        """测试提示词完整性验证"""
        # 测试完整的提示词
        complete_prompt = {
            'system_prompt': '这是系统提示词',
            'user_prompt': '这是用户提示词'
        }
        
        validation = self.prompt_manager.validate_prompt_completeness(complete_prompt)
        self.assertTrue(validation['is_complete'])
        self.assertTrue(validation['system_prompt'])
        self.assertTrue(validation['user_prompt'])
        
        # 测试不完整的提示词
        incomplete_prompt = {
            'system_prompt': '这是系统提示词'
            # 缺少 user_prompt
        }
        
        validation = self.prompt_manager.validate_prompt_completeness(incomplete_prompt)
        self.assertFalse(validation['is_complete'])
        self.assertTrue(validation['system_prompt'])
        self.assertFalse(validation['user_prompt'])
    
    def test_supported_intents_and_age_groups(self):
        """测试支持的意图和年龄段列表"""
        # 测试支持的意图
        intents = self.prompt_manager.get_all_supported_intents()
        self.assertIsInstance(intents, list)
        self.assertIn('nutrition_feeding', intents)
        self.assertIn('behavior_psychology', intents)
        self.assertIn('emergency_child', intents)
        
        # 测试支持的年龄段
        age_groups = self.prompt_manager.get_all_supported_age_groups()
        self.assertIsInstance(age_groups, list)
        self.assertIn('0-6', age_groups)
        self.assertIn('6-12', age_groups)
        self.assertIn('12-18', age_groups)
    
    def test_template_update(self):
        """测试模板更新功能"""
        # 测试更新意图模板
        new_template = {
            'user_prompt': '新的用户提示词',
            'key_elements': ['新要素1', '新要素2']
        }
        
        success = self.prompt_manager.update_template('intent', 'test_intent', new_template)
        self.assertTrue(success)
        
        # 验证更新结果
        updated_template = self.prompt_manager.get_template_by_intent('test_intent')
        self.assertEqual(updated_template['user_prompt'], '新的用户提示词')
        
        # 测试更新年龄段模板
        age_template = {
            'user_prompt': '新的年龄段提示词',
            'focus_areas': ['新焦点1', '新焦点2']
        }
        
        success = self.prompt_manager.update_template('age_group', 'test_age', age_template)
        self.assertTrue(success)
        
        # 测试无效的模板类型
        success = self.prompt_manager.update_template('invalid_type', 'test', {})
        self.assertFalse(success)
    
    def test_template_structure_completeness(self):
        """测试模板结构完整性"""
        # 验证所有意图模板都有必要的字段
        for intent_name in self.prompt_manager.get_all_supported_intents():
            template = self.prompt_manager.get_template_by_intent(intent_name)
            self.assertIn('user_prompt', template)
            self.assertIn('key_elements', template)
            self.assertIsInstance(template['key_elements'], list)
            self.assertGreater(len(template['key_elements']), 0)
        
        # 验证所有年龄段模板都有必要的字段
        for age_group in self.prompt_manager.get_all_supported_age_groups():
            template = self.prompt_manager.get_template_by_age_group(age_group)
            self.assertIn('user_prompt', template)
            self.assertIn('focus_areas', template)
            self.assertIsInstance(template['focus_areas'], list)
            self.assertGreater(len(template['focus_areas']), 0)
    
    def test_system_roles_completeness(self):
        """测试系统角色定义完整性"""
        # 验证基础角色
        self.assertIn('base', self.prompt_manager.system_roles)
        self.assertIn('儿童健康成长AI助手', self.prompt_manager.system_roles['base'])
        
        # 验证年龄段特定角色
        self.assertIn('age_specific', self.prompt_manager.system_roles)
        age_roles = self.prompt_manager.system_roles['age_specific']
        
        for age_group in ['0-6', '6-12', '12-18']:
            self.assertIn(age_group, age_roles)
            self.assertGreater(len(age_roles[age_group]), 0)
        
        # 验证意图特定角色
        self.assertIn('intent_specific', self.prompt_manager.system_roles)
        intent_roles = self.prompt_manager.system_roles['intent_specific']
        
        main_intents = ['nutrition_feeding', 'behavior_psychology', 'emergency_child']
        for intent in main_intents:
            self.assertIn(intent, intent_roles)
        
        # 验证安全指导原则
        self.assertIn('safety_guidelines', self.prompt_manager.system_roles)
        self.assertIn('专业医疗', self.prompt_manager.system_roles['safety_guidelines'])


if __name__ == '__main__':
    unittest.main()