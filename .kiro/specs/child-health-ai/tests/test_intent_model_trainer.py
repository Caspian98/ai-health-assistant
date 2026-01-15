"""
意图模型训练器测试
"""
import unittest
import sys
import os
import tempfile
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.intent_model_trainer import IntentModelTrainer
from app.services.child_health_intent_recognizer import ChildHealthIntentRecognizer


class TestIntentModelTrainer(unittest.TestCase):
    """意图模型训练器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.recognizer = ChildHealthIntentRecognizer()
        self.trainer = IntentModelTrainer(self.recognizer)
        
        # 创建测试数据
        self.test_dataset = [
            {'text': '孩子发高烧39度怎么办？', 'intent': 'emergency_child', 'intent_code': 1010},
            {'text': '宝宝不爱吃饭怎么办？', 'intent': 'nutrition_feeding', 'intent_code': 1002},
            {'text': '孩子不爱学习怎么办？', 'intent': 'learning_education', 'intent_code': 1005},
            {'text': '宝宝晚上不睡觉怎么办？', 'intent': 'sleep_habits', 'intent_code': 1006},
            {'text': '孩子总是发脾气哭闹怎么办？', 'intent': 'behavior_psychology', 'intent_code': 1003},
            {'text': '宝宝需要打哪些疫苗？', 'intent': 'safety_prevention', 'intent_code': 1004},
            {'text': '孩子不会分享玩具怎么办？', 'intent': 'social_skills', 'intent_code': 1007},
            {'text': '孩子进入青春期很叛逆怎么办？', 'intent': 'puberty_changes', 'intent_code': 1008},
            {'text': '怎么建立良好的亲子关系？', 'intent': 'parent_guidance', 'intent_code': 1009},
            {'text': '孩子身高比同龄人矮怎么办？', 'intent': 'growth_development', 'intent_code': 1001}
        ]
    
    def test_load_training_data(self):
        """测试加载训练数据"""
        # 测试生成默认数据
        data = self.trainer.load_training_data()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        
        # 检查数据格式
        for item in data:
            self.assertIn('text', item)
            self.assertIn('intent', item)
            self.assertIn('intent_code', item)
    
    def test_split_dataset(self):
        """测试数据集分割"""
        train_data, test_data = self.trainer.split_dataset(self.test_dataset, 0.7)
        
        # 检查分割比例
        total_size = len(self.test_dataset)
        expected_train_size = int(total_size * 0.7)
        
        self.assertGreaterEqual(len(train_data), expected_train_size - 2)  # 允许一些误差
        self.assertGreater(len(test_data), 0)
        self.assertEqual(len(train_data) + len(test_data), total_size)
        
        # 检查数据不重复
        train_texts = {item['text'] for item in train_data}
        test_texts = {item['text'] for item in test_data}
        self.assertEqual(len(train_texts.intersection(test_texts)), 0)
    
    def test_evaluate_model(self):
        """测试模型评估"""
        evaluation = self.trainer.evaluate_model(self.test_dataset)
        
        # 检查评估结果结构
        self.assertIn('overall_accuracy', evaluation)
        self.assertIn('average_confidence', evaluation)
        self.assertIn('total_samples', evaluation)
        self.assertIn('correct_predictions', evaluation)
        self.assertIn('intent_stats', evaluation)
        self.assertIn('confusion_matrix', evaluation)
        
        # 检查数值范围
        self.assertGreaterEqual(evaluation['overall_accuracy'], 0.0)
        self.assertLessEqual(evaluation['overall_accuracy'], 1.0)
        self.assertGreaterEqual(evaluation['average_confidence'], 0.0)
        self.assertLessEqual(evaluation['average_confidence'], 1.0)
        self.assertEqual(evaluation['total_samples'], len(self.test_dataset))
        
        # 检查意图统计
        intent_stats = evaluation['intent_stats']
        for intent, stats in intent_stats.items():
            self.assertIn('accuracy', stats)
            self.assertIn('precision', stats)
            self.assertIn('recall', stats)
            self.assertIn('f1_score', stats)
            self.assertIn('total', stats)
            self.assertIn('correct', stats)
            
            # 检查数值范围
            self.assertGreaterEqual(stats['accuracy'], 0.0)
            self.assertLessEqual(stats['accuracy'], 1.0)
            self.assertGreaterEqual(stats['precision'], 0.0)
            self.assertLessEqual(stats['precision'], 1.0)
            self.assertGreaterEqual(stats['recall'], 0.0)
            self.assertLessEqual(stats['recall'], 1.0)
            self.assertGreaterEqual(stats['f1_score'], 0.0)
            self.assertLessEqual(stats['f1_score'], 1.0)
    
    def test_analyze_keywords(self):
        """测试关键词分析"""
        keywords = self.trainer._analyze_keywords(self.test_dataset)
        
        self.assertIsInstance(keywords, dict)
        
        # 检查是否包含预期的意图
        expected_intents = {'emergency_child', 'nutrition_feeding', 'learning_education'}
        for intent in expected_intents:
            if intent in keywords:
                self.assertGreater(len(keywords[intent]), 0)
    
    def test_generate_candidate_patterns(self):
        """测试候选模式生成"""
        keywords = self.trainer._analyze_keywords(self.test_dataset)
        candidates = self.trainer._generate_candidate_patterns(keywords)
        
        self.assertIsInstance(candidates, list)
        self.assertGreater(len(candidates), 0)
        
        # 检查候选模式结构
        for patterns in candidates:
            self.assertIsInstance(patterns, dict)
            for intent, pattern_list in patterns.items():
                self.assertIsInstance(pattern_list, list)
    
    def test_optimize_patterns(self):
        """测试模式优化"""
        # 使用较小的数据集进行快速测试
        small_dataset = self.test_dataset[:6]
        train_data, test_data = self.trainer.split_dataset(small_dataset, 0.5)
        
        if len(train_data) > 0 and len(test_data) > 0:
            result = self.trainer.optimize_patterns(train_data, test_data)
            
            self.assertIn('best_accuracy', result)
            self.assertIn('best_patterns', result)
            self.assertIn('optimization_history', result)
            
            self.assertGreaterEqual(result['best_accuracy'], 0.0)
            self.assertLessEqual(result['best_accuracy'], 1.0)
            self.assertIsInstance(result['best_patterns'], dict)
            self.assertIsInstance(result['optimization_history'], list)
    
    def test_save_and_load_model(self):
        """测试模型保存和加载"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            # 设置一些训练历史
            self.trainer.best_accuracy = 0.85
            self.trainer.training_history = [{'test': 'data'}]
            
            # 保存模型
            self.trainer.save_model(temp_path)
            self.assertTrue(os.path.exists(temp_path))
            
            # 创建新的训练器并加载模型
            new_trainer = IntentModelTrainer()
            new_trainer.load_model(temp_path)
            
            # 验证加载的数据
            self.assertEqual(new_trainer.best_accuracy, 0.85)
            self.assertEqual(len(new_trainer.training_history), 1)
            self.assertEqual(new_trainer.training_history[0]['test'], 'data')
            
        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_train_and_evaluate(self):
        """测试完整训练评估流程"""
        # 创建临时数据文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                'metadata': {'total_samples': len(self.test_dataset)},
                'data': self.test_dataset
            }, f, ensure_ascii=False)
            temp_data_path = f.name
        
        try:
            # 执行训练评估
            result = self.trainer.train_and_evaluate(temp_data_path, 0.6)
            
            # 检查结果结构
            self.assertIn('baseline_accuracy', result)
            self.assertIn('final_accuracy', result)
            self.assertIn('improvement', result)
            self.assertIn('dataset_size', result)
            self.assertIn('train_size', result)
            self.assertIn('test_size', result)
            
            # 检查数值
            self.assertGreaterEqual(result['baseline_accuracy'], 0.0)
            self.assertLessEqual(result['baseline_accuracy'], 1.0)
            self.assertGreaterEqual(result['final_accuracy'], 0.0)
            self.assertLessEqual(result['final_accuracy'], 1.0)
            self.assertEqual(result['dataset_size'], len(self.test_dataset))
            
        finally:
            # 清理临时文件
            if os.path.exists(temp_data_path):
                os.unlink(temp_data_path)
    
    def test_generate_training_report(self):
        """测试训练报告生成"""
        # 添加一些训练历史
        self.trainer.training_history = [{
            'timestamp': '2023-01-01T00:00:00',
            'dataset_size': 100,
            'train_size': 80,
            'test_size': 20,
            'baseline_accuracy': 0.7,
            'final_accuracy': 0.8,
            'improvement': 0.1,
            'final_evaluation': {
                'intent_stats': {
                    'test_intent': {
                        'accuracy': 0.8,
                        'precision': 0.75,
                        'recall': 0.85,
                        'f1_score': 0.8,
                        'total': 10
                    }
                }
            }
        }]
        
        report = self.trainer.generate_training_report()
        
        self.assertIsInstance(report, str)
        self.assertIn('训练报告', report)
        self.assertIn('训练时间', report)
        self.assertIn('基线准确率', report)
        self.assertIn('最终准确率', report)
    
    def test_cross_validate(self):
        """测试交叉验证"""
        # 使用较小的数据集和较少的折数进行快速测试
        if len(self.test_dataset) >= 4:  # 确保有足够的数据进行交叉验证
            result = self.trainer.cross_validate(self.test_dataset, k_folds=2)
            
            self.assertIn('mean_accuracy', result)
            self.assertIn('std_accuracy', result)
            self.assertIn('fold_results', result)
            self.assertIn('k_folds', result)
            
            self.assertGreaterEqual(result['mean_accuracy'], 0.0)
            self.assertLessEqual(result['mean_accuracy'], 1.0)
            self.assertGreaterEqual(result['std_accuracy'], 0.0)
            self.assertEqual(result['k_folds'], 2)
            self.assertEqual(len(result['fold_results']), 2)
    
    def test_precision_recall_f1_calculations(self):
        """测试精确率、召回率、F1分数计算"""
        # 创建简单的混淆矩阵进行测试
        confusion_matrix = {
            'intent_a': {'intent_a': 8, 'intent_b': 2},
            'intent_b': {'intent_a': 1, 'intent_b': 9}
        }
        
        # 测试精确率计算
        precision_a = self.trainer._calculate_precision(confusion_matrix, 'intent_a')
        self.assertAlmostEqual(precision_a, 8/9, places=4)  # 8/(8+1)
        
        # 测试召回率计算
        recall_a = self.trainer._calculate_recall(confusion_matrix, 'intent_a')
        self.assertAlmostEqual(recall_a, 8/10, places=4)  # 8/(8+2)
        
        # 测试F1分数计算
        f1_score = self.trainer._calculate_f1_score(precision_a, recall_a)
        expected_f1 = 2 * (precision_a * recall_a) / (precision_a + recall_a)
        self.assertAlmostEqual(f1_score, expected_f1, places=4)
    
    def test_empty_dataset_handling(self):
        """测试空数据集处理"""
        empty_evaluation = self.trainer.evaluate_model([])
        
        self.assertEqual(empty_evaluation['total_samples'], 0)
        self.assertEqual(empty_evaluation['correct_predictions'], 0)
        self.assertEqual(empty_evaluation['overall_accuracy'], 0.0)
    
    def test_single_intent_dataset(self):
        """测试单一意图数据集"""
        single_intent_data = [
            {'text': '孩子发高烧39度怎么办？', 'intent': 'emergency_child', 'intent_code': 1010},
            {'text': '宝宝呼吸困难，很急！', 'intent': 'emergency_child', 'intent_code': 1010}
        ]
        
        evaluation = self.trainer.evaluate_model(single_intent_data)
        
        self.assertEqual(evaluation['total_samples'], 2)
        self.assertIn('emergency_child', evaluation['intent_stats'])


if __name__ == '__main__':
    unittest.main()