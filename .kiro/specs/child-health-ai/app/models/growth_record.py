"""
成长记录数据模型
"""
from datetime import datetime
from typing import Dict, Any, Optional
from .base import BaseModel

class GrowthRecord(BaseModel):
    """成长记录模型"""
    
    # 记录类型常量
    RECORD_TYPES = {
        'consultation': '咨询记录',
        'milestone': '里程碑记录',
        'concern': '关注事项',
        'progress': '进展记录',
        'assessment': '评估记录'
    }
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.child_id = kwargs.get('child_id', '')
        self.record_type = kwargs.get('record_type', 'consultation')
        self.content = kwargs.get('content', '')
        self.advice_given = kwargs.get('advice_given', '')
        self.follow_up_needed = kwargs.get('follow_up_needed', False)
        self.tags = kwargs.get('tags', [])  # 用于分类和搜索
        self.severity_level = kwargs.get('severity_level', 'normal')  # normal, attention, urgent
    
    def get_record_type_display(self) -> str:
        """获取记录类型的显示名称"""
        return self.RECORD_TYPES.get(self.record_type, self.record_type)
    
    def add_tag(self, tag: str):
        """添加标签"""
        if isinstance(self.tags, str):
            self.tags = self.deserialize_json_field(self.tags) or []
        
        if tag not in self.tags:
            self.tags.append(tag)
    
    def remove_tag(self, tag: str):
        """移除标签"""
        if isinstance(self.tags, list) and tag in self.tags:
            self.tags.remove(tag)
    
    def set_severity_level(self, level: str):
        """设置严重程度"""
        if level in ['normal', 'attention', 'urgent']:
            self.severity_level = level
            self.updated_at = datetime.now()
    
    def is_urgent(self) -> bool:
        """判断是否为紧急情况"""
        return self.severity_level == 'urgent'
    
    def needs_attention(self) -> bool:
        """判断是否需要关注"""
        return self.severity_level in ['attention', 'urgent']
    
    def validate(self) -> bool:
        """验证成长记录数据"""
        if not self.child_id or not self.content:
            return False
        
        if self.record_type not in self.RECORD_TYPES:
            return False
        
        if self.severity_level not in ['normal', 'attention', 'urgent']:
            return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        data = super().to_dict()
        
        # 处理JSON字段
        if self.tags:
            data['tags'] = self.serialize_json_field(self.tags)
        
        # 添加显示字段
        data['record_type_display'] = self.get_record_type_display()
        data['is_urgent'] = self.is_urgent()
        data['needs_attention'] = self.needs_attention()
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """从字典创建实例"""
        # 处理JSON字段
        if 'tags' in data and isinstance(data['tags'], str):
            data['tags'] = cls.deserialize_json_field(data['tags'])
        
        return cls(**data)