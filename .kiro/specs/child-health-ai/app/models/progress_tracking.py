"""
进度跟踪数据模型
"""
from datetime import datetime, date, timedelta
from typing import Dict, Any, Optional
from .base import BaseModel

class ProgressTracking(BaseModel):
    """进度跟踪模型"""
    
    # 实施状态常量
    STATUS_CHOICES = {
        'not_started': '未开始',
        'in_progress': '进行中',
        'completed': '已完成',
        'abandoned': '已放弃'
    }
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.child_id = kwargs.get('child_id', '')
        self.advice_id = kwargs.get('advice_id', '')
        self.advice_content = kwargs.get('advice_content', '')  # 建议内容
        self.advice_type = kwargs.get('advice_type', 'general')  # 建议类型
        self.implementation_status = kwargs.get('implementation_status', 'not_started')
        self.effectiveness_rating = kwargs.get('effectiveness_rating')  # 1-5分
        self.parent_feedback = kwargs.get('parent_feedback', '')
        self.next_check_date = kwargs.get('next_check_date')
        self.start_date = kwargs.get('start_date')
        self.completion_date = kwargs.get('completion_date')
        self.milestones = kwargs.get('milestones', [])  # 里程碑记录
    
    def get_status_display(self) -> str:
        """获取状态的显示名称"""
        return self.STATUS_CHOICES.get(self.implementation_status, self.implementation_status)
    
    def start_implementation(self):
        """开始实施建议"""
        if self.implementation_status == 'not_started':
            self.implementation_status = 'in_progress'
            self.start_date = datetime.now().date()
            self.updated_at = datetime.now()
    
    def complete_implementation(self, rating: Optional[int] = None, feedback: str = ''):
        """完成实施"""
        self.implementation_status = 'completed'
        self.completion_date = datetime.now().date()
        if rating is not None:
            self.effectiveness_rating = rating
        if feedback:
            self.parent_feedback = feedback
        self.updated_at = datetime.now()
    
    def abandon_implementation(self, reason: str = ''):
        """放弃实施"""
        self.implementation_status = 'abandoned'
        if reason:
            self.parent_feedback = f"放弃原因: {reason}"
        self.updated_at = datetime.now()
    
    def set_next_check_date(self, days_from_now: int = 7):
        """设置下次检查日期"""
        self.next_check_date = date.today() + timedelta(days=days_from_now)
        self.updated_at = datetime.now()
    
    def is_overdue(self) -> bool:
        """判断是否过期"""
        if not self.next_check_date:
            return False
        
        if isinstance(self.next_check_date, str):
            check_date = datetime.strptime(self.next_check_date, '%Y-%m-%d').date()
        else:
            check_date = self.next_check_date
        
        return date.today() > check_date
    
    def get_duration_days(self) -> Optional[int]:
        """获取实施持续天数"""
        if not self.start_date:
            return None
        
        end_date = self.completion_date or date.today()
        
        if isinstance(self.start_date, str):
            start = datetime.strptime(self.start_date, '%Y-%m-%d').date()
        else:
            start = self.start_date
        
        if isinstance(end_date, str):
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        else:
            end = end_date
        
        return (end - start).days
    
    def add_milestone(self, description: str, achieved_date: Optional[date] = None):
        """添加里程碑"""
        if isinstance(self.milestones, str):
            self.milestones = self.deserialize_json_field(self.milestones) or []
        
        milestone = {
            'description': description,
            'achieved_date': (achieved_date or date.today()).isoformat(),
            'created_at': datetime.now().isoformat()
        }
        
        self.milestones.append(milestone)
        self.updated_at = datetime.now()
    
    def get_progress_percentage(self) -> int:
        """获取进度百分比"""
        status_progress = {
            'not_started': 0,
            'in_progress': 50,
            'completed': 100,
            'abandoned': 0
        }
        return status_progress.get(self.implementation_status, 0)
    
    def validate(self) -> bool:
        """验证进度跟踪数据"""
        if not self.child_id or not self.advice_id:
            return False
        
        if self.implementation_status not in self.STATUS_CHOICES:
            return False
        
        if self.effectiveness_rating is not None:
            if not (1 <= self.effectiveness_rating <= 5):
                return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        data = super().to_dict()
        
        # 处理日期字段
        for date_field in ['next_check_date', 'start_date', 'completion_date']:
            if hasattr(self, date_field):
                value = getattr(self, date_field)
                if isinstance(value, date):
                    data[date_field] = value.isoformat()
        
        # 处理JSON字段
        if self.milestones:
            data['milestones'] = self.serialize_json_field(self.milestones)
        
        # 添加计算字段
        data['status_display'] = self.get_status_display()
        data['is_overdue'] = self.is_overdue()
        data['duration_days'] = self.get_duration_days()
        data['progress_percentage'] = self.get_progress_percentage()
        
        return data
    
    def to_db_dict(self) -> Dict[str, Any]:
        """转换为数据库存储格式的字典（不包含计算字段）"""
        data = super().to_dict()
        
        # 处理日期字段
        for date_field in ['next_check_date', 'start_date', 'completion_date']:
            if hasattr(self, date_field):
                value = getattr(self, date_field)
                if isinstance(value, date):
                    data[date_field] = value.isoformat()
                elif value is None:
                    data[date_field] = None
        
        # 处理JSON字段
        if self.milestones:
            data['milestones'] = self.serialize_json_field(self.milestones)
        else:
            data['milestones'] = None
        
        # 确保只包含数据库字段
        db_fields = [
            'id', 'child_id', 'advice_id', 'advice_content', 'advice_type',
            'implementation_status', 'effectiveness_rating', 'parent_feedback',
            'next_check_date', 'start_date', 'completion_date', 'milestones',
            'created_at', 'updated_at'
        ]
        
        return {k: v for k, v in data.items() if k in db_fields}
    
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """从字典创建实例"""
        # 处理日期字段
        for date_field in ['next_check_date', 'start_date', 'completion_date']:
            if date_field in data and isinstance(data[date_field], str):
                data[date_field] = datetime.strptime(data[date_field], '%Y-%m-%d').date()
        
        # 处理JSON字段
        if 'milestones' in data and isinstance(data['milestones'], str):
            data['milestones'] = cls.deserialize_json_field(data['milestones'])
        
        return cls(**data)