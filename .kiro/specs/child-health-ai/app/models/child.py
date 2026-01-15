"""
儿童档案数据模型
"""
from datetime import datetime, date
from typing import Dict, Any, Optional, List
from .base import BaseModel

class Child(BaseModel):
    """儿童档案模型"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.parent_id = kwargs.get('parent_id', '')
        self.name = kwargs.get('name', '')
        self.birth_date = kwargs.get('birth_date')
        self.gender = kwargs.get('gender')  # 'male' or 'female'
        self.current_age_months = kwargs.get('current_age_months', 0)
        self.age_group = kwargs.get('age_group', '')
        self.special_conditions = kwargs.get('special_conditions')
        
        # 如果提供了出生日期，自动计算年龄
        if self.birth_date and not self.current_age_months:
            self.current_age_months = self._calculate_age_months()
            self.age_group = self._determine_age_group()
    
    def _calculate_age_months(self) -> int:
        """计算当前年龄（月数）"""
        if isinstance(self.birth_date, str):
            birth_date = datetime.strptime(self.birth_date, '%Y-%m-%d').date()
        elif isinstance(self.birth_date, datetime):
            birth_date = self.birth_date.date()
        else:
            birth_date = self.birth_date
        
        today = date.today()
        months = (today.year - birth_date.year) * 12 + (today.month - birth_date.month)
        
        # 如果当前日期小于出生日期的日，减去一个月
        if today.day < birth_date.day:
            months -= 1
        
        return max(0, months)
    
    def _determine_age_group(self) -> str:
        """根据年龄确定年龄段"""
        if self.current_age_months <= 72:  # 0-6岁
            return '0-6'
        elif self.current_age_months <= 144:  # 6-12岁
            return '6-12'
        else:  # 12-18岁
            return '12-18'
    
    def get_development_stage(self) -> str:
        """获取具体的发展阶段"""
        if self.current_age_months <= 12:
            return 'infant'  # 婴儿期
        elif self.current_age_months <= 36:
            return 'toddler'  # 幼儿期
        elif self.current_age_months <= 72:
            return 'preschool'  # 学龄前期
        elif self.current_age_months <= 144:
            return 'school_age'  # 学龄期
        else:
            return 'adolescent'  # 青春期
    
    def get_age_in_years(self) -> float:
        """获取年龄（年数，保留一位小数）"""
        return round(self.current_age_months / 12, 1)
    
    def update_age(self):
        """更新年龄信息"""
        if self.birth_date:
            self.current_age_months = self._calculate_age_months()
            self.age_group = self._determine_age_group()
            self.updated_at = datetime.now()
    
    def add_special_condition(self, condition: str):
        """添加特殊情况"""
        if self.special_conditions is None:
            self.special_conditions = []
        elif isinstance(self.special_conditions, str):
            self.special_conditions = self.deserialize_json_field(self.special_conditions) or []
        
        if condition not in self.special_conditions:
            self.special_conditions.append(condition)
    
    def remove_special_condition(self, condition: str):
        """移除特殊情况"""
        if isinstance(self.special_conditions, list) and condition in self.special_conditions:
            self.special_conditions.remove(condition)
    
    def validate(self) -> bool:
        """验证儿童档案数据"""
        if not self.parent_id or not self.name:
            return False
        
        if self.gender and self.gender not in ['male', 'female']:
            return False
        
        if self.age_group and self.age_group not in ['0-6', '6-12', '12-18']:
            return False
        
        if self.current_age_months < 0 or self.current_age_months > 216:  # 最大18岁
            return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式（包含计算字段）"""
        data = self.to_db_dict()
        
        # 添加计算字段
        data['age_in_years'] = self.get_age_in_years()
        data['development_stage'] = self.get_development_stage()
        
        return data
    
    def to_db_dict(self) -> Dict[str, Any]:
        """转换为数据库存储格式"""
        data = super().to_dict()
        
        # 处理特殊字段
        if isinstance(self.birth_date, date):
            data['birth_date'] = self.birth_date.isoformat()
        
        if self.special_conditions:
            data['special_conditions'] = self.serialize_json_field(self.special_conditions)
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """从字典创建实例"""
        # 处理日期字段
        if 'birth_date' in data and isinstance(data['birth_date'], str):
            data['birth_date'] = datetime.strptime(data['birth_date'], '%Y-%m-%d').date()
        
        # 处理JSON字段
        if 'special_conditions' in data and isinstance(data['special_conditions'], str):
            data['special_conditions'] = cls.deserialize_json_field(data['special_conditions'])
        
        return cls(**data)