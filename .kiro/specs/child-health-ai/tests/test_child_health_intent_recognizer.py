"""
儿童健康意图识别器测试
"""
import unittest
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.child_health_intent_recognizer import ChildHealthIntentRecognizer
from app.data.child_health_training_data import ChildHealthTrainingDataGenerator


class TestChildHealthIntentRecognizer(unittest.TestCase):
    """儿童健康意图识别器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.recognizer = ChildHealthIntentRecognizer()
        self.generator = ChildHealthTrainingDataGenerator()
    
    def test_intent_recognition_growth_development(self):
        """测试生长发育意图识别"""
        test_cases = [
            "我家宝宝8个月了，还不会坐，是不是发育迟缓？",
            "孩子身高比同龄人矮，需要补充什么营养吗？",
            "宝宝什么时候开始出牙是正常的？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'growth_development')
            self.assertEqual(result['intent_code'], 1001)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_nutrition_feeding(self):
        """测试营养喂养意图识别"""
        test_cases = [
            "6个月宝宝可以添加什么辅食？",
            "孩子挑食不爱吃蔬菜怎么办？",
            "宝宝对牛奶过敏，可以喝什么？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'nutrition_feeding')
            self.assertEqual(result['intent_code'], 1002)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_behavior_psychology(self):
        """测试行为心理意图识别"""
        test_cases = [
            "孩子总是发脾气哭闹怎么办？",
            "3岁孩子很内向不爱说话，正常吗？",
            "孩子注意力不集中，是多动症吗？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'behavior_psychology')
            self.assertEqual(result['intent_code'], 1003)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_safety_prevention(self):
        """测试安全预防意图识别"""
        test_cases = [
            "宝宝需要打哪些疫苗？",
            "孩子误食了清洁剂怎么办？",
            "如何预防孩子溺水？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'safety_prevention')
            self.assertEqual(result['intent_code'], 1004)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_learning_education(self):
        """测试学习教育意图识别"""
        test_cases = [
            "孩子不爱学习怎么办？",
            "如何培养孩子的阅读兴趣？",
            "孩子数学成绩不好，怎么提高？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'learning_education')
            self.assertEqual(result['intent_code'], 1005)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_sleep_habits(self):
        """测试睡眠习惯意图识别"""
        test_cases = [
            "宝宝晚上不睡觉怎么办？",
            "孩子总是做噩梦，怎么缓解？",
            "怎么建立良好的睡眠习惯？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'sleep_habits')
            self.assertEqual(result['intent_code'], 1006)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_social_skills(self):
        """测试社交技能意图识别"""
        test_cases = [
            "孩子不会分享玩具怎么办？",
            "怎么教孩子与人交往？",
            "孩子在学校没有朋友，怎么帮助他？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'social_skills')
            self.assertEqual(result['intent_code'], 1007)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_puberty_changes(self):
        """测试青春期变化意图识别"""
        test_cases = [
            "孩子进入青春期很叛逆怎么办？",
            "如何与青春期的孩子沟通？",
            "女儿来月经了，需要注意什么？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'puberty_changes')
            self.assertEqual(result['intent_code'], 1008)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_parent_guidance(self):
        """测试家长指导意图识别"""
        test_cases = [
            "怎么建立良好的亲子关系？",
            "孩子犯错了应该怎么教育？",
            "如何平衡工作和陪伴孩子？"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'parent_guidance')
            self.assertEqual(result['intent_code'], 1009)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_intent_recognition_emergency_child(self):
        """测试儿童紧急情况意图识别"""
        test_cases = [
            "孩子发高烧39度怎么办？",
            "宝宝呼吸困难，很急！",
            "孩子摔倒头部出血了！"
        ]
        
        for text in test_cases:
            result = self.recognizer.recognize_intent(text)
            self.assertEqual(result['intent'], 'emergency_child')
            self.assertEqual(result['intent_code'], 1010)
            self.assertGreater(result['confidence'], 0.0)
    
    def test_context_adjustment(self):
        """测试上下文调整功能"""
        text = "孩子不爱吃饭怎么办？"
        
        # 测试不同年龄段的上下文调整
        context_0_6 = {'age_group': '0-6', 'age_months': 24}
        result_0_6 = self.recognizer.recognize_intent(text, context_0_6)
        
        context_6_12 = {'age_group': '6-12', 'age_months': 96}
        result_6_12 = self.recognizer.recognize_intent(text, context_6_12)
        
        # 0-6岁应该更倾向于营养喂养意图
        # 6-12岁可能更倾向于行为心理意图
        self.assertIsNotNone(result_0_6)
        self.assertIsNotNone(result_6_12)
    
    def test_emergency_intent_detection(self):
        """测试紧急意图检测"""
        emergency_texts = [
            "孩子发高烧39度怎么办？",
            "宝宝呼吸困难，很急！",
            "孩子过敏反应很严重！"
        ]
        
        for text in emergency_texts:
            result = self.recognizer.recognize_intent(text)
            self.assertTrue(self.recognizer.is_emergency_intent(result['intent']))
    
    def test_get_intent_name(self):
        """测试根据编码获取意图名称"""
        test_cases = [
            (1001, 'growth_development'),
            (1002, 'nutrition_feeding'),
            (1003, 'behavior_psychology'),
            (1010, 'emergency_child'),
            (9999, 'unknown')  # 不存在的编码
        ]
        
        for code, expected_name in test_cases:
            result = self.recognizer.get_intent_name(code)
            self.assertEqual(result, expected_name)
    
    def test_get_intent_description(self):
        """测试获取意图中文描述"""
        test_cases = [
            ('growth_development', '生长发育咨询'),
            ('nutrition_feeding', '营养喂养'),
            ('emergency_child', '儿童紧急情况'),
            ('unknown', '未知意图')
        ]
        
        for intent_name, expected_desc in test_cases:
            result = self.recognizer.get_intent_description(intent_name)
            self.assertEqual(result, expected_desc)
    
    def test_age_appropriate_intents(self):
        """测试年龄段适合的意图"""
        # 测试0-6岁适合的意图
        intents_0_6 = self.recognizer.get_age_appropriate_intents('0-6')
        self.assertIn('nutrition_feeding', intents_0_6)
        self.assertIn('growth_development', intents_0_6)
        self.assertIn('safety_prevention', intents_0_6)
        
        # 测试6-12岁适合的意图
        intents_6_12 = self.recognizer.get_age_appropriate_intents('6-12')
        self.assertIn('learning_education', intents_6_12)
        self.assertIn('social_skills', intents_6_12)
        
        # 测试12-18岁适合的意图
        intents_12_18 = self.recognizer.get_age_appropriate_intents('12-18')
        self.assertIn('puberty_changes', intents_12_18)
    
    def test_preprocess_text(self):
        """测试文本预处理"""
        test_cases = [
            ("我家宝宝8个月了！！！", "我家宝宝8个月了"),
            ("孩子   身高   比同龄人矮", "孩子 身高 比同龄人矮"),
            ("宝宝@#$%^&*()什么时候出牙？", "宝宝什么时候出牙？")
        ]
        
        for input_text, expected in test_cases:
            result = self.recognizer.preprocess_text(input_text)
            self.assertEqual(result, expected)
    
    def test_extract_keywords(self):
        """测试关键词提取"""
        text = "我家宝宝8个月了，还不会坐，是不是发育迟缓？"
        keywords = self.recognizer.extract_keywords(text)
        
        self.assertIsInstance(keywords, list)
        self.assertGreater(len(keywords), 0)
        # 应该包含一些关键词
        keyword_text = ' '.join(keywords)
        self.assertIn('宝宝', keyword_text)
    
    def test_calculate_confidence(self):
        """测试置信度计算"""
        # 测试不同匹配情况的置信度
        confidence_1 = self.recognizer.calculate_confidence(['match1'], 4)
        confidence_2 = self.recognizer.calculate_confidence(['match1', 'match2'], 4)
        confidence_3 = self.recognizer.calculate_confidence(['match1', 'match2', 'match3', 'match4'], 4)
        confidence_4 = self.recognizer.calculate_confidence(['match1', 'match2', 'match3', 'match4', 'match5'], 4)
        
        self.assertEqual(confidence_1, 0.25)
        self.assertEqual(confidence_2, 0.5)
        self.assertEqual(confidence_3, 1.0)
        self.assertEqual(confidence_4, 1.0)  # 不应该超过1.0
    
    def test_unknown_intent(self):
        """测试未知意图处理"""
        # 测试完全不相关的文本
        unrelated_texts = [
            "今天天气真好",
            "我想买一台电脑",
            "股票市场怎么样？"
        ]
        
        for text in unrelated_texts:
            result = self.recognizer.recognize_intent(text)
            # 可能识别为unknown或者置信度很低
            self.assertTrue(
                result['intent'] == 'unknown' or result['confidence'] < 0.3
            )
    
    def test_training_dataset_creation(self):
        """测试训练数据集创建"""
        dataset = self.recognizer.create_training_dataset()
        
        self.assertIsInstance(dataset, list)
        self.assertGreater(len(dataset), 0)
        
        # 检查数据格式
        for item in dataset:
            self.assertIn('text', item)
            self.assertIn('intent', item)
            self.assertIn('intent_code', item)
            self.assertIsInstance(item['text'], str)
            self.assertIsInstance(item['intent'], str)
            self.assertIsInstance(item['intent_code'], int)
    
    def test_evaluate_accuracy(self):
        """测试准确性评估"""
        # 创建测试数据
        test_data = [
            {'text': '孩子发高烧39度怎么办？', 'intent': 'emergency_child'},
            {'text': '宝宝不爱吃饭怎么办？', 'intent': 'nutrition_feeding'},
            {'text': '孩子不爱学习怎么办？', 'intent': 'learning_education'}
        ]
        
        result = self.recognizer.evaluate_accuracy(test_data)
        
        self.assertIn('accuracy', result)
        self.assertIn('total', result)
        self.assertIn('correct', result)
        self.assertIn('intent_stats', result)
        
        self.assertEqual(result['total'], 3)
        self.assertGreaterEqual(result['accuracy'], 0.0)
        self.assertLessEqual(result['accuracy'], 1.0)


if __name__ == '__main__':
    unittest.main()