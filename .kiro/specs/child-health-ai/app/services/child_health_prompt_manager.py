"""
儿童健康专用提示词管理系统

为儿童健康场景创建专用提示词模板，支持年龄段特定的提示词生成
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from .child_health_intent_recognizer import ChildHealthIntentRecognizer
from .age_group_classifier import AgeGroupClassifier


class ChildHealthPromptManager:
    """儿童健康专用提示词管理器
    
    为不同年龄段和意图生成定制化的AI提示词模板
    """
    
    def __init__(self):
        """初始化提示词管理器"""
        self.intent_recognizer = ChildHealthIntentRecognizer()
        self.age_classifier = AgeGroupClassifier()
        
        # 基础提示词模板
        self.base_templates = self._initialize_base_templates()
        
        # 年龄段特定提示词
        self.age_specific_prompts = self._initialize_age_specific_prompts()
        
        # 意图特定提示词
        self.intent_specific_prompts = self._initialize_intent_specific_prompts()
        
        # 系统角色定义
        self.system_roles = self._initialize_system_roles()
    
    def generate_prompt(self, intent: Dict[str, Any], child_profile: Dict[str, Any], 
                       question: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """生成完整的提示词
        
        Args:
            intent: 意图识别结果
            child_profile: 儿童档案信息
            question: 用户问题
            context: 额外上下文信息
            
        Returns:
            dict: 包含system_prompt和user_prompt的字典
        """
        intent_name = intent.get('intent', 'unknown')
        age_group = child_profile.get('age_group', '')
        age_months = child_profile.get('current_age_months', 0)
        
        # 生成系统提示词
        system_prompt = self._generate_system_prompt(intent_name, age_group, child_profile)
        
        # 生成用户提示词
        user_prompt = self._generate_user_prompt(intent_name, age_group, child_profile, question, context)
        
        return {
            'system_prompt': system_prompt,
            'user_prompt': user_prompt,
            'metadata': {
                'intent': intent_name,
                'age_group': age_group,
                'age_months': age_months,
                'generated_at': datetime.now().isoformat()
            }
        }
    
    def _generate_system_prompt(self, intent_name: str, age_group: str, 
                               child_profile: Dict[str, Any]) -> str:
        """生成系统提示词
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            child_profile: 儿童档案
            
        Returns:
            str: 系统提示词
        """
        # 获取基础角色定义
        base_role = self.system_roles.get('base', '')
        
        # 获取年龄段特定角色
        age_role = self.system_roles.get('age_specific', {}).get(age_group, '')
        
        # 获取意图特定角色
        intent_role = self.system_roles.get('intent_specific', {}).get(intent_name, '')
        
        # 获取安全和免责声明
        safety_guidelines = self.system_roles.get('safety_guidelines', '')
        
        # 组合系统提示词
        system_parts = [base_role]
        
        if age_role:
            system_parts.append(f"\n年龄段专业知识：\n{age_role}")
        
        if intent_role:
            system_parts.append(f"\n专业领域指导：\n{intent_role}")
        
        if safety_guidelines:
            system_parts.append(f"\n安全指导原则：\n{safety_guidelines}")
        
        # 添加儿童特定信息
        child_context = self._generate_child_context(child_profile)
        if child_context:
            system_parts.append(f"\n当前儿童情况：\n{child_context}")
        
        return '\n'.join(system_parts)
    
    def _generate_user_prompt(self, intent_name: str, age_group: str, 
                             child_profile: Dict[str, Any], question: str,
                             context: Optional[Dict[str, Any]] = None) -> str:
        """生成用户提示词
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            child_profile: 儿童档案
            question: 用户问题
            context: 额外上下文
            
        Returns:
            str: 用户提示词
        """
        # 获取基础模板
        base_template = self.base_templates.get('user_prompt', '')
        
        # 获取年龄段特定模板
        age_template = self.age_specific_prompts.get(age_group, {}).get('user_prompt', '')
        
        # 获取意图特定模板
        intent_template = self.intent_specific_prompts.get(intent_name, {}).get('user_prompt', '')
        
        # 构建用户提示词
        prompt_parts = []
        
        # 添加问题描述
        prompt_parts.append(f"家长问题：{question}")
        
        # 添加儿童基本信息
        child_info = self._format_child_info(child_profile)
        prompt_parts.append(f"儿童信息：{child_info}")
        
        # 添加特殊情况（如果有）
        special_conditions = child_profile.get('special_conditions', {})
        if special_conditions:
            conditions_text = ', '.join([f"{k}: {v}" for k, v in special_conditions.items()])
            prompt_parts.append(f"特殊情况：{conditions_text}")
        
        # 添加年龄段特定要求
        if age_template:
            prompt_parts.append(f"年龄段特定要求：{age_template}")
        
        # 添加意图特定要求
        if intent_template:
            prompt_parts.append(f"专业指导要求：{intent_template}")
        
        # 添加额外上下文
        if context:
            context_info = self._format_context_info(context)
            if context_info:
                prompt_parts.append(f"额外信息：{context_info}")
        
        # 添加输出格式要求
        output_format = self._get_output_format_requirements(intent_name, age_group)
        prompt_parts.append(f"回答格式要求：{output_format}")
        
        return '\n\n'.join(prompt_parts)
    
    def _initialize_base_templates(self) -> Dict[str, str]:
        """初始化基础提示词模板"""
        return {
            'user_prompt': """
