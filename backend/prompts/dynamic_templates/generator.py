import os
import json
import logging
from typing import Dict, Any, List
import together
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置Together API
together_client = together.Together(api_key=os.getenv('TOGETHER_API_KEY'))
TEMPLATE_GENERATION_MODEL = os.getenv('TOGETHER_MODEL', 'deepseek-ai/DeepSeek-R1-Distill-Llama-70B-free')

class TemplateGenerator:
    """动态生成提示模板的组件"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def generate_template(self, scenario_info: Dict) -> Dict:
        """根据场景信息生成模板"""
        self.logger.info(f"开始为场景 '{scenario_info['name']}' 生成模板")
        
        # 构建生成模板的提示
        generation_prompt = self._build_generation_prompt(scenario_info)
        
        try:
            # 调用AI生成模板
            response = together_client.chat.completions.create(
                model=TEMPLATE_GENERATION_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的AI提示工程师，擅长为健康咨询场景创建高质量的提示模板。"
                    },
                    {
                        "role": "user",
                        "content": generation_prompt
                    }
                ],
                temperature=0.3,  # 较低的温度以获得更确定性的输出
                max_tokens=2000
            )
            
            template_json_str = response.choices[0].message.content
            
            # 提取JSON部分
            template_json_str = self._extract_json(template_json_str)
            
            # 解析JSON
            template = json.loads(template_json_str)
            
            # 验证模板结构
            if self._validate_template_structure(template):
                self.logger.info(f"成功生成模板: {template.get('name', 'unnamed')}")
                return template
            else:
                self.logger.warning("生成的模板结构无效，使用备用模板")
                return self._create_fallback_template(scenario_info)
                
        except Exception as e:
            self.logger.error(f"模板生成失败: {str(e)}")
            return self._create_fallback_template(scenario_info)
    
    def _build_generation_prompt(self, scenario_info: Dict) -> str:
        """构建用于生成模板的提示"""
        intent_name = scenario_info.get('intent', {}).get('intent_name', '')
        intent_code = scenario_info.get('intent', {}).get('intent_code', 0)
        user_message = scenario_info.get('user_message', '')
        
        prompt = f"""
        我需要你为健康助手AI创建一个高质量的提示模板，用于处理特定类型的健康咨询场景。
        
        ## 场景信息
        - 场景名称: {scenario_info['name']}
        - 场景描述: {scenario_info['description']}
        - 意图名称: {intent_name}
        - 意图代码: {intent_code}
        - 示例用户消息: "{user_message}"
        
        ## 模板要求
        1. 创建一个JSON格式的模板，包含以下字段:
           - name: 模板名称
           - description: 模板描述
           - system: 系统提示，定义AI助手的角色和行为
           - template: 主要提示模板，使用{{user_message}}作为占位符
           - output_format: 输出格式指南（可选）
        
        2. 系统提示(system)应该:
           - 明确定义AI作为专业健康顾问的角色
           - 设定适当的专业性和同理心水平
           - 包含必要的限制和免责声明
        
        3. 主要提示模板(template)应该:
           - 清晰指导AI如何处理用户的具体问题
           - 提供结构化的回答框架
           - 适应该特定健康场景的需求
        
        4. 如果适用，输出格式(output_format)应该:
           - 定义回答的结构
           - 指定各部分内容的顺序和格式
        
        请直接返回JSON格式的模板，不要包含其他解释。确保JSON格式有效且符合上述结构。
        """
        
        return prompt
    
    def _extract_json(self, text: str) -> str:
        """从文本中提取JSON部分"""
        # 查找可能的JSON开始和结束位置
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            return text[start_idx:end_idx+1]
        
        # 如果找不到JSON，尝试查找代码块
        if '```json' in text and '```' in text[text.find('```json')+7:]:
            start_idx = text.find('```json') + 7
            end_idx = text.find('```', start_idx)
            return text[start_idx:end_idx].strip()
        
        # 如果仍然找不到，返回原始文本
        return text
    
    def _validate_template_structure(self, template: Dict) -> bool:
        """验证模板结构是否有效"""
        required_fields = ['name', 'description', 'system', 'template']
        
        for field in required_fields:
            if field not in template:
                self.logger.warning(f"模板缺少必要字段: {field}")
                return False
        
        return True
    
    def _create_fallback_template(self, scenario_info: Dict) -> Dict:
        """创建备用模板"""
        intent_name = scenario_info.get('intent', {}).get('intent_name', 'unknown')
        
        return {
            'name': f"{intent_name}_template",
            'description': f"为{intent_name}场景自动生成的备用模板",
            'system': "你是一个专业的健康顾问AI助手，名为'小健'。请提供准确、科学的健康信息和建议。",
            'template': "用户问题: {{user_message}}\n\n请提供专业、友好的回答，确保信息准确且有帮助。"
        }