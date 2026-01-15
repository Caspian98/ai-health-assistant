#!/usr/bin/env python3
"""
儿童健康意图识别模型评估脚本
"""
import sys
import os
import argparse
import json
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.intent_model_trainer import IntentModelTrainer
from app.services.child_health_intent_recognizer import ChildHealthIntentRecognizer


def main():
    parser = argparse.ArgumentParser(description='评估儿童健康意图识别模型')
    parser.add_argument('--model', type=str, default='models/child_health_intent_model.json',
                        help='模型文件路径')
    parser.add_argument('--test-data', type=str, default='app/data/child_health_training_dataset.json',
                        help='测试数据路径')
    parser.add_argument('--output', type=str, default='reports/evaluation_report.json',
                        help='评估结果输出路径')
    parser.add_argument('--interactive', action='store_true',
                        help='交互式测试模式')
    parser.add_argument('--sample-size', type=int, default=0,
                        help='测试样本数量限制 (0表示使用全部数据)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("儿童健康意图识别模型评估")
    print("=" * 60)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"模型路径: {args.model}")
    print(f"测试数据: {args.test_data}")
    print("-" * 60)
    
    # 创建识别器和训练器
    recognizer = ChildHealthIntentRecognizer()
    trainer = IntentModelTrainer(recognizer)
    
    try:
        # 加载模型（如果存在）
        if os.path.exists(args.model):
            print("加载训练好的模型...")
            trainer.load_model(args.model)
        else:
            print("未找到模型文件，使用默认模式...")
        
        if args.interactive:
            # 交互式测试模式
            print("\n进入交互式测试模式 (输入 'quit' 退出):")
            print("-" * 40)
            
            while True:
                try:
                    text = input("\n请输入测试文本: ").strip()
                    if text.lower() in ['quit', 'exit', '退出']:
                        break
                    
                    if not text:
                        continue
                    
                    # 进行意图识别
                    result = recognizer.recognize_intent(text)
                    
                    print(f"识别结果:")
                    print(f"  意图: {result['intent']} ({recognizer.get_intent_description(result['intent'])})")
                    print(f"  置信度: {result['confidence']:.4f}")
                    print(f"  匹配模式: {result['matches']}")
                    
                    if result['all_scores']:
                        print(f"  所有候选意图:")
                        for intent, score_info in result['all_scores'].items():
                            desc = recognizer.get_intent_description(intent)
                            print(f"    {desc}: {score_info['confidence']:.4f}")
                
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"处理输入时出错: {e}")
            
            print("\n退出交互式测试模式")
        
        else:
            # 批量评估模式
            print("加载测试数据...")
            test_data = trainer.load_training_data(args.test_data)
            
            if args.sample_size > 0 and len(test_data) > args.sample_size:
                import random
                test_data = random.sample(test_data, args.sample_size)
                print(f"随机选择 {args.sample_size} 个样本进行测试")
            
            print(f"测试数据大小: {len(test_data)}")
            
            # 执行评估
            print("开始评估...")
            evaluation_result = trainer.evaluate_model(test_data)
            
            # 显示结果
            print("\n评估结果:")
            print(f"总体准确率: {evaluation_result['overall_accuracy']:.4f}")
            print(f"平均置信度: {evaluation_result['average_confidence']:.4f}")
            print(f"测试样本数: {evaluation_result['total_samples']}")
            print(f"正确预测数: {evaluation_result['correct_predictions']}")
            
            print("\n各意图详细性能:")
            intent_stats = evaluation_result['intent_stats']
            print(f"{'意图':<15} {'准确率':<8} {'精确率':<8} {'召回率':<8} {'F1分数':<8} {'样本数':<6}")
            print("-" * 65)
            
            for intent, stats in intent_stats.items():
                intent_desc = recognizer.get_intent_description(intent)
                print(f"{intent_desc:<15} {stats['accuracy']:<8.4f} {stats['precision']:<8.4f} "
                      f"{stats['recall']:<8.4f} {stats['f1_score']:<8.4f} {stats['total']:<6}")
            
            # 显示混淆矩阵
            print("\n混淆矩阵 (实际 -> 预测):")
            confusion_matrix = evaluation_result['confusion_matrix']
            all_intents = set()
            for actual in confusion_matrix:
                all_intents.add(actual)
                for predicted in confusion_matrix[actual]:
                    all_intents.add(predicted)
            
            all_intents = sorted(list(all_intents))
            
            # 打印表头
            header = "实际\\预测"
            print(f"{header:<15}", end="")
            for intent in all_intents:
                desc = recognizer.get_intent_description(intent)[:8]
                print(f"{desc:<10}", end="")
            print()
            
            # 打印矩阵
            for actual in all_intents:
                actual_desc = recognizer.get_intent_description(actual)[:15]
                print(f"{actual_desc:<15}", end="")
                for predicted in all_intents:
                    count = confusion_matrix.get(actual, {}).get(predicted, 0)
                    print(f"{count:<10}", end="")
                print()
            
            # 找出表现最差的样本
            print("\n表现最差的样本 (置信度最低的错误预测):")
            error_samples = []
            for intent, stats in intent_stats.items():
                for pred in stats['predictions']:
                    if not pred['correct']:
                        error_samples.append({
                            'text': pred['text'],
                            'expected': intent,
                            'predicted': pred['predicted'],
                            'confidence': pred['confidence']
                        })
            
            # 按置信度排序，显示前10个
            error_samples.sort(key=lambda x: x['confidence'])
            for i, sample in enumerate(error_samples[:10]):
                expected_desc = recognizer.get_intent_description(sample['expected'])
                predicted_desc = recognizer.get_intent_description(sample['predicted'])
                print(f"{i+1:2}. 文本: {sample['text'][:50]}...")
                print(f"    期望: {expected_desc}, 预测: {predicted_desc}, 置信度: {sample['confidence']:.4f}")
            
            # 保存评估结果
            print(f"\n保存评估结果到: {args.output}")
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(evaluation_result, f, ensure_ascii=False, indent=2)
        
        print(f"\n评估完成!")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        print(f"\n评估过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()