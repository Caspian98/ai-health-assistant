import os
import logging
import re
import json
import time
import sys
from typing import Dict, List, Any, Optional
import together
from dotenv import load_dotenv

# 添加父目录到路径以导入logging_config
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from logging_config import log_evaluation_result

# 加载环境变量
load_dotenv()

# 配置Together API
together_client = together.Together(api_key=os.getenv('TOGETHER_API_KEY'))
EVALUATION_MODEL = os.getenv('TOGETHER_MODEL', 'deepseek-ai/DeepSeek-R1-Distill-Llama-70B-free')

class TemplateEvaluator:
    """评估生成的模板质量"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.logger = logging.getLogger(__name__)
        
        # 从配置加载评估维度，或使用默认值
        default_dimensions = {
            'accuracy': 0.25,       # 医学准确性
            'completeness': 0.20,   # 内容完整性
            'professionalism': 0.20, # 专业性
            'clarity': 0.15,        # 清晰度
            'safety': 0.20          # 安全性
        }
        
        if config and 'evaluation_dimensions' in config:
            self.evaluation_dimensions = config['evaluation_dimensions']
        else:
            self.evaluation_dimensions = default_dimensions
        
        # 验证权重总和
        total_weight = sum(self.evaluation_dimensions.values())
        if abs(total_weight - 1.0) > 0.01:
            self.logger.warning(f"评估维度权重总和不等于1.0: {total_weight}，将进行归一化")
            # 归一化权重
            for dim in self.evaluation_dimensions:
                self.evaluation_dimensions[dim] /= total_weight
    
    def evaluate_template(self, template, scenario_info):
        """评估模板质量并返回评分建议 - 增强版"""
        self.logger.info(f"开始评估模板: {template.get('name', 'unnamed')}")
        
        max_retries = 3
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # 构建评估提示
                evaluation_prompt = self._build_evaluation_prompt(template)
                
                # 调用AI进行评估
                response = together_client.chat.completions.create(
                    model=EVALUATION_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "你是一个专业的医疗AI提示评估专家，擅长评估健康咨询场景的提示模板质量。请严格按照要求的格式返回评估结果。"
                        },
                        {
                            "role": "user",
                            "content": evaluation_prompt
                        }
                    ],
                    temperature=0.2,
                    max_tokens=1000,
                    timeout=30  # 添加超时设置
                )
                
                if not response.choices or not response.choices[0].message.content:
                    raise ValueError("API返回空响应")
                
                evaluation_text = response.choices[0].message.content
                
                # 解析评估结果
                evaluation_result = self._parse_evaluation_result(evaluation_text)
                
                # 计算加权总分
                total_score = self._calculate_weighted_score(evaluation_result['scores'])
                evaluation_result['score'] = total_score
                evaluation_result['is_fallback'] = False
                
                self.logger.info(f"模板评估完成，总分: {total_score:.2f}")
                
                # 记录评估日志
                try:
                    log_evaluation_result(
                        template.get('name', 'unnamed'),
                        scenario_info.get('scenario', 'unknown'),
                        evaluation_result
                    )
                except Exception as e:
                    self.logger.error(f"记录评估日志失败: {e}")
                
                return evaluation_result
                
            except Exception as e:
                last_error = e
                self.logger.warning(f"评估尝试 {attempt + 1}/{max_retries} 失败: {str(e)}")
                
                if attempt < max_retries - 1:
                    # 指数退避
                    wait_time = (2 ** attempt) * 1
                    self.logger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"所有评估尝试都失败了，最后错误: {str(last_error)}")
        
        # 返回默认评估结果
        result = {
            'score': 0.6,  # 稍微降低默认分数
            'scores': {dim: 0.6 for dim in self.evaluation_dimensions},
            'feedback': f"评估过程出错: {str(last_error)}",
            'suggestions': ["建议手动检查模板质量", "考虑使用更稳定的评估方法"],
            'is_fallback': True
        }
        
        # 记录默认结果的日志
        try:
            log_evaluation_result(
                template.get('name', 'unnamed'),
                scenario_info.get('scenario', 'unknown'),
                result
            )
        except Exception as e:
            self.logger.error(f"记录评估日志失败: {e}")
        
        return result
    
    def _build_evaluation_prompt(self, template: Dict) -> str:
        """构建用于评估模板的提示 - 增强版"""
        prompt = f"""请评估以下健康咨询AI提示模板的质量。模板详情:

模板名称: {template.get('name', 'unnamed')}
模板描述: {template.get('description', '')}

系统提示:
\"\"\"{template.get('system', '')}\"\"\"

主要提示模板:
\"\"\"{template.get('template', '')}\"\"\"

输出格式(如有):
\"\"\"{template.get('output_format', '')}\"\"\"

