"""
年龄段分类器模块

提供儿童年龄段分类和发展阶段识别功能
"""

from datetime import datetime, date
from typing import Dict, List, Optional
from enum import Enum


class AgeGroup(Enum):
    """年龄段枚举"""
    EARLY_CHILDHOOD = "0-6"  # 早期发展期 (0-72个月)
    SCHOOL_AGE = "6-12"      # 学龄期 (73-144个月)
    ADOLESCENCE = "12-18"    # 青春期 (145-216个月)


class DevelopmentStage(Enum):
    """发展阶段枚举"""
    INFANT = "infant"           # 婴儿期 (0-12个月)
    TODDLER = "toddler"         # 幼儿期 (13-36个月)
    PRESCHOOL = "preschool"     # 学龄前期 (37-72个月)
    SCHOOL_AGE = "school_age"   # 学龄期 (73-144个月)
    ADOLESCENCE = "adolescence" # 青春期 (145-216个月)


class AgeGroupClassifier:
    """年龄段分类器
    
    根据儿童年龄提供年龄段分类和发展阶段识别功能
    """
    
    def __init__(self):
        """初始化年龄段分类器"""
        # 年龄段边界定义（以月为单位）
        self.age_boundaries = {
            AgeGroup.EARLY_CHILDHOOD: (0, 72),    # 0-6岁
            AgeGroup.SCHOOL_AGE: (73, 144),       # 6-12岁
            AgeGroup.ADOLESCENCE: (145, 216)      # 12-18岁
        }
        
        # 发展阶段边界定义（以月为单位）
        self.development_boundaries = {
            DevelopmentStage.INFANT: (0, 12),      # 0-12个月
            DevelopmentStage.TODDLER: (13, 36),    # 13-36个月
            DevelopmentStage.PRESCHOOL: (37, 72),  # 37-72个月
            DevelopmentStage.SCHOOL_AGE: (73, 144), # 73-144个月
            DevelopmentStage.ADOLESCENCE: (145, 216) # 145-216个月
        }
    
    def calculate_age_in_months(self, birth_date: date) -> int:
        """计算年龄（以月为单位）
        
        Args:
            birth_date: 出生日期
            
        Returns:
            年龄（月数）
        """
        today = date.today()
        
        # 计算年份和月份差异
        years_diff = today.year - birth_date.year
        months_diff = today.month - birth_date.month
        
        # 如果当前日期小于出生日期的日，则减去一个月
        if today.day < birth_date.day:
            months_diff -= 1
        
        total_months = years_diff * 12 + months_diff
        return max(0, total_months)  # 确保不返回负数
    
    def classify_age_group(self, age_months: int) -> str:
        """根据月龄分类年龄段
        
        Args:
            age_months: 年龄（月数）
            
        Returns:
            年龄段字符串 ("0-6", "6-12", "12-18")
            
        Raises:
            ValueError: 如果年龄超出支持范围
        """
        if age_months < 0:
            raise ValueError("年龄不能为负数")
        
        if age_months > 216:  # 超过18岁
            raise ValueError("年龄超出支持范围（0-18岁）")
        
        for age_group, (min_months, max_months) in self.age_boundaries.items():
            if min_months <= age_months <= max_months:
                return age_group.value
        
        # 如果没有匹配到，返回最接近的年龄段
        if age_months <= 72:
            return AgeGroup.EARLY_CHILDHOOD.value
        elif age_months <= 144:
            return AgeGroup.SCHOOL_AGE.value
        else:
            return AgeGroup.ADOLESCENCE.value
    
    def get_development_stage(self, age_months: int) -> Dict[str, any]:
        """获取发展阶段信息
        
        Args:
            age_months: 年龄（月数）
            
        Returns:
            包含发展阶段信息的字典
        """
        if age_months < 0:
            raise ValueError("年龄不能为负数")
        
        # 确定发展阶段
        stage = None
        for dev_stage, (min_months, max_months) in self.development_boundaries.items():
            if min_months <= age_months <= max_months:
                stage = dev_stage
                break
        
        # 如果超出范围，使用最接近的阶段
        if stage is None:
            if age_months <= 12:
                stage = DevelopmentStage.INFANT
            elif age_months <= 36:
                stage = DevelopmentStage.TODDLER
            elif age_months <= 72:
                stage = DevelopmentStage.PRESCHOOL
            elif age_months <= 144:
                stage = DevelopmentStage.SCHOOL_AGE
            else:
                stage = DevelopmentStage.ADOLESCENCE
        
        # 获取年龄段
        age_group = self.classify_age_group(age_months)
        
        return {
            "stage": stage.value,
            "stage_name": self._get_stage_name(stage),
            "age_group": age_group,
            "age_months": age_months,
            "age_years": round(age_months / 12, 1),
            "key_characteristics": self._get_stage_characteristics(stage),
            "typical_concerns": self._get_typical_concerns(stage)
        }
    
    def get_age_specific_concerns(self, age_group: str) -> List[str]:
        """获取特定年龄段的常见关注点
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            
        Returns:
            该年龄段常见关注点列表
        """
        concerns_map = {
            "0-6": [
                "生长发育里程碑",
                "营养和喂养",
                "睡眠习惯",
                "语言发展",
                "运动技能发展",
                "社交情感发展",
                "安全防护",
                "疫苗接种",
                "早期教育",
                "行为管理"
            ],
            "6-12": [
                "学习能力发展",
                "社交技能",
                "情绪管理",
                "身体发育",
                "营养需求",
                "运动和体能",
                "同伴关系",
                "学校适应",
                "兴趣爱好培养",
                "责任感培养"
            ],
            "12-18": [
                "青春期身体变化",
                "心理健康",
                "独立性发展",
                "学业压力",
                "同伴压力",
                "身份认同",
                "未来规划",
                "风险行为预防",
                "亲子关系",
                "性教育"
            ]
        }
        
        return concerns_map.get(age_group, [])
    
    def _get_stage_name(self, stage: DevelopmentStage) -> str:
        """获取发展阶段中文名称"""
        stage_names = {
            DevelopmentStage.INFANT: "婴儿期",
            DevelopmentStage.TODDLER: "幼儿期", 
            DevelopmentStage.PRESCHOOL: "学龄前期",
            DevelopmentStage.SCHOOL_AGE: "学龄期",
            DevelopmentStage.ADOLESCENCE: "青春期"
        }
        return stage_names.get(stage, "未知阶段")
    
    def _get_stage_characteristics(self, stage: DevelopmentStage) -> List[str]:
        """获取发展阶段的关键特征"""
        characteristics = {
            DevelopmentStage.INFANT: [
                "快速的身体和大脑发育",
                "基本生存技能的建立",
                "依恋关系的形成",
                "感官和运动技能的发展"
            ],
            DevelopmentStage.TODDLER: [
                "语言能力快速发展",
                "独立性开始显现",
                "情绪表达能力增强",
                "基本社交技能萌芽"
            ],
            DevelopmentStage.PRESCHOOL: [
                "想象力和创造力丰富",
                "社交技能进一步发展",
                "自我控制能力提升",
                "学习兴趣和能力增强"
            ],
            DevelopmentStage.SCHOOL_AGE: [
                "逻辑思维能力发展",
                "同伴关系重要性增加",
                "学业技能快速发展",
                "规则意识和道德感形成"
            ],
            DevelopmentStage.ADOLESCENCE: [
                "身体快速发育和性成熟",
                "抽象思维能力发展",
                "身份认同探索",
                "独立性和自主性增强"
            ]
        }
        return characteristics.get(stage, [])
    
    def _get_typical_concerns(self, stage: DevelopmentStage) -> List[str]:
        """获取发展阶段的典型关注点"""
        concerns = {
            DevelopmentStage.INFANT: [
                "喂养和营养",
                "睡眠模式",
                "发育里程碑",
                "安全防护"
            ],
            DevelopmentStage.TODDLER: [
                "语言发展",
                "行为管理",
                "如厕训练",
                "安全意识"
            ],
            DevelopmentStage.PRESCHOOL: [
                "社交技能",
                "情绪管理",
                "学前准备",
                "独立性培养"
            ],
            DevelopmentStage.SCHOOL_AGE: [
                "学习困难",
                "同伴关系",
                "课外活动",
                "责任感培养"
            ],
            DevelopmentStage.ADOLESCENCE: [
                "青春期变化",
                "心理健康",
                "学业压力",
                "未来规划"
            ]
        }
        return concerns.get(stage, [])
    
    def is_transition_period(self, age_months: int) -> bool:
        """判断是否处于发展阶段过渡期
        
        Args:
            age_months: 年龄（月数）
            
        Returns:
            是否处于过渡期
        """
        # 定义过渡期范围（前后各1个月）
        transition_ranges = [
            (11, 13),   # 婴儿期到幼儿期
            (35, 37),   # 幼儿期到学龄前期
            (71, 73),   # 学龄前期到学龄期
            (143, 145)  # 学龄期到青春期
        ]
        
        for start, end in transition_ranges:
            if start <= age_months <= end:
                return True
        
        return False