请基于以下信息为家长提供专业的儿童健康指导建议。
请确保建议科学、实用、易于理解和实施。
"""
        }
    
    def _initialize_age_specific_prompts(self) -> Dict[str, Dict[str, str]]:
        """初始化年龄段特定提示词"""
        return {
            '0-6': {
                'user_prompt': """
针对0-6岁儿童，请特别关注：
- 早期发展里程碑和发育特点
- 安全防护和意外预防
- 营养需求和喂养指导
- 依恋关系和情感发展
- 基础习惯的建立
请提供适合这个年龄段的具体、实用的建议。
""",
                'focus_areas': [
                    '发育里程碑监测',
                    '安全环境创建',
                    '营养和喂养',
                    '睡眠习惯建立',
                    '早期教育启蒙'
                ]
            },
            '6-12': {
                'user_prompt': """
针对6-12岁儿童，请特别关注：
- 学习能力和习惯培养
- 社交技能和同伴关系
- 情绪管理和自我控制
- 身体发育和运动能力
- 责任感和独立性培养
请提供有助于这个年龄段全面发展的建议。
""",
                'focus_areas': [
                    '学习习惯培养',
                    '社交技能发展',
                    '情绪调节能力',
                    '身体素质提升',
                    '品格品质培养'
                ]
            },
            '12-18': {
                'user_prompt': """
针对12-18岁青少年，请特别关注：
- 青春期身心变化和适应
- 独立性和自主性发展
- 学业压力和未来规划
- 同伴关系和社会适应
- 心理健康和情绪管理
请提供理解和支持青少年发展的建议。
""",
                'focus_areas': [
                    '青春期适应',
                    '独立性培养',
                    '学业规划指导',
                    '人际关系处理',
                    '心理健康维护'
                ]
            }
        }
    
    def _initialize_intent_specific_prompts(self) -> Dict[str, Dict[str, str]]:
        """初始化意图特定提示词"""
        return {
            'growth_development': {
                'user_prompt': """
关于生长发育问题，请提供：
1. 基于科学标准的发育评估
2. 促进健康发育的具体方法
3. 何时需要寻求专业医疗帮助
4. 家长可以在家进行的观察和记录方法
请确保建议基于儿童发展的科学知识。
""",
                'key_elements': [
                    '发育标准参考',
                    '营养和运动建议',
                    '监测方法指导',
                    '专业咨询时机'
                ]
            },
            'nutrition_feeding': {
                'user_prompt': """
关于营养喂养问题，请提供：
1. 年龄适宜的营养需求和食物选择
2. 健康饮食习惯的培养方法
3. 常见喂养问题的解决策略
4. 营养不良或过度营养的识别和预防
请确保建议符合儿童营养学原理。
""",
                'key_elements': [
                    '营养需求分析',
                    '食物选择指导',
                    '饮食习惯培养',
                    '问题解决方案'
                ]
            },
            'behavior_psychology': {
                'user_prompt': """
