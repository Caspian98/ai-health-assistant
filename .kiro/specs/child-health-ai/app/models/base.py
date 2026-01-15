"""
基础数据模型类
"""
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
import json

class BaseModel:
    """基础模型类，提供通用的数据操作方法"""
    
    def __init__(self, **kwargs):
        """初始化模型实例"""
        self.id = kwargs.get('id', str(uuid.uuid4()))
        self.created_at = kwargs.get('created_at', datetime.now())
        self.updated_at = kwargs.get('updated_at', datetime.now())
    
    def to_dict(self) -> Dict[str, Any]:
        """将模型实例转换为字典"""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            elif value is not None:
                result[key] = value
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """从字典创建模型实例"""
        return cls(**data)
    
    def update(self, **kwargs):
        """更新模型实例的属性"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now()
    
    def validate(self) -> bool:
        """验证模型数据的有效性"""
        return True
    
    @staticmethod
    def serialize_json_field(data: Any) -> Optional[str]:
        """序列化JSON字段"""
        if data is None:
            return None
        return json.dumps(data, ensure_ascii=False)
    
    @staticmethod
    def deserialize_json_field(data: Optional[str]) -> Any:
        """反序列化JSON字段"""
        if data is None:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None