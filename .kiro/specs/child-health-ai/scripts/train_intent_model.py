#!/usr/bin/env python3
"""
儿童健康意图识别模型训练脚本
"""
import sys
import os
import argparse
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.services.intent_model_trainer import IntentModelTrainer
from app.services.child_health_intent_recognizer import ChildHealthIntentRecognizer


def main():
    parser = argparse.ArgumentParser(description='训练儿童健康意图识别模型')
    parser.add_argument('--dataset', type=str, default='app/data/child_health_training_dataset.json',
                        help='训练数据集路径')
    parser.add_argument('--output', type=str, default='models/child_health_intent_model.json',
                        help='模型输出路径')
    parser.add_argument('--train-ratio', type=float, default=0.8,
                        help='训练集比例 (默认: 0.8)')
    parser.add_argument('--cross-validate', action='store_true',
                        help='执行交叉验证')
    parser.add_argument('--k-folds', type=int, default=5,
                        help='交叉验证折数 (默认: 5)')
    parser.add_argument('--report', type=str, default='reports/training_report.md',
                        help='训练报告输出路径')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("儿童健康意图识别模型训练")
    print("=" * 60)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"数据集路径: {args.dataset}")
    print(f"模型输出路径: {args.output}")
    print(f"训练集比例: {args.train_ratio}")
    print("-" * 60)
    
    # 创建训练器
    recognizer = ChildHealthIntentRecognizer()
    trainer = IntentModelTrainer(recognizer)
    
    try:
        if args.cross_validate:
            # 执行交叉验证
            print("执行交叉验证模式...")
            dataset = trainer.load_training_data(args.dataset)
            cv_results = trainer.cross_validate(dataset, args.k_folds)
            
            print("\n交叉验证结果:")
            print(f"平均准确率: {cv_results['mean_accuracy']:.4f} ± {cv_results['std_accuracy']:.4f}")
            
            for result in cv_results['fold_results']:
                print(f"第 {result['fold']} 折: {result['accuracy']:.4f}")
        
        else:
            # 执行标准训练
            print("执行标准训练模式...")
            training_result = trainer.train_and_evaluate(args.dataset, args.train_ratio)
            
            print("\n训练结果:")
            print(f"基线准确率: {training_result['baseline_accuracy']:.4f}")
            print(f"最终准确率: {training_result['final_accuracy']:.4f}")
            print(f"性能提升: {training_result['improvement']:.4f}")
            
            # 显示各意图的性能
            print("\n各意图性能:")
            intent_stats = training_result['final_evaluation']['intent_stats']
            for intent, stats in intent_stats.items():
                intent_desc = recognizer.get_intent_description(intent)
                print(f"{intent_desc:12} - 准确率: {stats['accuracy']:.4f}, "
                      f"F1: {stats['f1_score']:.4f}, 样本数: {stats['total']}")
        
        # 保存模型
        print(f"\n保存模型到: {args.output}")
        trainer.save_model(args.output)
        
        # 生成训练报告
        print(f"生成训练报告: {args.report}")
        report = trainer.generate_training_report()
        
        # 确保报告目录存在
        os.makedirs(os.path.dirname(args.report), exist_ok=True)
        
        with open(args.report, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print("\n训练完成!")
        print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        print(f"\n训练过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()