"""
儿童健康建议生成器

基于年龄段知识库和意图识别结果生成定制化建议
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from .age_group_classifier import AgeGroupClassifier
from .age_group_knowledge_base import AgeGroupKnowledgeBase
from .child_health_intent_recognizer import ChildHealthIntentRecognizer


class ChildHealthAdviceGenerator:
    """儿童健康建议生成器
    
    集成年龄段知识库和意图识别结果，生成个性化的儿童健康建议
    """
    
    def __init__(self):
        """初始化建议生成器"""
        self.age_classifier = AgeGroupClassifier()
        self.knowledge_base = AgeGroupKnowledgeBase()
        self.intent_recognizer = ChildHealthIntentRecognizer()
        
        # 建议模板
        self.advice_templates = self._initialize_advice_templates()
        
        # 安全警告模板
        self.safety_warnings = self._initialize_safety_warnings()
    
    def generate_advice(self, child_profile: Dict[str, Any], question: str, 
                       intent: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """生成个性化建议
        
        Args:
            child_profile: 儿童档案信息
            question: 用户问题
            intent: 意图识别结果（可选，如果未提供会自动识别）
            
        Returns:
            dict: 包含建议内容的字典
        """
        try:
            # 获取儿童基本信息
            age_months = child_profile.get('current_age_months', 0)
            age_group = child_profile.get('age_group', '')
            gender = child_profile.get('gender', '')
            special_conditions = child_profile.get('special_conditions', {})
            
            # 如果没有提供意图识别结果，进行意图识别
            if intent is None:
                context = {
                    'age_group': age_group,
                    'age_months': age_months,
                    'gender': gender
                }
                intent = self.intent_recognizer.recognize_intent(question, context)
            
            # 获取发展阶段信息
            development_info = self.age_classifier.get_development_stage(age_months)
            
            # 生成基础建议
            base_advice = self._generate_base_advice(intent, age_group, development_info)
            
            # 根据年龄段定制建议
            customized_advice = self.customize_for_age_group(base_advice, age_group, age_months)
            
            # 添加安全警告（如果需要）
            advice_with_safety = self.add_safety_warnings(customized_advice, intent, age_group)
            
            # 格式化为家长友好的形式
            formatted_advice = self.format_for_parents(advice_with_safety, child_profile)
            
            # 添加后续建议
            formatted_advice['follow_up'] = self._generate_follow_up_suggestions(
                intent, age_group, development_info
            )
            
            return formatted_advice
            
        except Exception as e:
            # 错误处理：返回通用建议
            return self._generate_fallback_advice(question, child_profile.get('age_group', ''))
    
    def _generate_base_advice(self, intent: Dict[str, Any], age_group: str, 
                             development_info: Dict[str, Any]) -> Dict[str, Any]:
        """生成基础建议内容
        
        Args:
            intent: 意图识别结果
            age_group: 年龄段
            development_info: 发展阶段信息
            
        Returns:
            dict: 基础建议内容
        """
        intent_name = intent.get('intent', 'unknown')
        confidence = intent.get('confidence', 0.0)
        
        # 获取相关知识库内容
        knowledge_content = self.knowledge_base.get_age_specific_guidance(
            age_group, self._map_intent_to_knowledge_topic(intent_name)
        )
        
        # 获取建议模板
        template = self.advice_templates.get(intent_name, self.advice_templates['default'])
        
        # 构建基础建议
        base_advice = {
            'intent': intent_name,
            'intent_description': self.intent_recognizer.get_intent_description(intent_name),
            'confidence': confidence,
            'age_group': age_group,
            'development_stage': development_info.get('stage', ''),
            'stage_name': development_info.get('stage_name', ''),
            'main_advice': template.get('main_advice', ''),
            'detailed_steps': template.get('detailed_steps', []),
            'knowledge_base_content': knowledge_content,
            'key_points': template.get('key_points', []),
            'what_to_expect': template.get('what_to_expect', ''),
            'when_to_seek_help': template.get('when_to_seek_help', [])
        }
        
        return base_advice
    
    def customize_for_age_group(self, base_advice: Dict[str, Any], age_group: str, 
                               age_months: int) -> Dict[str, Any]:
        """根据年龄段定制建议
        
        Args:
            base_advice: 基础建议
            age_group: 年龄段
            age_months: 具体月龄
            
        Returns:
            dict: 定制化建议
        """
        customized = base_advice.copy()
        intent_name = base_advice.get('intent', '')
        
        # 根据年龄段调整建议内容
        if age_group == '0-6':
            customized = self._customize_for_early_childhood(customized, age_months, intent_name)
        elif age_group == '6-12':
            customized = self._customize_for_school_age(customized, age_months, intent_name)
        elif age_group == '12-18':
            customized = self._customize_for_adolescence(customized, age_months, intent_name)
        
        # 添加年龄段特定的关注点
        age_concerns = self.age_classifier.get_age_specific_concerns(age_group)
        customized['age_specific_concerns'] = age_concerns
        
        # 添加发展里程碑信息
        milestones = self.knowledge_base.get_development_milestones(age_group)
        if milestones:
            customized['development_milestones'] = milestones
        
        return customized
    
    def add_safety_warnings(self, advice: Dict[str, Any], intent: Dict[str, Any], 
                           age_group: str) -> Dict[str, Any]:
        """添加安全警告
        
        Args:
            advice: 建议内容
            intent: 意图识别结果
            age_group: 年龄段
            
        Returns:
            dict: 添加安全警告后的建议
        """
        advice_with_safety = advice.copy()
        intent_name = intent.get('intent', '')
        
        # 检查是否为紧急情况
        if self.intent_recognizer.is_emergency_intent(intent_name):
            advice_with_safety['emergency_warning'] = {
                'is_emergency': True,
                'message': '这可能是紧急情况，请立即寻求专业医疗帮助！',
                'actions': [
                    '立即联系儿科医生或拨打急救电话',
                    '如果情况严重，直接前往医院急诊科',
                    '在等待专业帮助时，保持冷静并观察孩子状况'
                ]
            }
        
        # 添加一般安全提醒
        safety_reminders = self.safety_warnings.get(intent_name, {}).get(age_group, [])
        if safety_reminders:
            advice_with_safety['safety_reminders'] = safety_reminders
        
        # 添加医疗免责声明
        advice_with_safety['medical_disclaimer'] = (
            '本建议仅供参考，不能替代专业医疗诊断和治疗。'
            '如有疑虑或症状持续，请咨询专业医疗人员。'
        )
        
        return advice_with_safety
    
    def format_for_parents(self, advice: Dict[str, Any], child_profile: Dict[str, Any]) -> Dict[str, Any]:
        """格式化为家长友好的形式
        
        Args:
            advice: 建议内容
            child_profile: 儿童档案
            
        Returns:
            dict: 格式化后的建议
        """
        child_name = child_profile.get('name', '您的孩子')
        age_group = advice.get('age_group', '')
        stage_name = advice.get('stage_name', '')
        
        formatted = {
            'child_info': {
                'name': child_name,
                'age_group': age_group,
                'stage_name': stage_name
            },
            'summary': self._generate_advice_summary(advice, child_name),
            'main_content': {
                'title': f'关于{child_name}的{advice.get("intent_description", "健康")}建议',
                'introduction': self._generate_introduction(advice, child_name),
                'key_recommendations': self._format_key_recommendations(advice),
                'detailed_guidance': self._format_detailed_guidance(advice),
                'what_to_expect': advice.get('what_to_expect', ''),
                'when_to_seek_help': advice.get('when_to_seek_help', [])
            },
            'additional_info': {
                'age_specific_tips': self._generate_age_specific_tips(advice),
                'development_context': self._generate_development_context(advice),
                'resources': self._generate_helpful_resources(advice)
            },
            'safety_info': {
                'emergency_warning': advice.get('emergency_warning'),
                'safety_reminders': advice.get('safety_reminders', []),
                'medical_disclaimer': advice.get('medical_disclaimer', '')
            },
            'metadata': {
                'intent': advice.get('intent', ''),
                'confidence': advice.get('confidence', 0.0),
                'generated_at': datetime.now().isoformat(),
                'age_group': age_group
            }
        }
        
        return formatted
    
    def _initialize_advice_templates(self) -> Dict[str, Dict[str, Any]]:
        """初始化建议模板"""
        return {
            'growth_development': {
                'main_advice': '关于孩子的生长发育，每个孩子都有自己的发展节奏。',
                'detailed_steps': [
                    '观察孩子的整体发展趋势，而不是单一指标',
                    '定期记录身高、体重等生长数据',
                    '关注发展里程碑的达成情况',
                    '提供营养均衡的饮食',
                    '确保充足的睡眠和适当的运动'
                ],
                'key_points': [
                    '每个孩子的发展速度不同',
                    '营养和睡眠对发育很重要',
                    '定期体检有助于及时发现问题'
                ],
                'what_to_expect': '在适当的营养和环境支持下，孩子会按照自己的节奏健康成长。',
                'when_to_seek_help': [
                    '生长曲线明显偏离正常范围',
                    '发展里程碑明显延迟',
                    '出现异常的身体症状'
                ]
            },
            'nutrition_feeding': {
                'main_advice': '良好的营养是孩子健康成长的基础。',
                'detailed_steps': [
                    '根据年龄提供适合的食物',
                    '保证营养均衡，食物多样化',
                    '建立规律的进餐时间',
                    '创造愉快的用餐环境',
                    '耐心处理挑食问题'
                ],
                'key_points': [
                    '营养均衡比食量大小更重要',
                    '培养良好的饮食习惯需要时间',
                    '家长的榜样作用很重要'
                ],
                'what_to_expect': '通过耐心引导，孩子会逐渐建立健康的饮食习惯。',
                'when_to_seek_help': [
                    '严重的营养不良或过度肥胖',
                    '持续的食物过敏反应',
                    '长期拒绝进食'
                ]
            },
            'behavior_psychology': {
                'main_advice': '理解和支持孩子的情绪发展是育儿的重要部分。',
                'detailed_steps': [
                    '观察和理解孩子的情绪表达',
                    '提供安全稳定的情感环境',
                    '教授适当的情绪管理技巧',
                    '设定清晰一致的行为边界',
                    '给予积极的关注和鼓励'
                ],
                'key_points': [
                    '情绪发展需要时间和练习',
                    '一致性和耐心是关键',
                    '正面强化比惩罚更有效'
                ],
                'what_to_expect': '随着成长，孩子的情绪调节能力会逐步提高。',
                'when_to_seek_help': [
                    '严重的行为问题持续存在',
                    '情绪问题影响日常生活',
                    '出现自伤或伤害他人的行为'
                ]
            },
            'safety_prevention': {
                'main_advice': '预防胜于治疗，创造安全的成长环境很重要。',
                'detailed_steps': [
                    '识别和消除家庭安全隐患',
                    '教授年龄适宜的安全知识',
                    '建立安全行为习惯',
                    '准备基本的急救知识',
                    '定期检查和更新安全措施'
                ],
                'key_points': [
                    '预防措施要随年龄调整',
                    '安全教育要持续进行',
                    '家长的示范很重要'
                ],
                'what_to_expect': '通过持续的安全教育，孩子会建立安全意识。',
                'when_to_seek_help': [
                    '发生严重的安全事故',
                    '孩子出现危险行为',
                    '不确定如何处理安全问题'
                ]
            },
            'learning_education': {
                'main_advice': '培养学习兴趣和良好习惯比成绩更重要。',
                'detailed_steps': [
                    '创造支持学习的环境',
                    '根据孩子特点调整学习方法',
                    '培养自主学习能力',
                    '平衡学习与其他活动',
                    '与学校保持良好沟通'
                ],
                'key_points': [
                    '兴趣是最好的老师',
                    '每个孩子的学习方式不同',
                    '过程比结果更重要'
                ],
                'what_to_expect': '在适当的支持下，孩子会发展出自己的学习风格。',
                'when_to_seek_help': [
                    '学习困难持续存在',
                    '对学习完全失去兴趣',
                    '学习压力影响身心健康'
                ]
            },
            'sleep_habits': {
                'main_advice': '良好的睡眠对孩子的身心发展至关重要。',
                'detailed_steps': [
                    '建立规律的睡眠时间',
                    '创造舒适的睡眠环境',
                    '建立睡前例行程序',
                    '避免睡前刺激性活动',
                    '处理睡眠问题要有耐心'
                ],
                'key_points': [
                    '规律性是建立睡眠习惯的关键',
                    '睡眠环境要安静舒适',
                    '睡前例行程序有助于入睡'
                ],
                'what_to_expect': '通过坚持，孩子会建立良好的睡眠模式。',
                'when_to_seek_help': [
                    '严重的睡眠障碍',
                    '睡眠问题影响日间功能',
                    '出现异常的睡眠行为'
                ]
            },
            'social_skills': {
                'main_advice': '社交技能的发展需要实践和指导。',
                'detailed_steps': [
                    '提供社交互动的机会',
                    '教授基本的社交礼仪',
                    '帮助处理社交冲突',
                    '培养同理心和合作精神',
                    '鼓励建立友谊'
                ],
                'key_points': [
                    '社交技能需要练习',
                    '家长的示范很重要',
                    '每个孩子的社交风格不同'
                ],
                'what_to_expect': '随着经验积累，孩子的社交能力会逐步提高。',
                'when_to_seek_help': [
                    '严重的社交困难',
                    '被同伴排斥或欺凌',
                    '完全回避社交活动'
                ]
            },
            'puberty_changes': {
                'main_advice': '青春期是正常的发展阶段，需要理解和支持。',
                'detailed_steps': [
                    '提供准确的青春期知识',
                    '保持开放的沟通',
                    '尊重孩子的隐私需求',
                    '给予情感支持',
                    '寻求专业指导如有需要'
                ],
                'key_points': [
                    '青春期变化是正常的',
                    '沟通和理解很重要',
                    '每个孩子的发育时间不同'
                ],
                'what_to_expect': '通过支持和理解，孩子会顺利度过青春期。',
                'when_to_seek_help': [
                    '发育明显异常',
                    '严重的情绪问题',
                    '危险行为出现'
                ]
            },
            'parent_guidance': {
                'main_advice': '良好的亲子关系是孩子健康成长的基础。',
                'detailed_steps': [
                    '建立信任和尊重的关系',
                    '保持一致的教育原则',
                    '给予适当的自主权',
                    '积极倾听孩子的想法',
                    '寻求平衡和妥协'
                ],
                'key_points': [
                    '关系比规则更重要',
                    '一致性和耐心是关键',
                    '每个家庭情况不同'
                ],
                'what_to_expect': '通过努力，亲子关系会不断改善。',
                'when_to_seek_help': [
                    '亲子关系严重恶化',
                    '教育方法无效',
                    '家庭冲突频繁'
                ]
            },
            'emergency_child': {
                'main_advice': '紧急情况需要立即寻求专业医疗帮助。',
                'detailed_steps': [
                    '立即评估情况严重程度',
                    '拨打急救电话或联系医生',
                    '提供必要的急救措施',
                    '保持冷静并安慰孩子',
                    '准备相关医疗信息'
                ],
                'key_points': [
                    '时间就是生命',
                    '专业帮助最重要',
                    '保持冷静有助于处理'
                ],
                'what_to_expect': '及时的专业治疗通常能有效处理紧急情况。',
                'when_to_seek_help': [
                    '立即寻求专业医疗帮助',
                    '不要延误治疗时间',
                    '遵循医疗专业人员的指导'
                ]
            },
            'default': {
                'main_advice': '每个孩子都是独特的，需要个性化的关注和指导。',
                'detailed_steps': [
                    '观察和了解孩子的特点',
                    '提供适合的支持和指导',
                    '保持耐心和理解',
                    '寻求专业建议如有需要',
                    '相信孩子的成长潜力'
                ],
                'key_points': [
                    '每个孩子都不同',
                    '耐心和理解很重要',
                    '专业指导有帮助'
                ],
                'what_to_expect': '通过适当的支持，孩子会健康成长。',
                'when_to_seek_help': [
                    '问题持续存在',
                    '影响孩子的日常生活',
                    '不确定如何处理'
                ]
            }
        }
    
    def _initialize_safety_warnings(self) -> Dict[str, Dict[str, List[str]]]:
        """初始化安全警告模板"""
        return {
            'growth_development': {
                '0-6': [
                    '如果发现明显的发育迟缓，请及时咨询儿科医生',
                    '定期体检有助于及时发现问题'
                ],
                '6-12': [
                    '关注孩子的身心发展平衡',
                    '如有发育异常，请寻求专业评估'
                ],
                '12-18': [
                    '青春期发育差异较大，但异常情况需要关注',
                    '心理健康同样重要'
                ]
            },
            'nutrition_feeding': {
                '0-6': [
                    '避免给婴幼儿不适合的食物',
                    '注意食物过敏反应',
                    '确保食品安全和卫生'
                ],
                '6-12': [
                    '避免过度依赖加工食品',
                    '注意营养均衡'
                ],
                '12-18': [
                    '警惕饮食失调的迹象',
                    '避免极端的饮食行为'
                ]
            },
            'behavior_psychology': {
                '0-6': [
                    '严重的行为问题可能需要专业评估',
                    '注意情绪发展的异常表现'
                ],
                '6-12': [
                    '持续的行为问题可能影响学习和社交',
                    '及时寻求专业帮助'
                ],
                '12-18': [
                    '警惕抑郁、焦虑等心理健康问题',
                    '危险行为需要立即干预'
                ]
            },
            'safety_prevention': {
                '0-6': [
                    '婴幼儿安全需要特别关注',
                    '预防窒息、跌落等意外'
                ],
                '6-12': [
                    '教授基本的安全知识',
                    '监督户外活动安全'
                ],
                '12-18': [
                    '关注网络安全和同伴压力',
                    '预防危险行为'
                ]
            }
        }  
  
    def _map_intent_to_knowledge_topic(self, intent_name: str) -> str:
        """将意图映射到知识库主题
        
        Args:
            intent_name: 意图名称
            
        Returns:
            str: 知识库主题名称
        """
        mapping = {
            'growth_development': 'milestones',
            'nutrition_feeding': 'nutrition',
            'behavior_psychology': 'emotional',
            'safety_prevention': 'safety',
            'learning_education': 'learning',
            'sleep_habits': 'physical',
            'social_skills': 'social',
            'puberty_changes': 'puberty',
            'parent_guidance': 'emotional',
            'emergency_child': 'safety'
        }
        return mapping.get(intent_name, 'milestones')
    
    def _customize_for_early_childhood(self, advice: Dict[str, Any], age_months: int, 
                                     intent_name: str) -> Dict[str, Any]:
        """为0-6岁年龄段定制建议
        
        Args:
            advice: 基础建议
            age_months: 月龄
            intent_name: 意图名称
            
        Returns:
            dict: 定制化建议
        """
        customized = advice.copy()
        
        # 根据具体月龄调整建议
        if age_months <= 12:  # 婴儿期
            customized['age_specific_focus'] = [
                '关注基本生存需求',
                '建立安全的依恋关系',
                '观察发育里程碑',
                '确保充足的营养和睡眠'
            ]
        elif age_months <= 36:  # 幼儿期
            customized['age_specific_focus'] = [
                '支持语言发展',
                '培养基本生活技能',
                '建立规律的作息',
                '提供安全的探索环境'
            ]
        else:  # 学龄前期
            customized['age_specific_focus'] = [
                '培养社交技能',
                '准备入学能力',
                '发展情绪管理',
                '鼓励创造性活动'
            ]
        
        # 添加早期发展特定的建议
        if intent_name == 'nutrition_feeding':
            if age_months <= 6:
                customized['special_notes'] = ['母乳或配方奶是主要营养来源', '6个月前不需要添加辅食']
            elif age_months <= 12:
                customized['special_notes'] = ['逐步添加辅食', '注意食物过敏反应', '保持母乳或配方奶']
            else:
                customized['special_notes'] = ['转向家庭饮食', '培养自主进食', '建立良好饮食习惯']
        
        return customized
    
    def _customize_for_school_age(self, advice: Dict[str, Any], age_months: int, 
                                intent_name: str) -> Dict[str, Any]:
        """为6-12岁年龄段定制建议
        
        Args:
            advice: 基础建议
            age_months: 月龄
            intent_name: 意图名称
            
        Returns:
            dict: 定制化建议
        """
        customized = advice.copy()
        
        customized['age_specific_focus'] = [
            '支持学业发展',
            '培养社交技能',
            '建立责任感',
            '发展兴趣爱好',
            '增强自信心'
        ]
        
        # 学龄期特定建议
        if intent_name == 'learning_education':
            customized['special_notes'] = [
                '建立良好的学习习惯',
                '平衡学习与玩耍',
                '鼓励好奇心和探索',
                '与学校保持沟通'
            ]
        elif intent_name == 'social_skills':
            customized['special_notes'] = [
                '友谊变得更加重要',
                '学习解决同伴冲突',
                '培养团队合作精神',
                '建立社交规则意识'
            ]
        
        return customized
    
    def _customize_for_adolescence(self, advice: Dict[str, Any], age_months: int, 
                                 intent_name: str) -> Dict[str, Any]:
        """为12-18岁年龄段定制建议
        
        Args:
            advice: 基础建议
            age_months: 月龄
            intent_name: 意图名称
            
        Returns:
            dict: 定制化建议
        """
        customized = advice.copy()
        
        customized['age_specific_focus'] = [
            '支持身份认同发展',
            '培养独立性',
            '处理青春期变化',
            '规划未来发展',
            '维护心理健康'
        ]
        
        # 青春期特定建议
        if intent_name == 'puberty_changes':
            customized['special_notes'] = [
                '青春期变化是正常的',
                '保持开放的沟通',
                '尊重隐私需求',
                '提供情感支持'
            ]
        elif intent_name == 'behavior_psychology':
            customized['special_notes'] = [
                '情绪波动是正常的',
                '给予更多自主权',
                '建立信任关系',
                '关注心理健康'
            ]
        
        return customized
    
    def _generate_follow_up_suggestions(self, intent: Dict[str, Any], age_group: str, 
                                      development_info: Dict[str, Any]) -> Dict[str, Any]:
        """生成后续建议
        
        Args:
            intent: 意图识别结果
            age_group: 年龄段
            development_info: 发展阶段信息
            
        Returns:
            dict: 后续建议
        """
        intent_name = intent.get('intent', '')
        
        return {
            'monitoring_suggestions': [
                '观察建议实施后的效果',
                '记录孩子的变化和进步',
                '根据情况调整方法'
            ],
            'timeline_expectations': self._get_timeline_expectations(intent_name, age_group),
            'next_steps': self._get_next_steps(intent_name, age_group),
            'professional_consultation': self._get_professional_consultation_advice(intent_name),
            'related_topics': self._get_related_topics(intent_name, age_group)
        }
    
    def _generate_fallback_advice(self, question: str, age_group: str) -> Dict[str, Any]:
        """生成备用建议（当出现错误时）
        
        Args:
            question: 用户问题
            age_group: 年龄段
            
        Returns:
            dict: 备用建议
        """
        return {
            'child_info': {
                'age_group': age_group
            },
            'summary': '我理解您对孩子的关心，每个孩子都有自己的发展特点。',
            'main_content': {
                'title': '通用育儿建议',
                'introduction': '虽然我无法完全理解您的具体问题，但我可以提供一些通用的育儿建议。',
                'key_recommendations': [
                    '观察和了解孩子的个性特点',
                    '提供充满爱和支持的环境',
                    '保持耐心和理解',
                    '寻求专业建议当有疑虑时'
                ],
                'detailed_guidance': [
                    '每个孩子的发展节奏不同，请给予足够的时间和空间',
                    '建立良好的亲子关系是解决大多数问题的基础',
                    '如果问题持续存在，建议咨询专业人士'
                ]
            },
            'safety_info': {
                'medical_disclaimer': '本建议仅供参考，如有具体问题请咨询专业医疗人员。'
            },
            'metadata': {
                'intent': 'fallback',
                'generated_at': datetime.now().isoformat(),
                'age_group': age_group
            }
        }
    
    def _generate_advice_summary(self, advice: Dict[str, Any], child_name: str) -> str:
        """生成建议摘要
        
        Args:
            advice: 建议内容
            child_name: 孩子姓名
            
        Returns:
            str: 建议摘要
        """
        intent_desc = advice.get('intent_description', '健康成长')
        stage_name = advice.get('stage_name', '')
        
        if stage_name:
            return f'针对{child_name}在{stage_name}的{intent_desc}问题，建议采用耐心引导和专业支持相结合的方法。'
        else:
            return f'针对{child_name}的{intent_desc}问题，建议采用个性化的方法，结合孩子的具体情况进行指导。'
    
    def _generate_introduction(self, advice: Dict[str, Any], child_name: str) -> str:
        """生成建议介绍
        
        Args:
            advice: 建议内容
            child_name: 孩子姓名
            
        Returns:
            str: 建议介绍
        """
        stage_name = advice.get('stage_name', '')
        intent_desc = advice.get('intent_description', '健康成长')
        
        if stage_name:
            return f'{child_name}目前处于{stage_name}，这是一个重要的发展阶段。关于{intent_desc}的问题，我为您提供以下专业建议：'
        else:
            return f'关于{child_name}的{intent_desc}问题，我基于儿童发展的专业知识为您提供以下建议：'
    
    def _format_key_recommendations(self, advice: Dict[str, Any]) -> List[str]:
        """格式化关键建议
        
        Args:
            advice: 建议内容
            
        Returns:
            list: 格式化的关键建议列表
        """
        recommendations = []
        
        # 添加主要建议
        main_advice = advice.get('main_advice', '')
        if main_advice:
            recommendations.append(main_advice)
        
        # 添加关键要点
        key_points = advice.get('key_points', [])
        recommendations.extend(key_points)
        
        # 添加年龄段特定焦点
        age_focus = advice.get('age_specific_focus', [])
        if age_focus:
            recommendations.append(f'在这个年龄段，特别要关注：{", ".join(age_focus)}')
        
        return recommendations
    
    def _format_detailed_guidance(self, advice: Dict[str, Any]) -> List[str]:
        """格式化详细指导
        
        Args:
            advice: 建议内容
            
        Returns:
            list: 格式化的详细指导列表
        """
        guidance = []
        
        # 添加详细步骤
        detailed_steps = advice.get('detailed_steps', [])
        guidance.extend(detailed_steps)
        
        # 添加特殊注意事项
        special_notes = advice.get('special_notes', [])
        if special_notes:
            guidance.append('特别注意：')
            guidance.extend([f'• {note}' for note in special_notes])
        
        return guidance
    
    def _generate_age_specific_tips(self, advice: Dict[str, Any]) -> List[str]:
        """生成年龄段特定提示
        
        Args:
            advice: 建议内容
            
        Returns:
            list: 年龄段特定提示
        """
        age_group = advice.get('age_group', '')
        tips = []
        
        if age_group == '0-6':
            tips = [
                '这个年龄段的孩子发展变化很快，要有耐心',
                '建立规律的作息对早期发展很重要',
                '多与孩子互动，促进语言和社交发展'
            ]
        elif age_group == '6-12':
            tips = [
                '学龄期的孩子开始建立自我概念，需要鼓励',
                '平衡学习与玩耍，避免过度压力',
                '培养孩子的兴趣爱好和特长'
            ]
        elif age_group == '12-18':
            tips = [
                '青春期的孩子需要更多理解和尊重',
                '给予适当的独立空间，但保持关注',
                '开放的沟通比严格的管制更有效'
            ]
        
        return tips
    
    def _generate_development_context(self, advice: Dict[str, Any]) -> str:
        """生成发展背景信息
        
        Args:
            advice: 建议内容
            
        Returns:
            str: 发展背景信息
        """
        stage_name = advice.get('stage_name', '')
        age_group = advice.get('age_group', '')
        
        context_map = {
            '0-6': '早期发展期是大脑发育的关键时期，孩子的学习能力和适应能力都在快速发展。',
            '6-12': '学龄期是建立学习习惯和社交技能的重要时期，孩子开始形成自我认知。',
            '12-18': '青春期是身心发展的转折期，孩子正在从依赖走向独立，需要理解和支持。'
        }
        
        return context_map.get(age_group, '每个发展阶段都有其特点，理解这些特点有助于更好地支持孩子。')
    
    def _generate_helpful_resources(self, advice: Dict[str, Any]) -> List[str]:
        """生成有用资源
        
        Args:
            advice: 建议内容
            
        Returns:
            list: 有用资源列表
        """
        intent_name = advice.get('intent', '')
        
        resources_map = {
            'growth_development': [
                '儿童生长发育标准图表',
                '儿科医生定期检查',
                '育儿发展里程碑指南'
            ],
            'nutrition_feeding': [
                '儿童营养指南',
                '营养师咨询',
                '健康食谱推荐'
            ],
            'behavior_psychology': [
                '儿童心理发展书籍',
                '家庭教育课程',
                '儿童心理咨询师'
            ],
            'learning_education': [
                '学习方法指导书籍',
                '教育心理学资源',
                '学校辅导老师'
            ],
            'safety_prevention': [
                '儿童安全手册',
                '急救知识培训',
                '安全用品指南'
            ]
        }
        
        return resources_map.get(intent_name, [
            '专业育儿书籍',
            '儿科医生咨询',
            '育儿专家指导'
        ])
    
    def _get_timeline_expectations(self, intent_name: str, age_group: str) -> str:
        """获取时间线期望
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            
        Returns:
            str: 时间线期望描述
        """
        if intent_name == 'behavior_psychology':
            return '行为改变通常需要2-4周的持续努力才能看到明显效果。'
        elif intent_name == 'nutrition_feeding':
            return '饮食习惯的改变需要耐心，通常需要1-2个月的时间。'
        elif intent_name == 'sleep_habits':
            return '睡眠习惯的建立通常需要1-3周的坚持。'
        elif intent_name == 'learning_education':
            return '学习习惯和兴趣的培养是一个长期过程，需要持续的支持。'
        else:
            return '改变需要时间，请保持耐心和一致性。'
    
    def _get_next_steps(self, intent_name: str, age_group: str) -> List[str]:
        """获取下一步建议
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            
        Returns:
            list: 下一步建议列表
        """
        return [
            '实施建议并观察效果',
            '记录孩子的反应和变化',
            '根据情况调整方法',
            '如有疑虑及时寻求专业帮助'
        ]
    
    def _get_professional_consultation_advice(self, intent_name: str) -> str:
        """获取专业咨询建议
        
        Args:
            intent_name: 意图名称
            
        Returns:
            str: 专业咨询建议
        """
        if intent_name == 'emergency_child':
            return '紧急情况请立即联系医疗专业人员。'
        elif intent_name in ['behavior_psychology', 'learning_education']:
            return '如果问题持续存在或加重，建议咨询儿童心理专家或教育专家。'
        elif intent_name in ['growth_development', 'nutrition_feeding']:
            return '如有疑虑，建议咨询儿科医生或营养师。'
        else:
            return '如果问题持续存在，建议寻求相关专业人士的帮助。'
    
    def _get_related_topics(self, intent_name: str, age_group: str) -> List[str]:
        """获取相关主题
        
        Args:
            intent_name: 意图名称
            age_group: 年龄段
            
        Returns:
            list: 相关主题列表
        """
        related_map = {
            'growth_development': ['营养喂养', '睡眠习惯', '运动发展'],
            'nutrition_feeding': ['生长发育', '消化健康', '食物过敏'],
            'behavior_psychology': ['情绪管理', '社交技能', '亲子关系'],
            'learning_education': ['注意力培养', '兴趣发展', '学习环境'],
            'sleep_habits': ['作息规律', '睡眠环境', '身体健康'],
            'social_skills': ['情绪发展', '沟通技巧', '友谊建立'],
            'puberty_changes': ['心理健康', '身体发育', '性教育'],
            'parent_guidance': ['亲子沟通', '教育方法', '家庭关系']
        }
        
        return related_map.get(intent_name, ['儿童发展', '家庭教育', '健康成长'])