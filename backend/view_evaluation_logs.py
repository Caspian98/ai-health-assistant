#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
from datetime import datetime, timedelta
import argparse

def parse_log_file(log_file_path):
    """解析评估日志文件"""
    evaluations = []
    current_eval = None
    
    if not os.path.exists(log_file_path):
        print(f"日志文件不存在: {log_file_path}")
        return evaluations
    
    with open(log_file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            
            if "=== 模板评估结果 ===" in line:
                current_eval = {'timestamp': None, 'details': []}
            elif current_eval is not None:
                if "模板名称:" in line:
                    current_eval['template_name'] = line.split(':', 1)[1].strip()
                elif "应用场景:" in line:
                    current_eval['scenario'] = line.split(':', 1)[1].strip()
                elif "总体评分:" in line:
                    score_str = line.split(':', 1)[1].strip()
                    current_eval['total_score'] = float(score_str)
                elif "=== 评估完成 ===" in line:
                    if current_eval:
                        evaluations.append(current_eval)
                    current_eval = None
                else:
                    # 提取时间戳
                    timestamp_match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                    if timestamp_match and current_eval['timestamp'] is None:
                        current_eval['timestamp'] = timestamp_match.group(1)
                    
                    current_eval['details'].append(line)
    
    return evaluations

def filter_evaluations(evaluations, days=None, min_score=None, max_score=None, template_name=None):
    """过滤评估结果"""
    filtered = evaluations
    
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        filtered = [e for e in filtered if e.get('timestamp') and 
                   datetime.strptime(e['timestamp'], '%Y-%m-%d %H:%M:%S') >= cutoff_date]
    
    if min_score is not None:
        filtered = [e for e in filtered if e.get('total_score', 0) >= min_score]
    
    if max_score is not None:
        filtered = [e for e in filtered if e.get('total_score', 1) <= max_score]
    
    if template_name:
        filtered = [e for e in filtered if template_name.lower() in 
                   e.get('template_name', '').lower()]
    
    return filtered

def display_evaluations(evaluations, detailed=False):
    """显示评估结果"""
    if not evaluations:
        print("没有找到匹配的评估结果")
        return
    
    print(f"\n找到 {len(evaluations)} 条评估记录:\n")
    print("-" * 80)
    
    for i, eval_data in enumerate(evaluations, 1):
        print(f"[{i}] {eval_data.get('timestamp', 'Unknown time')}")
        print(f"    模板: {eval_data.get('template_name', 'Unknown')}")
        print(f"    场景: {eval_data.get('scenario', 'Unknown')}")
        print(f"    评分: {eval_data.get('total_score', 0):.3f}")
        
        if detailed:
            print("    详细信息:")
            for detail in eval_data.get('details', []):
                if detail.strip():
                    print(f"      {detail}")
        
        print("-" * 80)

def main():
    parser = argparse.ArgumentParser(description='查看Prompt评估日志')
    parser.add_argument('--days', type=int, help='显示最近N天的记录')
    parser.add_argument('--min-score', type=float, help='最低评分过滤')
    parser.add_argument('--max-score', type=float, help='最高评分过滤')
    parser.add_argument('--template', help='模板名称过滤（部分匹配）')
    parser.add_argument('--detailed', action='store_true', help='显示详细信息')
    parser.add_argument('--stats', action='store_true', help='显示统计信息')
    
    args = parser.parse_args()
    
    log_file = '/Users/chengxiaoqi/WeChatProjects/ai-health-assistant/logs/prompt_evaluation.log'
    evaluations = parse_log_file(log_file)
    
    if not evaluations:
        print("没有找到评估记录")
        return
    
    # 应用过滤器
    filtered_evals = filter_evaluations(
        evaluations, 
        days=args.days,
        min_score=args.min_score,
        max_score=args.max_score,
        template_name=args.template
    )
    
    if args.stats:
        # 显示统计信息
        scores = [e.get('total_score', 0) for e in filtered_evals]
        if scores:
            print(f"\n=== 统计信息 ===")
            print(f"总记录数: {len(filtered_evals)}")
            print(f"平均评分: {sum(scores)/len(scores):.3f}")
            print(f"最高评分: {max(scores):.3f}")
            print(f"最低评分: {min(scores):.3f}")
            print(f"及格率 (≥0.7): {len([s for s in scores if s >= 0.7])/len(scores)*100:.1f}%")
    
    display_evaluations(filtered_evals, detailed=args.detailed)

if __name__ == '__main__':
    main()