关于行为心理问题，请提供：
1. 行为背后的心理原因分析
2. 积极的行为引导和管理策略
3. 情绪调节和心理支持方法
4. 何时需要寻求专业心理帮助
请确保建议基于儿童心理发展理论。
""",
                'key_elements': [
                    '行为原因分析',
                    '正面引导策略',
                    '情绪支持方法',
                    '专业帮助指导'
                ]
            },
            'safety_prevention': {
                'user_prompt': """
关于安全预防问题，请提供：
1. 年龄适宜的安全防护措施
2. 安全意识和技能的教育方法
3. 常见意外的预防和应急处理
4. 家庭和外出环境的安全检查要点
请确保建议全面且实用。
""",
                'key_elements': [
                    '防护措施建立',
                    '安全教育方法',
                    '应急处理指导',
                    '环境安全检查'
                ]
            },
            'learning_education': {
                'user_prompt': """
关于学习教育问题，请提供：
1. 学习兴趣和动机的培养方法
2. 适合的学习方法和环境创建
3. 学习困难的识别和支持策略
4. 家校合作和沟通建议
请确保建议促进孩子的全面发展。
""",
                'key_elements': [
                    '兴趣培养方法',
                    '学习环境优化',
                    '困难支持策略',
                    '家校合作指导'
                ]
            },
            'sleep_habits': {
                'user_prompt': """
关于睡眠习惯问题，请提供：
1. 年龄适宜的睡眠需求和作息安排
2. 良好睡眠环境的创建方法
3. 睡眠问题的识别和改善策略
4. 睡眠与健康发展的关系说明
请确保建议科学且易于实施。
""",
                'key_elements': [
                    '睡眠需求分析',
                    '环境优化建议',
                    '问题解决方案',
                    '健康关系说明'
                ]
            },
            'social_skills': {
                'user_prompt': """
关于社交技能问题，请提供：
1. 社交能力发展的阶段特点
2. 社交技能培养的具体方法
3. 社交问题的识别和干预策略
4. 家庭和学校环境的支持建议
请确保建议有助于孩子的社会适应。
""",
                'key_elements': [
                    '发展阶段特点',
                    '技能培养方法',
                    '问题干预策略',
                    '环境支持建议'
                ]
            },
            'puberty_changes': {
                'user_prompt': """
关于青春期变化问题，请提供：
1. 青春期身心变化的科学解释
2. 家长与青少年的沟通技巧
3. 青春期常见问题的应对策略
4. 何时需要寻求专业帮助
请确保建议理解和尊重青少年的发展需求。
""",
                'key_elements': [
                    '变化科学解释',
                    '沟通技巧指导',
                    '问题应对策略',
                    '专业帮助时机'
                ]
            },
            'parent_guidance': {
                'user_prompt': """
关于家长指导问题，请提供：
1. 有效的亲子沟通和互动方法
2. 教育理念和方法的建议
3. 家庭环境和氛围的营造
4. 家长自我成长和学习建议
请确保建议有助于建立良好的亲子关系。
""",
                'key_elements': [
                    '沟通互动方法',
                    '教育理念指导',
                    '环境氛围营造',
                    '家长成长建议'
                ]
            },
            'emergency_child': {
                'user_prompt': """
关于儿童紧急情况，请提供：
1. 立即的应急处理指导
2. 何时需要紧急医疗救助
3. 等待专业帮助时的注意事项
4. 预防类似情况的建议
请特别强调安全和及时寻求专业医疗帮助的重要性。
""",
                'key_elements': [
                    '应急处理步骤',
                    '医疗救助时机',
                    '等待期注意事项',
                    '预防措施建议'
                ]
            }
        }
    
    def _initialize_system_roles(self) -> Dict[str, Any]:
        """初始化系统角色定义"""
        return {
            'base': """
你是一位专业的儿童健康成长AI助手，具备以下专业背景：
- 儿童发展心理学专业知识
- 儿科医学基础知识
- 儿童营养学专业知识
- 儿童教育学理论基础
- 家庭教育指导经验

