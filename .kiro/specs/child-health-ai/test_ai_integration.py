#!/usr/bin/env python3
"""
AI集成测试脚本

用于测试AI API集成是否正常工作
"""

import os
import sys
import json
from datetime import datetime

# 添加应用路径
sys.path.append('app')

def test_ai_client():
    """测试AI客户端"""
    print("=== AI客户端测试 ===")
    
    try:
        from services.ai_client import AIClientFactory, get_ai_client
        
        # 测试工厂创建客户端
        print("1. 测试AI客户端工厂...")
        
        # 模拟配置
        test_config = {
            'endpoint': os.environ.get('AI_MODEL_ENDPOINT', 'http://localhost:11434/api/generate'),
            'api_key': os.environ.get('AI_MODEL_API_KEY', ''),
            'timeout': 30,
            'max_retries': 2
        }
        
        client = AIClientFactory.create_client(**test_config)
        print(f"✓ 成功创建AI客户端: {type(client).__name__}")
        
        # 测试简单对话
        print("\n2. 测试AI对话...")
        test_prompt = "我的孩子2岁了，不爱吃蔬菜，有什么好的方法吗？"
        test_context = {
            'age_group': '0-6',
            'age_months': 24,
            'gender': 'male'
        }
        
        print(f"提问: {test_prompt}")
        print("正在生成回答...")
        
        result = client.generate_response(test_prompt, test_context)
        
        print(f"✓ AI回答: {result.get('response', '无回答')[:100]}...")
        print(f"✓ 置信度: {result.get('confidence', 0)}")
        print(f"✓ 生成时间: {datetime.fromtimestamp(result.get('generated_at', 0))}")
        
        if 'error' in result:
            print(f"⚠ 警告: {result['error']}")
        
        return True
        
    except Exception as e:
        print(f"✗ AI客户端测试失败: {e}")
        return False

def test_ai_optimizer():
    """测试AI推理优化器"""
    print("\n=== AI推理优化器测试 ===")
    
    try:
        from services.ai_inference_optimizer import ai_optimizer
        
        print("1. 测试AI优化器状态...")
        stats = ai_optimizer.get_stats()
        print(f"✓ 优化器统计: {json.dumps(stats, indent=2, ensure_ascii=False)}")
        
        print("\n2. 测试推理请求...")
        test_prompt = "3岁孩子睡眠问题怎么解决？"
        test_context = {
            'age_group': '0-6',
            'age_months': 36,
            'gender': 'female'
        }
        
        future = ai_optimizer.submit_inference_request(test_prompt, test_context)
        result = future.result(timeout=60)
        
        print(f"✓ 推理结果: {result.result.get('response', '无回答')[:100]}...")
        print(f"✓ 处理时间: {result.processing_time:.2f}s")
        print(f"✓ 是否缓存: {result.cached}")
        
        if result.error:
            print(f"⚠ 错误: {result.error}")
        
        return True
        
    except Exception as e:
        print(f"✗ AI推理优化器测试失败: {e}")
        return False

def test_full_integration():
    """测试完整集成"""
    print("\n=== 完整集成测试 ===")
    
    try:
        # 模拟Flask应用上下文
        from flask import Flask
        from config.production import DevelopmentConfig
        
        app = Flask(__name__)
        app.config.from_object(DevelopmentConfig)
        
        with app.app_context():
            from services.child_health_advice_generator import ChildHealthAdviceGenerator
            
            print("1. 测试建议生成器...")
            generator = ChildHealthAdviceGenerator()
            
            # 模拟儿童档案
            child_profile = {
                'id': 'test-child-001',
                'name': '小明',
                'age_group': '0-6',
                'current_age_months': 30,
                'gender': 'male',
                'special_conditions': []
            }
            
            question = "孩子最近不爱吃饭，总是挑食，该怎么办？"
            
            print(f"儿童信息: {child_profile['name']}, {child_profile['current_age_months']}个月")
            print(f"问题: {question}")
            print("正在生成建议...")
            
            advice = generator.generate_advice(child_profile, question)
            
            print(f"✓ 建议标题: {advice.get('main_content', {}).get('title', '无标题')}")
            print(f"✓ 建议摘要: {advice.get('summary', '无摘要')[:100]}...")
            
            key_recommendations = advice.get('main_content', {}).get('key_recommendations', [])
            if key_recommendations:
                print("✓ 关键建议:")
                for i, rec in enumerate(key_recommendations[:3], 1):
                    print(f"   {i}. {rec[:80]}...")
            
            safety_info = advice.get('safety_info', {})
            if safety_info.get('emergency_warning'):
                print("⚠ 紧急警告: 检测到紧急情况")
            
            return True
            
    except Exception as e:
        print(f"✗ 完整集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("儿童健康AI助手 - AI集成测试")
    print("=" * 50)
    
    # 检查环境变量
    print("环境配置检查:")
    endpoint = os.environ.get('AI_MODEL_ENDPOINT', '未设置')
    api_key = os.environ.get('AI_MODEL_API_KEY', '未设置')
    print(f"AI_MODEL_ENDPOINT: {endpoint}")
    print(f"AI_MODEL_API_KEY: {'已设置' if api_key and api_key != '未设置' else '未设置'}")
    
    if endpoint == '未设置':
        print("\n⚠ 警告: 未设置AI_MODEL_ENDPOINT，将使用默认的本地模型配置")
        print("建议设置环境变量或创建.env文件")
    
    print("\n" + "=" * 50)
    
    # 运行测试
    tests = [
        ("AI客户端", test_ai_client),
        ("AI推理优化器", test_ai_optimizer),
        ("完整集成", test_full_integration)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"✗ {test_name}测试异常: {e}")
            results.append((test_name, False))
    
    # 显示测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    
    passed = 0
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n总计: {passed}/{len(results)} 个测试通过")
    
    if passed == len(results):
        print("🎉 所有测试通过！AI集成配置正确。")
        return 0
    else:
        print("❌ 部分测试失败，请检查配置和网络连接。")
        return 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)