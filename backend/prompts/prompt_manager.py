import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple
import jieba

# 导入动态模板组件
from .dynamic_templates.generator import TemplateGenerator
from .dynamic_templates.evaluator import TemplateEvaluator
from .dynamic_templates.repository import TemplateRepository

class PromptManager:
    """统一管理预设和动态生成的提示模板"""
    
    def __init__(self, templates_dir: str = None, dynamic_templates_dir: str = None):
        # 首先设置日志
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # 设置目录路径
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.templates_dir = templates_dir or os.path.join(self.base_dir, 'templates')
        self.dynamic_templates_dir = dynamic_templates_dir or os.path.join(self.base_dir, 'dynamic_templates/generated')
        
        # 确保目录存在
        os.makedirs(self.templates_dir, exist_ok=True)
        os.makedirs(self.dynamic_templates_dir, exist_ok=True)
        
        # 初始化组件
        self.template_repository = TemplateRepository(self.templates_dir, self.dynamic_templates_dir)
        self.template_generator = TemplateGenerator()
        self.template_evaluator = TemplateEvaluator()
        
        # 加载所有模板
        self.templates = self.load_all_templates()
        self.intent_to_template_map = self._build_intent_map()
        # 新增：意图字符串到模板的映射
        self.intent_name_to_template = self._build_intent_name_map()
    
    def load_all_templates(self) -> Dict[str, Dict]:
        """加载所有预设和动态生成的模板"""
        templates = {}
        
        # 加载预设模板
        preset_templates = self.template_repository.load_preset_templates()
        templates.update(preset_templates)
        
        # 加载动态生成的模板
        dynamic_templates = self.template_repository.load_dynamic_templates()
        templates.update(dynamic_templates)
        
        self.logger.info(f"已加载 {len(templates)} 个模板 (预设: {len(preset_templates)}, 动态: {len(dynamic_templates)})")
        return templates
    
    def _build_intent_map(self) -> Dict[int, str]:
        """构建意图代码到模板ID的映射"""
        intent_map = {}
        for template_id, template in self.templates.items():
            if 'metadata' in template and 'applicable_intents' in template['metadata']:
                for intent_code in template['metadata']['applicable_intents']:
                    intent_map[intent_code] = template_id
        return intent_map
    
    def _build_intent_name_map(self) -> Dict[str, str]:
        """构建意图字符串到模板ID的映射"""
        intent_name_map = {}
        for template_id, template in self.templates.items():
            if 'metadata' in template and 'applicable_intent_names' in template['metadata']:
                for intent_name in template['metadata']['applicable_intent_names']:
                    intent_name_map[intent_name] = template_id
        return intent_name_map
    
    def get_template_by_intent(self, intent_code: int) -> Optional[Dict]:
        """根据意图代码获取模板"""
        template_id = self.intent_to_template_map.get(intent_code)
        if template_id:
            return self.templates.get(template_id)
        return None
    
    def get_template_by_id(self, template_id: str) -> Optional[Dict]:
        """根据模板ID获取模板"""
        return self.templates.get(template_id)
    
    def select_template(self, user_message: str, intent_result: Dict) -> Dict:
        """根据用户消息和意图选择最合适的模板（健康相关意图优先检测复杂场景）"""
        intent_name = intent_result.get('code', '')
        intent_code = intent_result.get('intent_code', 0)
        template = None
        # 健康相关意图列表
        health_intents = [
            'info_general', 'advice_diet', 'advice_exercise', 'health_consultation', 'report_upload',
            'urgent_symptom', 'system_help', 'health_advice'
        ]
        # 只要是健康相关意图，先检测复杂场景
        if intent_name in health_intents or (100 <= intent_code < 400):
            is_new_scenario, scenario_info = self._detect_new_scenario(user_message, intent_result)
            if is_new_scenario:
                self.logger.info(f"检测到新场景: {scenario_info['name']}")
                self._generate_new_template(scenario_info, intent_code)
                self.refresh_templates()
                template_id = f"dynamic_{scenario_info['name']}"
                template = self.templates.get(template_id)
                if not template:
                    template_id = f"flex_complex_{scenario_info['name']}"
                    template = self.templates.get(template_id)
                if template:
                    template_name = template.get('name') or (template.get('metadata', {}).get('name')) or 'unknown'
                    self.logger.info(f"选择的模板: {template_name}")
                    return template
        # 否则用普通模板
        # 优先用意图字符串查找
        if intent_name and intent_name in self.intent_name_to_template:
            template_id = self.intent_name_to_template[intent_name]
            template = self.templates.get(template_id)
        # 兼容原有意图代码查找
        if not template:
            template = self.get_template_by_intent(intent_code)
        # fallback
        if not template:
            template = self._get_default_template(intent_code)
        template_name = template.get('name') or (template.get('metadata', {}).get('name')) or 'unknown'
        self.logger.info(f"选择的模板: {template_name}")
        return template
    
    def _detect_new_scenario(self, user_message: str, intent_result: Dict) -> Tuple[bool, Dict]:
        """检测用户消息是否表示新的场景（分词+同义词+宽松检测+调试日志）"""
        import jieba
        intent_code = intent_result.get('intent_code', 0)
        # 扩充复杂医疗场景的关键词组合（含同义词/短语）
        complex_keywords = [
            ['糖尿病', '高血脂'], ['糖尿病', '高血压'], ['高血压', '高血脂'], ['高血压', '心脏病'],
            ['肝功能', '肾功能'], ['肝功能', '高血脂'], ['肾功能', '高血压'],
            ['孕期', '甲状腺'], ['孕期', '甲状腺结节'], ['孕期', '高血糖'], ['孕期', '高血压'], ['孕期', '哺乳期'],
            ['哺乳期', '甲状腺'], ['哺乳期', '甲状腺结节'], ['哺乳期', '高血糖'], ['哺乳期', '高血压'],
            ['老年人', '慢性病'], ['老年人', '高血压'], ['老年人', '糖尿病'], ['老年人', '心脏病'],
            ['罕见病', '遗传病'], ['多种药物', '药物相互作用'], ['手术后', '康复期'],
            ['儿童', '青少年'], ['营养不良', '肥胖'], ['脂肪肝', '高血脂'], ['高尿酸', '高血压'],
            ['饮酒', '高血压'], ['饮酒', '高尿酸'], ['饮酒', '肝功能'],
            ['血脂', '血糖', '脂肪肝'], ['血脂', '血糖', '高血压'], ['血脂', '血糖', '高尿酸'],
            ['孩子', '孕妇'], ['儿童', '孕妇'], ['孩子', '体重'], ['孕妇', '体重'], ['大人', '孩子', '孕妇'], ['健康', '体重', '孕妇']
        ]
        message_lower = user_message.lower()
        words = set(jieba.lcut(message_lower))
        self.logger.info(f"分词结果: {words}")
        # 1. 关键词组严格检测
        for keyword_group in complex_keywords:
            match = True
            for kw in keyword_group:
                if kw not in message_lower and not any(kw in w for w in words):
                    match = False
                    break
            if match:
                scenario_name = f"complex_{intent_result.get('intent_name', 'unknown')}_scenario"
                self.logger.info(f"复杂场景命中: {keyword_group} => {scenario_name}")
                return True, {
                    'name': scenario_name,
                    'description': f"复杂医疗场景：{' + '.join(keyword_group)}",
                    'user_message': user_message,
                    'intent': intent_result,
                    'keywords': keyword_group
                }
        # 2. 宽松检测：只要出现3个及以上特殊健康关键词
        special_keywords = [
            '老年人', '手术后', '多种药物', '降压药', '感冒药', '孕期', '孕妇', '哺乳期', '补铁', '补钙',
            '慢性病', '高血压', '糖尿病', '脂肪肝', '高血脂', '高尿酸', '甲状腺', '甲状腺结节', '贫血',
            '儿童', '青少年', '体重', '营养不良', '肥胖', '大人', '健康'
        ]
        hit_keywords = [kw for kw in special_keywords if kw in message_lower or any(kw in w for w in words)]
        self.logger.info(f"宽松检测命中关键词: {hit_keywords}")
        if len(hit_keywords) >= 3:
            scenario_name = f"flex_complex_{intent_result.get('intent_name', 'unknown')}_scenario"
            self.logger.info(f"宽松复杂场景命中: {hit_keywords} => {scenario_name}")
            return True, {
                'name': scenario_name,
                'description': f"宽松复杂医疗场景：{' + '.join(hit_keywords)}",
                'user_message': user_message,
                'intent': intent_result,
                'keywords': hit_keywords
            }
        # 3. 长文本复杂查询（超过50字符且包含多个医疗术语）
        medical_terms = ['症状', '治疗', '药物', '检查', '诊断', '预防', '饮食', '运动', '康复']
        if len(user_message) > 50:
            term_count = sum(1 for term in medical_terms if term in user_message)
            if term_count >= 3:
                scenario_name = f"detailed_{intent_result.get('intent_name', 'unknown')}_scenario"
                self.logger.info(f"长文本复杂场景命中: {scenario_name}")
                return True, {
                    'name': scenario_name,
                    'description': f"详细医疗咨询场景（包含{term_count}个医疗术语）",
                    'user_message': user_message,
                    'intent': intent_result,
                    'complexity': 'high'
                }
        self.logger.info("未命中复杂场景关键词组合")
        return False, {}
    
    def _generate_new_template(self, scenario_info: Dict, intent_code: int) -> None:
        """生成新的模板并保存"""
        try:
            # 生成模板草稿
            template_draft = self.template_generator.generate_template(scenario_info)
            # 评估模板质量，补充scenario_info参数
            evaluation_result = self.template_evaluator.evaluate_template(template_draft, scenario_info)
            if evaluation_result['score'] >= 0.7:  # 设置一个质量阈值
                # 添加元数据
                template_draft['metadata'] = {
                    'generated': True,
                    'generation_date': datetime.now().isoformat(),
                    'scenario': scenario_info['name'],
                    'applicable_intents': [intent_code],
                    'evaluation_score': evaluation_result['score'],
                    'version': '1.0'
                }
                # 保存模板
                template_id = f"dynamic_{scenario_info['name']}"
                self.template_repository.save_dynamic_template(template_id, template_draft)
                # 更新内存中的模板集合
                self.templates[template_id] = template_draft
                self.intent_to_template_map[intent_code] = template_id
                self.logger.info(f"成功生成并保存新模板: {template_id}")
            else:
                self.logger.warning(f"生成的模板质量不足 (分数: {evaluation_result['score']}), 未保存")
        except Exception as e:
            self.logger.error(f"生成新模板时出错: {str(e)}")
    
    def _get_default_template(self, intent_code: int) -> Dict:
        """获取默认模板"""
        # 根据意图类别选择通用模板
        if 100 <= intent_code < 200:  # 信息查询类
            return {
                'system': "你是一个专业的健康顾问AI助手，名为'小健'。请提供准确、科学的健康信息，引用可靠来源。",
                'template': "用户问题: {{user_message}}\n请提供专业、准确的健康信息回答。"
            }
        elif 200 <= intent_code < 300:  # 报告处理类
            return {
                'system': "你是一个专业的健康顾问AI助手，名为'小健'。请指导用户如何上传和分析健康报告，或解释报告结果。",
                'template': "用户问题: {{user_message}}\n请提供关于健康报告的专业指导。"
            }
        elif 300 <= intent_code < 400:  # 健康建议类
            return {
                'system': "你是一个专业的健康顾问AI助手，名为'小健'。请提供个性化的健康建议，考虑用户的具体情况。",
                'template': "用户问题: {{user_message}}\n请提供个性化的健康建议。"
            }
        elif 500 <= intent_code < 600:  # 紧急情况类
            return {
                'system': "你是一个专业的健康顾问AI助手，名为'小健'。请认真对待用户的紧急情况，提供专业建议，但明确表示需要寻求医疗专业人士的帮助。",
                'template': "用户问题: {{user_message}}\n请提供紧急情况下的初步建议，并强调寻求专业医疗帮助的重要性。"
            }
        else:  # 默认
            return {
                'system': "你是一个专业的健康顾问AI助手，名为'小健'。",
                'template': "用户问题: {{user_message}}\n请提供友好、专业的回答。"
            }
    
    def fill_template(self, template: Dict, context: Dict) -> str:
        """填充模板内容"""
        if not template or 'template' not in template:
            return ""
        
        template_content = template['template']
        
        # 简单的模板填充
        for key, value in context.items():
            placeholder = f"{{{{{key}}}}}"
            template_content = template_content.replace(placeholder, str(value))
        
        return template_content
    
    def get_system_prompt(self, template: Dict) -> str:
        """获取系统提示"""
        return template.get('system', "你是一个专业的健康顾问AI助手，名为'小健'。")
    
    def refresh_templates(self) -> None:
        """刷新模板缓存"""
        self.templates = self.load_all_templates()
        self.intent_to_template_map = self._build_intent_map()
        self.intent_name_to_template = self._build_intent_name_map()

    def debug_intent_mapping(self) -> Dict:
        """调试意图映射信息"""
        return {
            'loaded_templates': list(self.templates.keys()),
            'intent_name_mappings': self.intent_name_to_template,
            'intent_code_mappings': self.intent_to_template_map,
            'template_metadata': {
                template_id: template.get('metadata', {}) 
                for template_id, template in self.templates.items()
            }
        }

# 创建全局实例
prompt_manager = PromptManager()