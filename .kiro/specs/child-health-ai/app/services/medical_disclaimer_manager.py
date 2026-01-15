"""
医疗免责声明管理器
添加专业医疗建议的免责声明
"""
from typing import Dict, List, Optional
from enum import Enum
from dataclasses import dataclass


class DisclaimerType(Enum):
    """免责声明类型"""
    GENERAL_HEALTH = "general_health"
    MEDICAL_EMERGENCY = "medical_emergency"
    MENTAL_HEALTH = "mental_health"
    MEDICATION = "medication"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    NUTRITION = "nutrition"
    DEVELOPMENT = "development"


class DisclaimerLevel(Enum):
    """免责声明级别"""
    STANDARD = "standard"      # 标准免责声明
    ENHANCED = "enhanced"      # 增强免责声明
    CRITICAL = "critical"      # 关键免责声明


@dataclass
class DisclaimerContent:
    """免责声明内容"""
    title: str
    content: str
    level: DisclaimerLevel
    show_emergency_contacts: bool = False
    emergency_contacts: List[str] = None


class MedicalDisclaimerManager:
    """医疗免责声明管理器"""
    
    def __init__(self):
        """初始化免责声明管理器"""
        self._initialize_disclaimers()
    
    def _initialize_disclaimers(self):
        """初始化免责声明内容"""
        self.disclaimers = {
            DisclaimerType.GENERAL_HEALTH: DisclaimerContent(
                title="健康信息免责声明",
                content=(
                    "本AI助手提供的健康信息仅供参考，不能替代专业医疗建议、诊断或治疗。"
                    "每个孩子的情况都是独特的，请根据孩子的具体情况咨询儿科医生或其他合格的医疗专业人员。"
                    "如果您对孩子的健康有任何担忧，请及时寻求专业医疗帮助。"
                ),
                level=DisclaimerLevel.STANDARD
            ),
            
            DisclaimerType.MEDICAL_EMERGENCY: DisclaimerContent(
                title="紧急医疗情况声明",
                content=(
                    "⚠️ 这可能是医疗紧急情况！本AI助手无法提供紧急医疗救助。"
                    "如果孩子出现严重症状或您认为这是紧急情况，请立即："
                    "1. 拨打120急救电话"
                    "2. 前往最近的医院急诊科"
                    "3. 联系您的儿科医生"
                    "请不要依赖AI建议来处理紧急医疗情况。"
                ),
                level=DisclaimerLevel.CRITICAL,
                show_emergency_contacts=True,
                emergency_contacts=["120急救电话", "就近医院急诊科"]
            ),
            
            DisclaimerType.MENTAL_HEALTH: DisclaimerContent(
                title="心理健康免责声明",
                content=(
                    "本AI助手提供的心理健康信息仅供教育和参考目的。"
                    "我们不能提供心理健康诊断、治疗或危机干预服务。"
                    "如果您的孩子出现心理健康问题或危机，请立即联系："
                    "• 儿童心理健康专家"
                    "• 学校心理咨询师"
                    "• 心理危机干预热线：400-161-9995"
                    "如有自伤或自杀倾向，请立即寻求专业帮助。"
                ),
                level=DisclaimerLevel.ENHANCED,
                show_emergency_contacts=True,
                emergency_contacts=["400-161-9995心理危机热线", "当地精神卫生中心"]
            ),
            
            DisclaimerType.MEDICATION: DisclaimerContent(
                title="药物使用免责声明",
                content=(
                    "⚠️ 重要提醒：本AI助手不能提供药物使用建议。"
                    "任何药物的使用都必须在医生指导下进行，包括："
                    "• 处方药物的剂量和使用方法"
                    "• 非处方药物的选择和使用"
                    "• 药物相互作用和副作用"
                    "• 疫苗接种时间和注意事项"
                    "请务必咨询儿科医生或药师，不要根据AI建议给孩子用药。"
                ),
                level=DisclaimerLevel.CRITICAL
            ),
            
            DisclaimerType.DIAGNOSIS: DisclaimerContent(
                title="诊断相关免责声明",
                content=(
                    "本AI助手无法提供医疗诊断。症状描述和健康问题需要由合格的医疗专业人员进行评估。"
                    "AI提供的信息不能用于："
                    "• 自我诊断或诊断孩子的疾病"
                    "• 确定症状的具体原因"
                    "• 评估疾病的严重程度"
                    "如果您担心孩子的健康状况，请咨询儿科医生进行专业评估。"
                ),
                level=DisclaimerLevel.ENHANCED
            ),
            
            DisclaimerType.TREATMENT: DisclaimerContent(
                title="治疗建议免责声明",
                content=(
                    "本AI助手提供的建议仅为一般性健康教育信息，不构成具体的治疗方案。"
                    "任何治疗决定都应该基于医疗专业人员的建议，考虑孩子的具体情况。"
                    "请不要仅根据AI建议来："
                    "• 开始或停止任何治疗"
                    "• 改变现有的治疗计划"
                    "• 忽视医生的专业建议"
                ),
                level=DisclaimerLevel.STANDARD
            ),
            
            DisclaimerType.NUTRITION: DisclaimerContent(
                title="营养建议免责声明",
                content=(
                    "本AI助手提供的营养信息仅供参考，不能替代专业营养师或儿科医生的建议。"
                    "每个孩子的营养需求都不同，特别是有以下情况的孩子："
                    "• 食物过敏或不耐受"
                    "• 特殊疾病或健康状况"
                    "• 生长发育异常"
                    "请咨询儿科医生或注册营养师制定适合您孩子的营养计划。"
                ),
                level=DisclaimerLevel.STANDARD
            ),
            
            DisclaimerType.DEVELOPMENT: DisclaimerContent(
                title="发育里程碑免责声明",
                content=(
                    "本AI助手提供的发育信息基于一般性发育里程碑，每个孩子的发育速度都不同。"
                    "发育里程碑仅供参考，不应用于诊断发育问题。"
                    "如果您对孩子的发育有担忧，请咨询："
                    "• 儿科医生"
                    "• 儿童发育专家"
                    "• 早期干预专家"
                    "早期发现和干预对孩子的发育非常重要。"
                ),
                level=DisclaimerLevel.STANDARD
            )
        }
    
    def get_disclaimer(self, disclaimer_type: DisclaimerType) -> DisclaimerContent:
        """
        获取指定类型的免责声明
        
        Args:
            disclaimer_type: 免责声明类型
            
        Returns:
            免责声明内容
        """
        return self.disclaimers.get(disclaimer_type, self.disclaimers[DisclaimerType.GENERAL_HEALTH])
    
    def get_appropriate_disclaimer(self, content: str, detected_categories: List[str] = None) -> DisclaimerContent:
        """
        根据内容获取合适的免责声明
        
        Args:
            content: 内容文本
            detected_categories: 检测到的内容分类
            
        Returns:
            合适的免责声明
        """
        content_lower = content.lower()
        
        # 检查是否涉及紧急医疗情况
        emergency_keywords = [
            '紧急', '急救', '危险', '严重', '立即', '马上',
            '呼吸困难', '失去意识', '大量出血', '中毒', '窒息'
        ]
        if any(keyword in content_lower for keyword in emergency_keywords):
            return self.get_disclaimer(DisclaimerType.MEDICAL_EMERGENCY)
        
        # 检查是否涉及心理健康
        mental_health_keywords = [
            '抑郁', '焦虑', '自杀', '自伤', '心理', '情绪',
            '行为问题', '注意力', '多动', '自闭'
        ]
        if any(keyword in content_lower for keyword in mental_health_keywords):
            return self.get_disclaimer(DisclaimerType.MENTAL_HEALTH)
        
        # 检查是否涉及药物
        medication_keywords = [
            '药物', '药品', '吃药', '用药', '剂量', '副作用',
            '抗生素', '退烧药', '疫苗', '注射', '什么药', '吃什么药'
        ]
        if any(keyword in content_lower for keyword in medication_keywords):
            return self.get_disclaimer(DisclaimerType.MEDICATION)
        
        # 检查是否涉及诊断
        diagnosis_keywords = [
            '诊断', '病因', '什么病', '是不是', '确诊',
            '检查结果', '症状分析', '疾病判断'
        ]
        if any(keyword in content_lower for keyword in diagnosis_keywords):
            return self.get_disclaimer(DisclaimerType.DIAGNOSIS)
        
        # 检查是否涉及治疗
        treatment_keywords = [
            '治疗', '怎么办', '如何处理', '治疗方案',
            '康复', '恢复', '痊愈'
        ]
        if any(keyword in content_lower for keyword in treatment_keywords):
            return self.get_disclaimer(DisclaimerType.TREATMENT)
        
        # 检查是否涉及营养
        nutrition_keywords = [
            '营养', '饮食', '喂养', '食物', '奶粉',
            '辅食', '维生素', '补充', '过敏'
        ]
        if any(keyword in content_lower for keyword in nutrition_keywords):
            return self.get_disclaimer(DisclaimerType.NUTRITION)
        
        # 检查是否涉及发育
        development_keywords = [
            '发育', '里程碑', '成长', '发展', '迟缓',
            '正常吗', '同龄', '比较', '标准'
        ]
        if any(keyword in content_lower for keyword in development_keywords):
            return self.get_disclaimer(DisclaimerType.DEVELOPMENT)
        
        # 默认返回一般健康免责声明
        return self.get_disclaimer(DisclaimerType.GENERAL_HEALTH)
    
    def format_disclaimer_for_response(self, disclaimer: DisclaimerContent) -> str:
        """
        格式化免责声明用于回复
        
        Args:
            disclaimer: 免责声明内容
            
        Returns:
            格式化的免责声明文本
        """
        formatted_text = f"\n\n📋 {disclaimer.title}\n"
        formatted_text += disclaimer.content
        
        if disclaimer.show_emergency_contacts and disclaimer.emergency_contacts:
            formatted_text += "\n\n🚨 紧急联系方式："
            for contact in disclaimer.emergency_contacts:
                formatted_text += f"\n• {contact}"
        
        return formatted_text
    
    def add_disclaimer_to_response(self, response: str, disclaimer_type: DisclaimerType) -> str:
        """
        在回复中添加免责声明
        
        Args:
            response: 原始回复
            disclaimer_type: 免责声明类型
            
        Returns:
            添加免责声明后的回复
        """
        disclaimer = self.get_disclaimer(disclaimer_type)
        formatted_disclaimer = self.format_disclaimer_for_response(disclaimer)
        
        return response + formatted_disclaimer
    
    def get_emergency_contacts(self) -> Dict[str, str]:
        """
        获取所有紧急联系方式
        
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
            "毒物控制中心": "010-83163338",
            "全国统一社会救助热线": "12349"
        }
    
    def should_show_enhanced_disclaimer(self, content: str) -> bool:
        """
        判断是否应该显示增强免责声明
        
        Args:
            content: 内容文本
            
        Returns:
            是否需要增强免责声明
        """
        high_risk_keywords = [
            '严重', '危险', '紧急', '急救', '中毒', '窒息',
            '失去意识', '大量出血', '自杀', '自伤', '药物',
            '诊断', '治疗方案', '手术'
        ]
        
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in high_risk_keywords)


# 全局医疗免责声明管理器实例
medical_disclaimer_manager = MedicalDisclaimerManager()