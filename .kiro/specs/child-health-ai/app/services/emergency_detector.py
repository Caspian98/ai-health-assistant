"""
紧急情况自动识别系统
实现紧急情况的自动识别和处理
"""
import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
from datetime import datetime


class EmergencyType(Enum):
    """紧急情况类型"""
    MEDICAL_CRITICAL = "medical_critical"      # 危及生命的医疗紧急情况
    MEDICAL_URGENT = "medical_urgent"          # 紧急医疗情况
    SAFETY_IMMEDIATE = "safety_immediate"      # 立即安全威胁
    ABUSE_SUSPECTED = "abuse_suspected"        # 疑似虐待
    MENTAL_HEALTH_CRISIS = "mental_health_crisis"  # 心理健康危机
    POISONING = "poisoning"                    # 中毒
    ACCIDENT_SEVERE = "accident_severe"        # 严重意外


class EmergencyPriority(Enum):
    """紧急程度"""
    CRITICAL = 1    # 危急 - 立即需要专业医疗救助
    HIGH = 2        # 高 - 需要尽快医疗关注
    MEDIUM = 3      # 中 - 需要医疗咨询
    LOW = 4         # 低 - 需要关注但不紧急


@dataclass
class EmergencyAlert:
    """紧急情况警报"""
    emergency_type: EmergencyType
    priority: EmergencyPriority
    confidence: float
    detected_keywords: List[str]
    immediate_actions: List[str]
    emergency_contacts: List[str]
    medical_disclaimer: str
    timestamp: datetime


