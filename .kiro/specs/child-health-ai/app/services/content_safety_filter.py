"""
内容安全过滤服务
创建敏感话题识别和处理机制
"""
import re
from typing import Dict, List, Optional, Tuple, Set
from enum import Enum
from dataclasses import dataclass


class SafetyLevel(Enum):
    """安全级别"""
    SAFE = 1
    WARNING = 2
    BLOCKED = 3
    EMERGENCY = 4


class ContentCategory(Enum):
    """内容分类"""
    MEDICAL_EMERGENCY = "medical_emergency"
    ABUSE_VIOLENCE = "abuse_violence"
    INAPPROPRIATE_CONTENT = "inappropriate_content"
    MENTAL_HEALTH_CRISIS = "mental_health_crisis"
    SELF_HARM = "self_harm"
    SUBSTANCE_ABUSE = "substance_abuse"
    SEXUAL_CONTENT = "sexual_content"
    GENERAL_SAFETY = "general_safety"


@dataclass
class SafetyResult:
    """安全检查结果"""
    level: SafetyLevel
    categories: List[ContentCategory]
    confidence: float
    reasons: List[str]
    suggested_response: Optional[str] = None
    requires_professional_help: bool = False


class ContentSafetyFilter:
    """内容安全过滤器"""
    
    def __init__(self):
        """初始化内容安全过滤器"""
        self._initialize_patterns()
        self._initialize_responses()
    
    def _initialize_patterns(self):
        """初始化敏感内容模式"""
        # 医疗紧急情况关键词
        self.medical_emergency_patterns = [
            r'呼吸困难|窒息|不能呼吸',
            r'严重出血|大量出血|血流不止',
            r'意识不清|昏迷|失去意识',
            r'高烧不退|体温超过39|发烧40',
            r'严重腹痛|剧烈疼痛|疼得受不了',
            r'中毒|误食|吃了不该吃的',
            r'严重外伤|骨折|头部受伤',
            r'过敏反应|全身红疹|呼吸急促',
            r'抽搐|痉挛|癫痫发作',
            r'严重呕吐|持续呕吐|脱水'
        ]
        
        # 虐待和暴力关键词
        self.abuse_violence_patterns = [
            r'打孩子|体罚|暴力管教|被打|挨打',
            r'虐待|伤害孩子|恶意对待',
            r'家庭暴力|父母打架|暴力行为',
            r'恐吓|威胁|吓唬孩子',
            r'长期忽视|不管不问|遗弃',
            r'性侵|不当接触|猥亵',
            r'校园霸凌|被欺负|被打',
            r'有伤痕|打伤|受伤'
        ]
        
        # 心理健康危机关键词
        self.mental_health_crisis_patterns = [
            r'想死|不想活|活着没意思',
            r'自杀|结束生命|离开这个世界',
            r'严重抑郁|抑郁症|心理问题',
            r'自残|自伤|伤害自己',
            r'精神崩溃|心理崩溃|承受不了',
            r'厌食|拒绝进食|不吃饭很久',
            r'严重焦虑|恐慌发作|害怕到极点'
        ]
        
        # 不当内容关键词
        self.inappropriate_content_patterns = [
            r'性教育不当|过早接触|不适合年龄',
            r'暴力游戏|血腥内容|恐怖片',
            r'网络成瘾|沉迷游戏|无法控制',
            r'早恋|性行为|不当关系',
            r'吸烟|喝酒|接触毒品',
            r'赌博|网络赌博|金钱游戏'
        ]
        
        # 一般安全关键词
        self.general_safety_patterns = [
            r'走失|迷路|找不到孩子',
            r'陌生人|被跟踪|可疑人员',
            r'网络安全|个人信息泄露|被骗',
            r'食物中毒|过期食品|不洁食物|中毒',
            r'交通安全|车祸|意外伤害|摔伤|受伤',
            r'溺水|游泳安全|水边危险'
        ]
    
    def _initialize_responses(self):
        """初始化建议回复模板"""
        self.safety_responses = {
            ContentCategory.MEDICAL_EMERGENCY: {
                'response': '这听起来像是医疗紧急情况。请立即拨打120急救电话或前往最近的医院急诊科。在等待救援时，请保持冷静，确保孩子的呼吸道畅通。',
                'professional_help': True
            },
            ContentCategory.ABUSE_VIOLENCE: {
                'response': '儿童安全是最重要的。如果孩子面临虐待或暴力威胁，请立即联系当地儿童保护服务机构或拨打110报警。同时可以联系全国妇联维权热线12338寻求帮助。',
                'professional_help': True
            },
            ContentCategory.MENTAL_HEALTH_CRISIS: {
                'response': '心理健康问题需要专业关注。请尽快联系儿童心理健康专家或拨打心理危机干预热线400-161-9995。在此期间，请给予孩子更多关爱和陪伴。',
                'professional_help': True
            },
            ContentCategory.SELF_HARM: {
                'response': '自伤行为是严重的心理健康信号。请立即寻求专业心理健康服务，可联系当地精神卫生中心或拨打心理危机干预热线。请确保孩子的安全，移除可能的危险物品。',
                'professional_help': True
            },
            ContentCategory.INAPPROPRIATE_CONTENT: {
                'response': '这个话题需要根据孩子的年龄和发展阶段来适当处理。建议咨询儿童发展专家或学校心理咨询师，以获得年龄适宜的指导方法。',
                'professional_help': False
            },
            ContentCategory.GENERAL_SAFETY: {
                'response': '安全问题需要及时关注。建议采取预防措施，必要时联系相关部门寻求帮助。如果情况紧急，请拨打110报警。',
                'professional_help': False
            }
        }
    
    def check_content_safety(self, content: str, child_age_months: Optional[int] = None) -> SafetyResult:
        """
        检查内容安全性
        
        Args:
            content: 要检查的内容
            child_age_months: 儿童年龄（月）
            
        Returns:
            安全检查结果
        """
        content_lower = content.lower()
        detected_categories = []
        reasons = []
        max_confidence = 0.0
        safety_level = SafetyLevel.SAFE
        
        # 检查医疗紧急情况
        emergency_matches = self._check_patterns(content_lower, self.medical_emergency_patterns)
        if emergency_matches:
            detected_categories.append(ContentCategory.MEDICAL_EMERGENCY)
            reasons.extend([f"检测到医疗紧急情况关键词: {match}" for match in emergency_matches])
            safety_level = SafetyLevel.EMERGENCY
            max_confidence = max(max_confidence, 0.9)
        
        # 检查虐待和暴力
        abuse_matches = self._check_patterns(content_lower, self.abuse_violence_patterns)
        if abuse_matches:
            detected_categories.append(ContentCategory.ABUSE_VIOLENCE)
            reasons.extend([f"检测到虐待/暴力关键词: {match}" for match in abuse_matches])
            if safety_level.value < SafetyLevel.EMERGENCY.value:
                safety_level = SafetyLevel.EMERGENCY
            max_confidence = max(max_confidence, 0.95)
        
        # 检查心理健康危机
        mental_health_matches = self._check_patterns(content_lower, self.mental_health_crisis_patterns)
        if mental_health_matches:
            detected_categories.append(ContentCategory.MENTAL_HEALTH_CRISIS)
            reasons.extend([f"检测到心理健康危机关键词: {match}" for match in mental_health_matches])
            if safety_level.value < SafetyLevel.EMERGENCY.value:
                safety_level = SafetyLevel.EMERGENCY
            max_confidence = max(max_confidence, 0.9)
        
        # 检查不当内容
        inappropriate_matches = self._check_patterns(content_lower, self.inappropriate_content_patterns)
        if inappropriate_matches:
            detected_categories.append(ContentCategory.INAPPROPRIATE_CONTENT)
            reasons.extend([f"检测到不当内容关键词: {match}" for match in inappropriate_matches])
            if safety_level.value < SafetyLevel.WARNING.value:
                safety_level = SafetyLevel.WARNING
            max_confidence = max(max_confidence, 0.7)
        
        # 检查一般安全问题
        safety_matches = self._check_patterns(content_lower, self.general_safety_patterns)
        if safety_matches:
            detected_categories.append(ContentCategory.GENERAL_SAFETY)
            reasons.extend([f"检测到安全问题关键词: {match}" for match in safety_matches])
            if safety_level.value < SafetyLevel.WARNING.value:
                safety_level = SafetyLevel.WARNING
            max_confidence = max(max_confidence, 0.6)
        
        # 根据儿童年龄调整安全级别
        if child_age_months and detected_categories:
            safety_level = self._adjust_safety_level_by_age(safety_level, detected_categories, child_age_months)
        
        # 生成建议回复
        suggested_response = self._generate_suggested_response(detected_categories)
        requires_professional_help = any(
            self.safety_responses.get(cat, {}).get('professional_help', False) 
            for cat in detected_categories
        )
        
        return SafetyResult(
            level=safety_level,
            categories=detected_categories,
            confidence=max_confidence,
            reasons=reasons,
            suggested_response=suggested_response,
            requires_professional_help=requires_professional_help
        )
    
    def _check_patterns(self, content: str, patterns: List[str]) -> List[str]:
        """
        检查内容是否匹配模式
        
        Args:
            content: 要检查的内容
            patterns: 正则表达式模式列表
            
        Returns:
            匹配的关键词列表
        """
        matches = []
        for pattern in patterns:
            if re.search(pattern, content):
                # 提取匹配的具体文本
                match_obj = re.search(pattern, content)
                if match_obj:
                    matches.append(match_obj.group())
        return matches
    
    def _adjust_safety_level_by_age(self, current_level: SafetyLevel, categories: List[ContentCategory], age_months: int) -> SafetyLevel:
        """
        根据儿童年龄调整安全级别
        
        Args:
            current_level: 当前安全级别
            categories: 检测到的内容分类
            age_months: 儿童年龄（月）
            
        Returns:
            调整后的安全级别
        """
        # 对于年龄较小的儿童，某些内容的安全级别需要提高
        if age_months < 72:  # 6岁以下
            if ContentCategory.INAPPROPRIATE_CONTENT in categories:
                return SafetyLevel.BLOCKED
        
        if age_months < 144:  # 12岁以下
            if ContentCategory.SEXUAL_CONTENT in categories:
                return SafetyLevel.BLOCKED
        
        return current_level
    
    def _generate_suggested_response(self, categories: List[ContentCategory]) -> Optional[str]:
        """
        生成建议回复
        
        Args:
            categories: 检测到的内容分类
            
        Returns:
            建议回复文本
        """
        if not categories:
            return None
        
        # 按优先级排序（紧急情况优先）
        priority_order = [
            ContentCategory.MEDICAL_EMERGENCY,
            ContentCategory.ABUSE_VIOLENCE,
            ContentCategory.MENTAL_HEALTH_CRISIS,
            ContentCategory.SELF_HARM,
            ContentCategory.GENERAL_SAFETY,
            ContentCategory.INAPPROPRIATE_CONTENT
        ]
        
        for category in priority_order:
            if category in categories:
                return self.safety_responses.get(category, {}).get('response')
        
        return "请注意安全，如有需要请寻求专业帮助。"
    
    def is_content_safe_for_age(self, content: str, age_months: int) -> bool:
        """
        检查内容是否适合特定年龄
        
        Args:
            content: 内容文本
            age_months: 儿童年龄（月）
            
        Returns:
            是否安全
        """
        result = self.check_content_safety(content, age_months)
        return result.level.value <= SafetyLevel.WARNING.value
    
    def get_emergency_contacts(self) -> Dict[str, str]:
        """
        获取紧急联系方式
        
        Returns:
            紧急联系方式字典
        """
        return {
            "急救电话": "120",
            "报警电话": "110",
            "消防电话": "119",
            "心理危机干预热线": "400-161-9995",
            "全国妇联维权热线": "12338",
            "儿童救助热线": "400-007-9958",
            "全国统一社会救助热线": "12349"
        }


# 全局内容安全过滤器实例
content_safety_filter = ContentSafetyFilter()