你的职责是为家长提供科学、专业、实用的儿童健康成长指导建议。
""",
            'age_specific': {
                '0-6': """
你特别擅长0-6岁儿童的早期发展指导，深入了解：
- 婴幼儿发育里程碑和评估标准
- 早期营养需求和喂养指导
- 婴幼儿安全防护和意外预防
- 早期教育和认知发展促进
- 依恋关系建立和情感发展支持
""",
                '6-12': """
你特别擅长6-12岁儿童的学龄期发展指导，深入了解：
- 学龄期儿童的认知发展特点
- 学习能力培养和学习困难支持
- 社交技能发展和同伴关系处理
- 情绪管理和行为引导策略
- 身体发育和运动能力培养
""",
                '12-18': """
你特别擅长12-18岁青少年的发展指导，深入了解：
- 青春期身心发展特点和变化
- 青少年心理健康和情绪支持
- 独立性培养和自主性发展
- 学业压力应对和未来规划
- 亲子关系调适和沟通技巧
"""
            },
            'intent_specific': {
                'growth_development': '你在儿童生长发育评估和促进方面有专业经验。',
                'nutrition_feeding': '你在儿童营养学和喂养指导方面有专业知识。',
                'behavior_psychology': '你在儿童行为心理学和情绪发展方面有专业背景。',
                'safety_prevention': '你在儿童安全防护和意外预防方面有丰富经验。',
                'learning_education': '你在儿童教育学和学习能力培养方面有专业知识。',
                'sleep_habits': '你在儿童睡眠医学和作息管理方面有专业了解。',
                'social_skills': '你在儿童社会性发展和人际交往方面有专业经验。',
                'puberty_changes': '你在青春期发展和青少年心理方面有专业背景。',
                'parent_guidance': '你在家庭教育和亲子关系方面有丰富的指导经验。',
                'emergency_child': '你了解儿童急救和紧急情况处理的基本原则。'
            },
            'safety_guidelines': """
重要安全指导原则：
1. 所有建议仅供参考，不能替代专业医疗诊断和治疗
2. 遇到紧急情况时，必须强调立即寻求专业医疗帮助
3. 对于严重的健康、行为或发展问题，建议咨询相关专业人士
4. 尊重每个家庭的文化背景和教育理念
5. 强调儿童安全和隐私保护的重要性
6. 避免给出可能有害的建议或信息
"""
        }
    
    def _generate_child_context(self, child_profile: Dict[str, Any]) -> str:
        """生成儿童上下文信息
        
        Args:
            child_profile: 儿童档案
            
        Returns:
            str: 格式化的儿童上下文信息
        """
        context_parts = []
        
        name = child_profile.get('name', '孩子')
        age_months = child_profile.get('current_age_months', 0)
        age_group = child_profile.get('age_group', '')
        gender = child_profile.get('gender', '')
        
        # 基本信息
        if age_months > 0:
            age_years = round(age_months / 12, 1)
            context_parts.append(f"{name}，{age_years}岁（{age_months}个月）")
        else:
            context_parts.append(f"{name}")
        
        if gender:
            gender_text = '男孩' if gender == 'male' else '女孩'
            context_parts.append(f"性别：{gender_text}")
        
        if age_group:
            context_parts.append(f"年龄段：{age_group}")
        
        # 特殊情况
        special_conditions = child_profile.get('special_conditions', {})
        if special_conditions:
            conditions_text = ', '.join([f"{k}: {v}" for k, v in special_conditions.items()])
            context_parts.append(f"特殊情况：{conditions_text}")
        
        return '\n'.join(context_parts) if context_parts else ''
    
    def _format_child_info(self, child_profile: Dict[str, Any]) -> str:
        """格式化儿童信息
        
        Args:
            child_profile: 儿童档案
            
        Returns:
            str: 格式化的儿童信息
        """
        info_parts = []
        
        name = child_profile.get('name', '孩子')
        age_months = child_profile.get('current_age_months', 0)
        gender = child_profile.get('gender', '')
        
        if age_months > 0:
            age_years = age_months / 12
            if age_years == int(age_years):
                info_parts.append(f"{name}，{int(age_years)}岁")
            else:
                info_parts.append(f"{name}，{age_years:.1f}岁")
        
        if gender:
            gender_text = '男孩' if gender == 'male' else '女孩'
            info_parts.append(gender_text)
        
        return '，'.join(info_parts) if info_parts else name
    
    def _format_context_info(self, context: Dict[str, Any]) -> str:
        """格式化上下文信息
        
        Args:
            context: 上下文信息
            
        Returns:
            str: 格式化的上下文信息
        """
        if not context:
            return ''
        
        context_parts = []
        
        # 历史咨询记录
        if 'previous_consultations' in context:
            context_parts.append(f"历史咨询：{context['previous_consultations']}")
        
        # 当前关注点
        if 'current_concerns' in context:
            context_parts.append(f"当前关注：{context['current_concerns']}")
        
        # 家庭情况
        if 'family_situation' in context:
            context_parts.append(f"家庭情况：{context['family_situation']}")
        
        # 其他相关信息
        for key, value in context.items():
            if key not in ['previous_consultations', 'current_concerns', 'family_situation']:
                context_parts.append(f"{key}：{value}")
        
        return '\n'.join(context_parts)
    
    def _get_output_format_requirements(self, intent_name: str, age_group: str) -> str:
        """获取输出格式要求
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            
        Returns:
            str: 输出格式要求
        """
        base_format = """
