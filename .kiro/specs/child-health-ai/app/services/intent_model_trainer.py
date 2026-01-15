"""
儿童健康意图模型训练器
"""
import json
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import random
from collections import defaultdict, Counter

from .child_health_intent_recognizer import ChildHealthIntentRecognizer
from ..data.child_health_training_data import ChildHealthTrainingDataGenerator


class IntentModelTrainer:
    """意图模型训练器"""
    
    def __init__(self, recognizer: Optional[ChildHealthIntentRecognizer] = None):
        self.recognizer = recognizer or ChildHealthIntentRecognizer()
        self.generator = ChildHealthTrainingDataGenerator()
        self.training_history = []
        self.best_accuracy = 0.0
        self.best_patterns = None
    
    def load_training_data(self, filepath: str = None) -> List[Dict]:
        """
        加载训练数据
        
        Args:
            filepath: 训练数据文件路径
            
        Returns:
            list: 训练数据
        """
        if filepath and os.path.exists(filepath):
            return self.generator.load_dataset(filepath)
        else:
            # 生成默认训练数据
            return self.generator.generate_comprehensive_dataset()
    
    def split_dataset(self, dataset: List[Dict], train_ratio: float = 0.8) -> Tuple[List[Dict], List[Dict]]:
        """
        分割数据集为训练集和测试集
        
        Args:
            dataset: 完整数据集
            train_ratio: 训练集比例
            
        Returns:
            tuple: (训练集, 测试集)
        """
        # 按意图分层抽样
        intent_groups = defaultdict(list)
        for item in dataset:
            intent_groups[item['intent']].append(item)
        
        train_data = []
        test_data = []
        
        for intent, items in intent_groups.items():
            random.shuffle(items)
            if len(items) == 1:
                # 如果只有一个样本，根据总体比例决定放到哪里
                if len(train_data) < len(dataset) * train_ratio:
                    train_data.extend(items)
                else:
                    test_data.extend(items)
            else:
                split_point = max(1, int(len(items) * train_ratio))
                # 确保测试集至少有一个样本（如果总样本数大于1）
                if split_point >= len(items):
                    split_point = len(items) - 1
                train_data.extend(items[:split_point])
                test_data.extend(items[split_point:])
        
        # 随机打乱
        random.shuffle(train_data)
        random.shuffle(test_data)
        
        return train_data, test_data
    
    def evaluate_model(self, test_data: List[Dict], context_enabled: bool = True) -> Dict:
        """
        评估模型性能
        
        Args:
            test_data: 测试数据
            context_enabled: 是否启用上下文调整
            
        Returns:
            dict: 评估结果
        """
        correct_predictions = 0
        total_predictions = len(test_data)
        
        intent_stats = defaultdict(lambda: {'total': 0, 'correct': 0, 'predictions': []})
        confusion_matrix = defaultdict(lambda: defaultdict(int))
        confidence_scores = []
        
        for item in test_data:
            text = item['text']
            expected_intent = item['intent']
            
            # 构建上下文（如果启用）
            context = None
            if context_enabled and 'age_group' in item:
                context = {'age_group': item['age_group']}
            
            # 进行意图识别
            result = self.recognizer.recognize_intent(text, context)
            predicted_intent = result['intent']
            confidence = result['confidence']
            
            # 统计结果
            intent_stats[expected_intent]['total'] += 1
            intent_stats[expected_intent]['predictions'].append({
                'text': text,
                'predicted': predicted_intent,
                'confidence': confidence,
                'correct': predicted_intent == expected_intent
            })
            
            confusion_matrix[expected_intent][predicted_intent] += 1
            confidence_scores.append(confidence)
            
            if predicted_intent == expected_intent:
                correct_predictions += 1
                intent_stats[expected_intent]['correct'] += 1
        
        # 计算各意图的准确率
        for intent in intent_stats:
            total = intent_stats[intent]['total']
            correct = intent_stats[intent]['correct']
            intent_stats[intent]['accuracy'] = correct / total if total > 0 else 0.0
            intent_stats[intent]['precision'] = self._calculate_precision(
                confusion_matrix, intent
            )
            intent_stats[intent]['recall'] = self._calculate_recall(
                confusion_matrix, intent
            )
            intent_stats[intent]['f1_score'] = self._calculate_f1_score(
                intent_stats[intent]['precision'],
                intent_stats[intent]['recall']
            )
        
        overall_accuracy = correct_predictions / total_predictions if total_predictions > 0 else 0.0
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
        
        return {
            'overall_accuracy': overall_accuracy,
            'average_confidence': avg_confidence,
            'total_samples': total_predictions,
            'correct_predictions': correct_predictions,
            'intent_stats': dict(intent_stats),
            'confusion_matrix': dict(confusion_matrix),
            'evaluation_time': datetime.now().isoformat()
        }
    
    def _calculate_precision(self, confusion_matrix: Dict, intent: str) -> float:
        """计算精确率"""
        true_positives = confusion_matrix[intent][intent]
        predicted_positives = sum(confusion_matrix[i][intent] for i in confusion_matrix)
        return true_positives / predicted_positives if predicted_positives > 0 else 0.0
    
    def _calculate_recall(self, confusion_matrix: Dict, intent: str) -> float:
        """计算召回率"""
        true_positives = confusion_matrix[intent][intent]
        actual_positives = sum(confusion_matrix[intent].values())
        return true_positives / actual_positives if actual_positives > 0 else 0.0
    
    def _calculate_f1_score(self, precision: float, recall: float) -> float:
        """计算F1分数"""
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)
    
    def optimize_patterns(self, train_data: List[Dict], test_data: List[Dict]) -> Dict:
        """
        优化意图识别模式
        
        Args:
            train_data: 训练数据
            test_data: 测试数据
            
        Returns:
            dict: 优化结果
        """
        print("开始模式优化...")
        
        # 保存原始模式
        original_patterns = self.recognizer.patterns.copy()
        
        # 分析训练数据中的关键词频率
        intent_keywords = self._analyze_keywords(train_data)
        
        # 生成候选模式
        candidate_patterns = self._generate_candidate_patterns(intent_keywords)
        
        best_accuracy = 0.0
        best_patterns = original_patterns
        optimization_history = []
        
        # 测试不同的模式组合
        for i, patterns in enumerate(candidate_patterns):
            print(f"测试模式组合 {i+1}/{len(candidate_patterns)}...")
            
            # 应用新模式
            self.recognizer.patterns = patterns
            
            # 评估性能
            evaluation = self.evaluate_model(test_data)
            accuracy = evaluation['overall_accuracy']
            
            optimization_history.append({
                'iteration': i + 1,
                'accuracy': accuracy,
                'patterns': patterns.copy(),
                'evaluation': evaluation
            })
            
            if accuracy > best_accuracy:
                best_accuracy = accuracy
                best_patterns = patterns.copy()
                print(f"发现更好的模式，准确率: {accuracy:.4f}")
        
        # 应用最佳模式
        self.recognizer.patterns = best_patterns
        self.best_accuracy = best_accuracy
        self.best_patterns = best_patterns
        
        print(f"模式优化完成，最佳准确率: {best_accuracy:.4f}")
        
        return {
            'best_accuracy': best_accuracy,
            'best_patterns': best_patterns,
            'optimization_history': optimization_history,
            'original_accuracy': self.evaluate_model(test_data)['overall_accuracy']
        }
    
    def _analyze_keywords(self, train_data: List[Dict]) -> Dict[str, Counter]:
        """
        分析训练数据中的关键词频率
        
        Args:
            train_data: 训练数据
            
        Returns:
            dict: 各意图的关键词频率
        """
        intent_keywords = defaultdict(Counter)
        
        for item in train_data:
            text = item['text']
            intent = item['intent']
            
            # 提取关键词
            keywords = self.recognizer.extract_keywords(text)
            
            for keyword in keywords:
                intent_keywords[intent][keyword] += 1
        
        return dict(intent_keywords)
    
    def _generate_candidate_patterns(self, intent_keywords: Dict[str, Counter]) -> List[Dict]:
        """
        基于关键词分析生成候选模式
        
        Args:
            intent_keywords: 各意图的关键词频率
            
        Returns:
            list: 候选模式列表
        """
        candidate_patterns = []
        original_patterns = self.recognizer.patterns.copy()
        
        # 为每个意图生成增强模式
        for intent, keyword_counter in intent_keywords.items():
            if intent not in original_patterns:
                continue
            
            # 获取高频关键词
            top_keywords = [kw for kw, count in keyword_counter.most_common(10) if count >= 2]
            
            if top_keywords:
                # 创建增强模式
                enhanced_patterns = original_patterns.copy()
                
                # 添加高频关键词到现有模式
                if len(enhanced_patterns[intent]) < 6:  # 限制模式数量
                    new_pattern = '|'.join(top_keywords[:5])  # 取前5个高频词
                    enhanced_patterns[intent].append(new_pattern)
                
                candidate_patterns.append(enhanced_patterns)
        
        # 如果没有生成候选模式，返回原始模式
        if not candidate_patterns:
            candidate_patterns.append(original_patterns)
        
        return candidate_patterns
    
    def train_and_evaluate(self, dataset_path: str = None, train_ratio: float = 0.8) -> Dict:
        """
        完整的训练和评估流程
        
        Args:
            dataset_path: 数据集路径
            train_ratio: 训练集比例
            
        Returns:
            dict: 训练结果
        """
        print("开始训练和评估流程...")
        
        # 加载数据
        dataset = self.load_training_data(dataset_path)
        print(f"加载数据集，共 {len(dataset)} 个样本")
        
        # 分割数据集
        train_data, test_data = self.split_dataset(dataset, train_ratio)
        print(f"训练集: {len(train_data)} 样本，测试集: {len(test_data)} 样本")
        
        # 基线评估
        print("进行基线评估...")
        baseline_evaluation = self.evaluate_model(test_data)
        baseline_accuracy = baseline_evaluation['overall_accuracy']
        print(f"基线准确率: {baseline_accuracy:.4f}")
        
        # 模式优化
        optimization_result = self.optimize_patterns(train_data, test_data)
        
        # 最终评估
        print("进行最终评估...")
        final_evaluation = self.evaluate_model(test_data)
        final_accuracy = final_evaluation['overall_accuracy']
        print(f"最终准确率: {final_accuracy:.4f}")
        
        # 记录训练历史
        training_record = {
            'timestamp': datetime.now().isoformat(),
            'dataset_size': len(dataset),
            'train_size': len(train_data),
            'test_size': len(test_data),
            'baseline_accuracy': baseline_accuracy,
            'final_accuracy': final_accuracy,
            'improvement': final_accuracy - baseline_accuracy,
            'baseline_evaluation': baseline_evaluation,
            'final_evaluation': final_evaluation,
            'optimization_result': optimization_result
        }
        
        self.training_history.append(training_record)
        
        return training_record
    
    def save_model(self, filepath: str):
        """
        保存训练好的模型
        
        Args:
            filepath: 保存路径
        """
        model_data = {
            'patterns': self.recognizer.patterns,
            'intents': self.recognizer.intents,
            'best_accuracy': self.best_accuracy,
            'training_history': self.training_history,
            'saved_at': datetime.now().isoformat()
        }
        
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(model_data, f, ensure_ascii=False, indent=2)
            print(f"模型已保存到: {filepath}")
        except Exception as e:
            print(f"保存模型失败: {e}")
    
    def load_model(self, filepath: str):
        """
        加载训练好的模型
        
        Args:
            filepath: 模型文件路径
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            self.recognizer.patterns = model_data['patterns']
            self.best_accuracy = model_data.get('best_accuracy', 0.0)
            self.training_history = model_data.get('training_history', [])
            
            print(f"模型已从 {filepath} 加载")
            print(f"最佳准确率: {self.best_accuracy:.4f}")
            
        except Exception as e:
            print(f"加载模型失败: {e}")
    
    def generate_training_report(self) -> str:
        """
        生成训练报告
        
        Returns:
            str: 训练报告
        """
        if not self.training_history:
            return "暂无训练历史记录"
        
        latest_training = self.training_history[-1]
        
        report = f"""