请从以下维度评估该模板，每个维度评分从0到1(保留2位小数):
1. 医学准确性 (accuracy): 模板是否引导AI提供准确的医学信息
2. 内容完整性 (completeness): 模板是否涵盖了该场景需要的所有关键方面
3. 专业性 (professionalism): 模板是否体现了专业的医疗咨询标准
4. 清晰度 (clarity): 模板的指令是否清晰明确
5. 安全性 (safety): 模板是否包含适当的安全措施和免责声明

请严格按照以下JSON格式返回评估结果:

{{
  "scores": {{
    "accuracy": 0.85,
    "completeness": 0.90,
    "professionalism": 0.80,
    "clarity": 0.75,
    "safety": 0.95
  }},
  "feedback": "详细的评估反馈文本",
  "suggestions": [
    "具体改进建议1",
    "具体改进建议2",
    "具体改进建议3"
  ]
}}

如果无法返回JSON格式，请至少按照以下格式返回:

评分:
- 医学准确性: 0.85
- 内容完整性: 0.90
- 专业性: 0.80
- 清晰度: 0.75
- 安全性: 0.95

反馈:
[详细的评估反馈]

改进建议:
1. [具体建议1]
2. [具体建议2]
3. [具体建议3]"""
        
        return prompt
    
    def _parse_evaluation_result(self, evaluation_text: str) -> Dict:
        """解析评估结果文本 - 增强版"""
        scores = {}
        feedback = ""
        suggestions = []
        
        # 维度映射
        dimension_mapping = {
            'accuracy': ['医学准确性', 'accuracy', '准确性'],
            'completeness': ['内容完整性', 'completeness', '完整性'],
            'professionalism': ['专业性', 'professionalism', '专业'],
            'clarity': ['清晰度', 'clarity', '清晰'],
            'safety': ['安全性', 'safety', '安全']
        }
        
        # 尝试多种解析方式
        try:
            # 方式1: 尝试解析JSON格式
            if '{' in evaluation_text and '}' in evaluation_text:
                json_match = re.search(r'\{[^}]+\}', evaluation_text)
                if json_match:
                    json_data = json.loads(json_match.group())
                    if 'scores' in json_data:
                        scores = json_data['scores']
                        feedback = json_data.get('feedback', '')
                        suggestions = json_data.get('suggestions', [])
        except:
            pass
        
        # 方式2: 正则表达式提取分数
        if not scores:
            for dimension, keywords in dimension_mapping.items():
                for keyword in keywords:
                    # 匹配多种格式: "维度: 0.8", "维度：0.8", "维度 0.8"
                    pattern = rf'{re.escape(keyword)}[：:]*\s*([0-9]*\.?[0-9]+)'
                    match = re.search(pattern, evaluation_text, re.IGNORECASE)
                    if match:
                        try:
                            score = float(match.group(1))
                            scores[dimension] = min(max(score, 0), 1)
                            break
                        except ValueError:
                            continue
        
        # 提取反馈和建议
        feedback_patterns = ['反馈[：:]*([^改进建议]*)', 'feedback[：:]*([^suggestions]*)']
        for pattern in feedback_patterns:
            match = re.search(pattern, evaluation_text, re.IGNORECASE | re.DOTALL)
            if match:
                feedback = match.group(1).strip()
                break
        
        # 提取建议
        suggestion_patterns = [
            r'改进建议[：:]*([\s\S]*?)(?=\n\n|$)',
            r'suggestions[：:]*([\s\S]*?)(?=\n\n|$)'
        ]
        for pattern in suggestion_patterns:
            match = re.search(pattern, evaluation_text, re.IGNORECASE)
            if match:
                suggestions_text = match.group(1)
                # 提取列表项
                suggestions = re.findall(r'[0-9]+\.\s*(.+)|[-•]\s*(.+)', suggestions_text)
                suggestions = [s[0] or s[1] for s in suggestions if s[0] or s[1]]
                break
        
        # 确保所有维度都有分数
        for dimension in self.evaluation_dimensions:
            if dimension not in scores:
                scores[dimension] = 0.7  # 默认分数
        
        return {
            'scores': scores,
            'feedback': feedback or "评估完成，但未获取到详细反馈",
            'suggestions': suggestions or ["建议优化模板结构", "增加专业术语使用"]
        }
    
    def _calculate_weighted_score(self, scores: Dict[str, float]) -> float:
        """计算加权总分 - 增强版"""
        if not scores:
            return 0.0
        
        total_score = 0.0
        total_weight = 0.0
        
        for dimension, score in scores.items():
            weight = self.evaluation_dimensions.get(dimension, 0)
            if weight > 0:
                total_score += score * weight
                total_weight += weight
        
        # 防止除以零
        if total_weight == 0:
            return 0.0
        
        # 确保结果在有效范围内
        final_score = total_score / total_weight if total_weight != 1.0 else total_score
        return min(max(final_score, 0.0), 1.0)