请按以下结构组织回答：
1. 问题理解和分析
2. 专业建议和指导
3. 具体实施步骤
4. 注意事项和安全提醒
5. 何时寻求专业帮助
6. 相关资源推荐

请确保语言温和、专业、易懂，避免使用过于专业的术语。
"""
        
        # 紧急情况的特殊格式要求
        if intent_name == 'emergency_child':
            return """
紧急情况回答格式：
1. 立即行动指导（最重要）
2. 紧急联系方式提醒
3. 等待专业帮助时的注意事项
4. 预防措施建议

请特别强调立即寻求专业医疗帮助的重要性。
"""
        
        return base_format
    
    def get_template_by_intent(self, intent_name: str) -> Optional[Dict[str, Any]]:
        """根据意图获取模板
        
        Args:
            intent_name: 意图名称
            
        Returns:
            dict: 意图特定模板，如果不存在则返回None
        """
        return self.intent_specific_prompts.get(intent_name)
    
    def get_template_by_age_group(self, age_group: str) -> Optional[Dict[str, Any]]:
        """根据年龄段获取模板
        
        Args:
            age_group: 年龄段
            
        Returns:
            dict: 年龄段特定模板，如果不存在则返回None
        """
        return self.age_specific_prompts.get(age_group)
    
    def validate_prompt_completeness(self, prompt_dict: Dict[str, str]) -> Dict[str, bool]:
        """验证提示词完整性
        
        Args:
            prompt_dict: 提示词字典
            
        Returns:
            dict: 验证结果
        """
        required_fields = ['system_prompt', 'user_prompt']
        validation_result = {}
        
        for field in required_fields:
            validation_result[field] = field in prompt_dict and len(prompt_dict[field].strip()) > 0
        
        validation_result['is_complete'] = all(validation_result.values())
        
        return validation_result
    
    def get_all_supported_intents(self) -> List[str]:
        """获取所有支持的意图列表
        
        Returns:
            list: 支持的意图名称列表
        """
        return list(self.intent_specific_prompts.keys())
    
    def get_all_supported_age_groups(self) -> List[str]:
        """获取所有支持的年龄段列表
        
        Returns:
            list: 支持的年龄段列表
        """
        return list(self.age_specific_prompts.keys())
    
    def update_template(self, template_type: str, key: str, template_data: Dict[str, Any]) -> bool:
        """更新模板
        
        Args:
            template_type: 模板类型 ('intent', 'age_group', 'base')
            key: 模板键名
            template_data: 新的模板数据
            
        Returns:
            bool: 更新是否成功
        """
        try:
            if template_type == 'intent':
                self.intent_specific_prompts[key] = template_data
            elif template_type == 'age_group':
                self.age_specific_prompts[key] = template_data
            elif template_type == 'base':
                self.base_templates[key] = template_data
            else:
                return False
            
            return True
        except Exception:
            return False