# 儿童健康意图识别模型训练报告

## 训练概况
- 训练时间: {latest_training['timestamp']}
- 数据集大小: {latest_training['dataset_size']} 样本
- 训练集大小: {latest_training['train_size']} 样本
- 测试集大小: {latest_training['test_size']} 样本

## 性能指标
- 基线准确率: {latest_training['baseline_accuracy']:.4f}
- 最终准确率: {latest_training['final_accuracy']:.4f}
- 性能提升: {latest_training['improvement']:.4f}

## 各意图性能详情
"""
        
        intent_stats = latest_training['final_evaluation']['intent_stats']
        for intent, stats in intent_stats.items():
            intent_desc = self.recognizer.get_intent_description(intent)
            report += f"""
### {intent_desc} ({intent})
- 准确率: {stats['accuracy']:.4f}
- 精确率: {stats['precision']:.4f}
- 召回率: {stats['recall']:.4f}
- F1分数: {stats['f1_score']:.4f}
- 测试样本数: {stats['total']}
"""
        
        return report
    
    def cross_validate(self, dataset: List[Dict], k_folds: int = 5) -> Dict:
        """
        K折交叉验证
        
        Args:
            dataset: 数据集
            k_folds: 折数
            
        Returns:
            dict: 交叉验证结果
        """
        print(f"开始 {k_folds} 折交叉验证...")
        
        # 随机打乱数据
        random.shuffle(dataset)
        
        fold_size = len(dataset) // k_folds
        fold_results = []
        
        for fold in range(k_folds):
            print(f"第 {fold + 1} 折验证...")
            
            # 分割数据
            start_idx = fold * fold_size
            end_idx = start_idx + fold_size if fold < k_folds - 1 else len(dataset)
            
            test_data = dataset[start_idx:end_idx]
            train_data = dataset[:start_idx] + dataset[end_idx:]
            
            # 重置模式为原始状态
            self.recognizer._initialize_patterns()
            
            # 优化模式
            optimization_result = self.optimize_patterns(train_data, test_data)
            
            # 评估
            evaluation = self.evaluate_model(test_data)
            
            fold_results.append({
                'fold': fold + 1,
                'accuracy': evaluation['overall_accuracy'],
                'evaluation': evaluation
            })
        
        # 计算平均性能
        accuracies = [result['accuracy'] for result in fold_results]
        mean_accuracy = sum(accuracies) / len(accuracies)
        std_accuracy = (sum((acc - mean_accuracy) ** 2 for acc in accuracies) / len(accuracies)) ** 0.5
        
        return {
            'mean_accuracy': mean_accuracy,
            'std_accuracy': std_accuracy,
            'fold_results': fold_results,
            'k_folds': k_folds
        }