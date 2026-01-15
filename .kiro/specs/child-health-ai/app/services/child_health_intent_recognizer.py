"""
儿童健康专用意图识别器
"""
from typing import Dict, List, Optional, Any
import re
from .intent_recognizer import IntentRecognizer


class ChildHealthIntentRecognizer(IntentRecognizer):
    """儿童健康专用意图识别器"""
    
    # 儿童健康相关意图定义
    CHILD_HEALTH_INTENTS = {
        'growth_development': 1001,    # 生长发育咨询
        'nutrition_feeding': 1002,     # 营养喂养
        'behavior_psychology': 1003,   # 行为心理
        'safety_prevention': 1004,     # 安全预防
        'learning_education': 1005,    # 学习教育
        'sleep_habits': 1006,          # 睡眠习惯
        'social_skills': 1007,         # 社交技能
        'puberty_changes': 1008,       # 青春期变化
        'parent_guidance': 1009,       # 家长指导
        'emergency_child': 1010        # 儿童紧急情况
    }
    
    def __init__(self):
        super().__init__()
        self.intents = self.CHILD_HEALTH_INTENTS
        self._initialize_patterns()
    
    def _initialize_patterns(self):
        """初始化意图识别模式"""
        self.patterns = {
            'growth_development': [
                r'身高|体重|发育|成长|长个|增重|发育迟缓|生长曲线',
                r'里程碑|发展指标|运动能力|精细动作|大运动',
                r'牙齿|出牙|换牙|乳牙|恒牙',
                r'第二性征'
            ],
            'nutrition_feeding': [
                r'喂养|营养|辅食|奶粉|母乳|断奶',
                r'挑食|偏食|厌食|食欲|饮食习惯',
                r'维生素|钙|铁|锌|营养素|营养不良',
                r'过敏|食物过敏|乳糖不耐受'
            ],
            'behavior_psychology': [
                r'行为|脾气|情绪|哭闹|发脾气|任性',
                r'心理|焦虑|恐惧|害怕|紧张|压力',
                r'自信|自尊|性格|内向|外向',
                r'注意力|专注力|多动|冲动|ADHD'
            ],
            'safety_prevention': [
                r'安全|危险|预防|保护|意外|伤害',
                r'疫苗|接种|免疫|预防针',
                r'中毒|误食|烫伤|摔伤|外伤',
                r'网络安全|陌生人|拐骗|性教育'
            ],
            'learning_education': [
                r'学习|功课|作业|成绩|考试|不爱学习',
                r'阅读|识字|数学|语言|表达能力|阅读兴趣',
                r'兴趣|爱好|才艺|特长|天赋|兴趣班',
                r'学校|老师|同学|适应|入学|新学校'
            ],
            'sleep_habits': [
                r'睡眠|睡觉|失眠|入睡|睡不着',
                r'作息|睡眠时间|早睡|晚睡|熬夜',
                r'噩梦|夜惊|梦游|打鼾|磨牙',
                r'午睡|睡眠质量|睡眠环境'
            ],
            'social_skills': [
                r'社交|交友|朋友|同伴|合作|分享',
                r'礼貌|礼仪|规则|纪律|玩具',
                r'沟通|表达|倾听|理解|共情|与人交往',
                r'团队|集体|领导力|协作|没有朋友|帮助他'
            ],
            'puberty_changes': [
                r'青春期|叛逆|独立|自主|隐私|月经|变声',
                r'身体变化|生理变化|心理变化|第二性征',
                r'异性|恋爱|早恋|性教育|性知识',
                r'价值观|人生观|理想|目标|沟通'
            ],
            'parent_guidance': [
                r'家长|父母|育儿|管教|亲子关系|家庭教育',
                r'犯错.*教育|教育方法|沟通技巧',
                r'奖励|惩罚|规矩|界限|原则|平衡.*工作|工作.*陪伴',
                r'陪伴|关爱|理解|支持|鼓励|建立.*亲子'
            ],
            'emergency_child': [
                r'紧急|急救|发烧|高热|抽搐|39度|高烧',
                r'呼吸困难|窒息|中毒|过敏反应|很急',
                r'外伤|出血|骨折|烧伤|烫伤|摔倒|头部',
                r'意识不清|昏迷|休克|严重|误食|药片'
            ]
        }
    
    def recognize_intent(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        识别儿童健康相关意图
        
        Args:
            text: 输入文本
            context: 上下文信息（可包含儿童年龄、性别等）
            
        Returns:
            dict: 意图识别结果
        """
        # 预处理文本
        processed_text = self.preprocess_text(text)
        
        # 提取关键词
        keywords = self.extract_keywords(processed_text)
        
        # 计算各意图的匹配分数
        intent_scores = {}
        
        for intent_name, patterns in self.patterns.items():
            matches = []
            for pattern in patterns:
                if re.search(pattern, processed_text):
                    matches.append(pattern)
            
            # 计算置信度
            confidence = self.calculate_confidence(matches, len(patterns))
            
            if confidence > 0:
                intent_scores[intent_name] = {
                    'confidence': confidence,
                    'matches': matches,
                    'intent_code': self.intents[intent_name]
                }
        
        # 根据上下文调整分数
        if context:
            intent_scores = self._adjust_scores_by_context(intent_scores, context)
        
        # 选择最高分的意图
        if intent_scores:
            best_intent = max(intent_scores.items(), key=lambda x: x[1]['confidence'])
            intent_name, intent_data = best_intent
            
            return {
                'intent': intent_name,
                'intent_code': intent_data['intent_code'],
                'confidence': intent_data['confidence'],
                'matches': intent_data['matches'],
                'keywords': keywords,
                'all_scores': intent_scores,
                'processed_text': processed_text
            }
        
        # 未识别到明确意图
        return {
            'intent': 'unknown',
            'intent_code': 0,
            'confidence': 0.0,
            'matches': [],
            'keywords': keywords,
            'all_scores': {},
            'processed_text': processed_text
        }
    
    def _adjust_scores_by_context(self, intent_scores: Dict, context: Dict) -> Dict:
        """
        根据上下文调整意图分数
        
        Args:
            intent_scores: 原始意图分数
            context: 上下文信息
            
        Returns:
            dict: 调整后的意图分数
        """
        age_group = context.get('age_group', '')
        child_age_months = context.get('age_months', 0)
        
        # 根据年龄段调整分数
        if age_group == '0-6':
            # 0-6岁更关注营养喂养、安全预防、睡眠习惯
            boost_intents = ['nutrition_feeding', 'safety_prevention', 'sleep_habits', 'growth_development']
            reduce_intents = ['learning_education', 'puberty_changes', 'social_skills']
        elif age_group == '6-12':
            # 6-12岁更关注学习教育、社交技能、行为心理
            boost_intents = ['learning_education', 'social_skills', 'behavior_psychology']
            reduce_intents = ['nutrition_feeding', 'puberty_changes']
        elif age_group == '12-18':
            # 12-18岁更关注青春期变化、心理健康、独立性
            boost_intents = ['puberty_changes', 'behavior_psychology', 'parent_guidance']
            reduce_intents = ['nutrition_feeding', 'sleep_habits']
        else:
            boost_intents = []
            reduce_intents = []
        
        # 应用调整
        for intent_name in intent_scores:
            if intent_name in boost_intents:
                intent_scores[intent_name]['confidence'] *= 1.2
            elif intent_name in reduce_intents:
                intent_scores[intent_name]['confidence'] *= 0.8
        
        # 确保置信度不超过1.0
        for intent_name in intent_scores:
            intent_scores[intent_name]['confidence'] = min(
                intent_scores[intent_name]['confidence'], 1.0
            )
        
        return intent_scores
    
    def get_intent_name(self, intent_code: int) -> str:
        """
        根据意图编码获取意图名称
        
        Args:
            intent_code: 意图编码
            
        Returns:
            str: 意图名称
        """
        for name, code in self.intents.items():
            if code == intent_code:
                return name
        return 'unknown'
    
    def get_intent_description(self, intent_name: str) -> str:
        """
        获取意图的中文描述
        
        Args:
            intent_name: 意图名称
            
        Returns:
            str: 中文描述
        """
        descriptions = {
            'growth_development': '生长发育咨询',
            'nutrition_feeding': '营养喂养',
            'behavior_psychology': '行为心理',
            'safety_prevention': '安全预防',
            'learning_education': '学习教育',
            'sleep_habits': '睡眠习惯',
            'social_skills': '社交技能',
            'puberty_changes': '青春期变化',
            'parent_guidance': '家长指导',
            'emergency_child': '儿童紧急情况',
            'unknown': '未知意图'
        }
        return descriptions.get(intent_name, '未知意图')
    
    def is_emergency_intent(self, intent_name: str) -> bool:
        """
        判断是否为紧急意图
        
        Args:
            intent_name: 意图名称
            
        Returns:
            bool: 是否为紧急意图
        """
        return intent_name == 'emergency_child'
    
    def get_age_appropriate_intents(self, age_group: str) -> List[str]:
        """
        获取适合特定年龄段的意图列表
        
        Args:
            age_group: 年龄段
            
        Returns:
            list: 适合的意图列表
        """
        if age_group == '0-6':
            return [
                'growth_development', 'nutrition_feeding', 'behavior_psychology',
                'safety_prevention', 'sleep_habits', 'parent_guidance', 'emergency_child'
            ]
        elif age_group == '6-12':
            return [
                'growth_development', 'behavior_psychology', 'safety_prevention',
                'learning_education', 'sleep_habits', 'social_skills',
                'parent_guidance', 'emergency_child'
            ]
        elif age_group == '12-18':
            return [
                'growth_development', 'behavior_psychology', 'safety_prevention',
                'learning_education', 'social_skills', 'puberty_changes',
                'parent_guidance', 'emergency_child'
            ]
        else:
            return list(self.intents.keys())
    
    def create_training_dataset(self) -> List[Dict]:
        """
        创建儿童健康问题的训练数据集
        
        Returns:
            list: 训练数据集
        """
        training_dataset = []
        
        # 生长发育相关训练数据
        growth_samples = [
            "我家宝宝8个月了，还不会坐，是不是发育迟缓？",
            "孩子身高比同龄人矮，需要补充什么营养吗？",
            "3岁孩子体重偏轻，怎么办？",
            "宝宝什么时候开始出牙是正常的？",
            "孩子12岁了还没有发育的迹象，正常吗？"
        ]
        
        for sample in growth_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'growth_development',
                'intent_code': self.intents['growth_development']
            })
        
        # 营养喂养相关训练数据
        nutrition_samples = [
            "6个月宝宝可以添加什么辅食？",
            "孩子挑食不爱吃蔬菜怎么办？",
            "宝宝对牛奶过敏，可以喝什么？",
            "孩子缺钙需要补充钙片吗？",
            "断奶后宝宝不爱喝奶粉怎么办？"
        ]
        
        for sample in nutrition_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'nutrition_feeding',
                'intent_code': self.intents['nutrition_feeding']
            })
        
        # 行为心理相关训练数据
        behavior_samples = [
            "孩子总是发脾气哭闹怎么办？",
            "3岁孩子很内向不爱说话，正常吗？",
            "孩子注意力不集中，是多动症吗？",
            "宝宝分离焦虑严重，怎么缓解？",
            "孩子胆小害怕，如何建立自信？"
        ]
        
        for sample in behavior_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'behavior_psychology',
                'intent_code': self.intents['behavior_psychology']
            })
        
        # 安全预防相关训练数据
        safety_samples = [
            "宝宝需要打哪些疫苗？",
            "孩子误食了清洁剂怎么办？",
            "如何预防孩子溺水？",
            "孩子被烫伤了应该怎么处理？",
            "怎么教孩子防范陌生人？"
        ]
        
        for sample in safety_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'safety_prevention',
                'intent_code': self.intents['safety_prevention']
            })
        
        # 学习教育相关训练数据
        learning_samples = [
            "孩子不爱学习怎么办？",
            "如何培养孩子的阅读兴趣？",
            "孩子数学成绩不好，怎么提高？",
            "怎么选择适合孩子的兴趣班？",
            "孩子不适应新学校怎么办？"
        ]
        
        for sample in learning_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'learning_education',
                'intent_code': self.intents['learning_education']
            })
        
        # 睡眠习惯相关训练数据
        sleep_samples = [
            "宝宝晚上不睡觉怎么办？",
            "孩子总是做噩梦，怎么缓解？",
            "几岁的孩子需要午睡？",
            "孩子睡觉打鼾正常吗？",
            "怎么建立良好的睡眠习惯？"
        ]
        
        for sample in sleep_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'sleep_habits',
                'intent_code': self.intents['sleep_habits']
            })
        
        # 社交技能相关训练数据
        social_samples = [
            "孩子不会分享玩具怎么办？",
            "怎么教孩子与人交往？",
            "孩子在学校没有朋友，怎么帮助他？",
            "如何培养孩子的团队合作能力？",
            "孩子太内向不爱说话怎么办？"
        ]
        
        for sample in social_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'social_skills',
                'intent_code': self.intents['social_skills']
            })
        
        # 青春期变化相关训练数据
        puberty_samples = [
            "孩子进入青春期很叛逆怎么办？",
            "如何与青春期的孩子沟通？",
            "女儿来月经了，需要注意什么？",
            "儿子开始变声了，这正常吗？",
            "怎么给孩子进行性教育？"
        ]
        
        for sample in puberty_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'puberty_changes',
                'intent_code': self.intents['puberty_changes']
            })
        
        # 家长指导相关训练数据
        guidance_samples = [
            "怎么建立良好的亲子关系？",
            "孩子犯错了应该怎么教育？",
            "如何平衡工作和陪伴孩子？",
            "怎么给孩子设立规矩？",
            "如何鼓励孩子建立自信？"
        ]
        
        for sample in guidance_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'parent_guidance',
                'intent_code': self.intents['parent_guidance']
            })
        
        # 紧急情况相关训练数据
        emergency_samples = [
            "孩子发高烧39度怎么办？",
            "宝宝呼吸困难，很急！",
            "孩子摔倒头部出血了！",
            "宝宝误食了药片，怎么办？",
            "孩子过敏反应很严重！"
        ]
        
        for sample in emergency_samples:
            training_dataset.append({
                'text': sample,
                'intent': 'emergency_child',
                'intent_code': self.intents['emergency_child']
            })
        
        return training_dataset
    
    def evaluate_accuracy(self, test_data: List[Dict]) -> Dict[str, float]:
        """
        评估意图识别准确性
        
        Args:
            test_data: 测试数据集
            
        Returns:
            dict: 评估结果
        """
        if not test_data:
            return {'accuracy': 0.0, 'total': 0, 'correct': 0}
        
        correct_predictions = 0
        total_predictions = len(test_data)
        
        intent_stats = {}
        
        for item in test_data:
            text = item['text']
            expected_intent = item['intent']
            
            # 进行意图识别
            result = self.recognize_intent(text)
            predicted_intent = result['intent']
            
            # 统计结果
            if expected_intent not in intent_stats:
                intent_stats[expected_intent] = {'total': 0, 'correct': 0}
            
            intent_stats[expected_intent]['total'] += 1
            
            if predicted_intent == expected_intent:
                correct_predictions += 1
                intent_stats[expected_intent]['correct'] += 1
        
        # 计算各意图的准确率
        for intent in intent_stats:
            total = intent_stats[intent]['total']
            correct = intent_stats[intent]['correct']
            intent_stats[intent]['accuracy'] = correct / total if total > 0 else 0.0
        
        return {
            'accuracy': correct_predictions / total_predictions,
            'total': total_predictions,
            'correct': correct_predictions,
            'intent_stats': intent_stats
        }