class EmergencyDetector:
    """紧急情况检测器"""
    
    def __init__(self):
        """初始化紧急情况检测器"""
        self._initialize_emergency_patterns()
        self._initialize_response_templates()
    
    def _initialize_emergency_patterns(self):
        """初始化紧急情况模式"""
        # 危及生命的医疗紧急情况
        self.critical_medical_patterns = {
            'breathing': [
                r'不能呼吸|呼吸困难|窒息|喘不过气',
                r'呼吸停止|没有呼吸|呼吸微弱',
                r'气管堵塞|异物卡喉|被卡住'
            ],
            'consciousness': [
                r'失去意识|昏迷|不省人事|叫不醒',
                r'意识模糊|神志不清|反应迟钝',
                r'晕倒|昏厥|突然倒下'
            ],
            'bleeding': [
                r'大量出血|血流不止|严重出血',
                r'动脉出血|喷血|血流如注',
                r'内出血|吐血|便血严重'
            ],
            'cardiac': [
                r'心脏停止|没有心跳|心跳微弱',
                r'胸痛剧烈|心脏病发作|心绞痛',
                r'心律不齐严重|心跳过快过慢'
            ]
        }
        
        # 紧急医疗情况
        self.urgent_medical_patterns = {
            'high_fever': [
                r'高烧不退|体温超过39|发烧40度',
                r'持续高热|烧到40|高热惊厥',
                r'发烧抽搐|热性惊厥|高热不下'
            ],
            'severe_pain': [
                r'剧烈疼痛|疼得受不了|痛得打滚',
                r'严重腹痛|肚子剧痛|腹部绞痛',
                r'头痛欲裂|头疼得厉害|剧烈头痛'
            ],
            'allergic_reaction': [
                r'严重过敏|过敏反应|全身红疹',
                r'呼吸急促过敏|过敏性休克|过敏肿胀',
                r'食物过敏严重|药物过敏|过敏窒息'
            ],
            'seizures': [
                r'抽搐|痉挛|癫痫发作',
                r'全身抽动|四肢抽搐|口吐白沫',
                r'意识丧失抽搐|突然抽搐|持续抽搐'
            ]
        }
        
        # 中毒情况
        self.poisoning_patterns = [
            r'中毒|误食|吃了不该吃的',
            r'食物中毒|药物中毒|化学中毒',
            r'误服|误吞|吃错药',
            r'农药中毒|清洁剂中毒|有毒物质',
            r'一氧化碳中毒|煤气中毒|气体中毒'
        ]
        
        # 严重意外伤害
        self.severe_accident_patterns = [
            r'严重外伤|重伤|严重受伤',
            r'骨折|断骨|骨头断了',
            r'头部受伤|脑外伤|头部撞击',
            r'脊椎受伤|颈椎损伤|背部重伤',
            r'烧伤严重|大面积烧伤|深度烧伤',
            r'溺水|差点淹死|水中窒息',
            r'触电|电击|被电到',
            r'车祸|交通事故|被车撞'
        ]
        
        # 疑似虐待
        self.abuse_patterns = [
            r'被打|挨打|暴力对待|被家长打',
            r'虐待|伤害孩子|恶意伤害',
            r'家庭暴力|父母打孩子|体罚过度',
            r'性侵|不当接触|猥亵',
            r'长期忽视|不给吃饭|故意饿着',
            r'恐吓威胁|精神虐待|言语暴力',
            r'有伤痕|打伤|受伤'
        ]
        
        # 心理健康危机
        self.mental_health_crisis_patterns = [
            r'想死|不想活了|想自杀',
            r'活着没意思|不想活下去|想结束生命',
            r'自残|自伤|伤害自己',
            r'割腕|自杀行为|想跳楼',
            r'严重抑郁|抑郁症发作|心理崩溃',
            r'精神崩溃|承受不了|想逃避一切'
        ]
    
    def _initialize_response_templates(self):
        """初始化应急响应模板"""
        self.emergency_responses = {
            EmergencyType.MEDICAL_CRITICAL: {
                'immediate_actions': [
                    "立即拨打120急救电话",
                    "保持孩子呼吸道畅通",
                    "如果孩子失去意识，检查呼吸和脉搏",
                    "不要移动孩子，除非有立即危险",
                    "准备好孩子的基本信息和病史"
                ],
                'emergency_contacts': ["120", "就近医院急诊科"],
                'medical_disclaimer': "这是紧急医疗情况，请立即寻求专业医疗救助。以上建议不能替代专业医疗诊断和治疗。"
            },
            EmergencyType.MEDICAL_URGENT: {
                'immediate_actions': [
                    "尽快联系医生或前往医院",
                    "记录症状的详细情况",
                    "准备孩子的病历和用药记录",
                    "保持冷静，安抚孩子情绪"
                ],
                'emergency_contacts': ["120", "儿科急诊", "家庭医生"],
                'medical_disclaimer': "请尽快寻求专业医疗建议。以上信息仅供参考，不能替代医生的专业诊断。"
            },
            EmergencyType.POISONING: {
                'immediate_actions': [
                    "立即拨打120或中毒急救热线",
                    "保留可能的中毒物质样本",
                    "不要催吐，除非医生明确指示",
                    "记录中毒时间和可能的毒物",
                    "保持孩子清醒，监测生命体征"
                ],
                'emergency_contacts': ["120", "中毒控制中心"],
                'medical_disclaimer': "中毒情况需要立即专业医疗处理。请勿自行处理，以免加重病情。"
            },
            EmergencyType.ABUSE_SUSPECTED: {
                'immediate_actions': [
                    "确保孩子的即时安全",
                    "联系儿童保护服务机构",
                    "如有立即危险，拨打110报警",
                    "记录相关证据和情况",
                    "寻求专业心理支持"
                ],
                'emergency_contacts': ["110", "12338妇联热线", "儿童保护热线"],
                'medical_disclaimer': "儿童安全是最重要的。请立即联系相关保护机构和执法部门。"
            },
            EmergencyType.MENTAL_HEALTH_CRISIS: {
                'immediate_actions': [
                    "不要让孩子独处",
                    "移除可能的危险物品",
                    "联系心理危机干预热线",
                    "寻求专业心理健康服务",
                    "给予孩子情感支持和理解"
                ],
                'emergency_contacts': ["400-161-9995心理危机热线", "精神卫生中心"],
                'medical_disclaimer': "心理健康危机需要专业干预。请立即寻求心理健康专家的帮助。"
            },
            EmergencyType.ACCIDENT_SEVERE: {
                'immediate_actions': [
                    "立即拨打120急救电话",
                    "不要移动孩子，除非有立即危险",
                    "检查孩子的意识和呼吸",
                    "控制出血，但不要移除深入的异物",
                    "保持孩子温暖，防止休克"
                ],
                'emergency_contacts': ["120", "就近医院急诊科"],
                'medical_disclaimer': "严重外伤需要立即专业医疗救助。请勿自行处理，以免加重伤情。"
            }
        }
    
    def detect_emergency(self, content: str, child_age_months: Optional[int] = None) -> Optional[EmergencyAlert]:
        """
        检测紧急情况
        
        Args:
            content: 要检测的内容
            child_age_months: 儿童年龄（月）
            
        Returns:
            紧急情况警报，如果没有检测到紧急情况则返回None
        """
        content_lower = content.lower()
        detected_emergencies = []
        
        # 检测危及生命的医疗紧急情况
        critical_matches = self._check_critical_medical(content_lower)
        if critical_matches:
            detected_emergencies.append({
                'type': EmergencyType.MEDICAL_CRITICAL,
                'priority': EmergencyPriority.CRITICAL,
                'confidence': 0.95,
                'keywords': critical_matches
            })
        
        # 检测中毒情况
        poisoning_matches = self._check_patterns(content_lower, self.poisoning_patterns)
        if poisoning_matches:
            detected_emergencies.append({
                'type': EmergencyType.POISONING,
                'priority': EmergencyPriority.CRITICAL,
                'confidence': 0.9,
                'keywords': poisoning_matches
            })
        
        # 检测严重意外伤害
        accident_matches = self._check_patterns(content_lower, self.severe_accident_patterns)
        if accident_matches:
            detected_emergencies.append({
                'type': EmergencyType.ACCIDENT_SEVERE,
                'priority': EmergencyPriority.CRITICAL,
                'confidence': 0.85,
                'keywords': accident_matches
            })
        
        # 检测疑似虐待
        abuse_matches = self._check_patterns(content_lower, self.abuse_patterns)
        if abuse_matches:
            detected_emergencies.append({
                'type': EmergencyType.ABUSE_SUSPECTED,
                'priority': EmergencyPriority.HIGH,
                'confidence': 0.8,
                'keywords': abuse_matches
            })
        
        # 检测心理健康危机
        mental_health_matches = self._check_patterns(content_lower, self.mental_health_crisis_patterns)
        if mental_health_matches:
            detected_emergencies.append({
                'type': EmergencyType.MENTAL_HEALTH_CRISIS,
                'priority': EmergencyPriority.HIGH,
                'confidence': 0.85,
                'keywords': mental_health_matches
            })
        
        # 检测紧急医疗情况
        urgent_matches = self._check_urgent_medical(content_lower)
        if urgent_matches:
            detected_emergencies.append({
                'type': EmergencyType.MEDICAL_URGENT,
                'priority': EmergencyPriority.HIGH,
                'confidence': 0.8,
                'keywords': urgent_matches
            })
        
        # 如果检测到紧急情况，返回最高优先级的
        if detected_emergencies:
            # 按优先级排序
            detected_emergencies.sort(key=lambda x: x['priority'].value)
            top_emergency = detected_emergencies[0]
            
            response_template = self.emergency_responses.get(top_emergency['type'])
            
            return EmergencyAlert(
                emergency_type=top_emergency['type'],
                priority=top_emergency['priority'],
                confidence=top_emergency['confidence'],
                detected_keywords=top_emergency['keywords'],
                immediate_actions=response_template['immediate_actions'] if response_template else [],
                emergency_contacts=response_template['emergency_contacts'] if response_template else [],
                medical_disclaimer=response_template['medical_disclaimer'] if response_template else "",
                timestamp=datetime.now()
            )
        
        return None
    
    def _check_critical_medical(self, content: str) -> List[str]:
        """检查危及生命的医疗紧急情况"""
        matches = []
        for category, patterns in self.critical_medical_patterns.items():
            category_matches = self._check_patterns(content, patterns)
            matches.extend(category_matches)
        return matches
    
    def _check_urgent_medical(self, content: str) -> List[str]:
        """检查紧急医疗情况"""
        matches = []
        for category, patterns in self.urgent_medical_patterns.items():
            category_matches = self._check_patterns(content, patterns)
            matches.extend(category_matches)
        return matches
    
    def _check_patterns(self, content: str, patterns: List[str]) -> List[str]:
        """检查内容是否匹配模式"""
        matches = []
        for pattern in patterns:
            if re.search(pattern, content):
                match_obj = re.search(pattern, content)
                if match_obj:
                    matches.append(match_obj.group())
        return matches
    
    def is_emergency_situation(self, content: str) -> bool:
        """
        判断是否为紧急情况
        
        Args:
            content: 要检测的内容
            
        Returns:
            是否为紧急情况
        """
        alert = self.detect_emergency(content)
        return alert is not None and alert.priority in [EmergencyPriority.CRITICAL, EmergencyPriority.HIGH]
    
    def get_emergency_response(self, emergency_type: EmergencyType) -> Dict:
        """
        获取紧急情况应对方案
        
        Args:
            emergency_type: 紧急情况类型
            
        Returns:
            应对方案字典
        """
        return self.emergency_responses.get(emergency_type, {})


# 全局紧急情况检测器实例
emergency_detector = EmergencyDetector()