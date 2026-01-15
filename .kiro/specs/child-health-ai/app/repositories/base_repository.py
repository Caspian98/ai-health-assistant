"""
基础数据访问类
"""
import sqlite3
from typing import List, Optional, Dict, Any, Type
from abc import ABC, abstractmethod
from flask import g
from ..database import get_db

class BaseRepository(ABC):
    """基础数据访问类"""
    
    def __init__(self):
        self.db = get_db()
    
    @property
    @abstractmethod
    def table_name(self) -> str:
        """表名"""
        pass
    
    @property
    @abstractmethod
    def model_class(self) -> Type:
        """模型类"""
        pass
    
    def create(self, model_instance) -> bool:
        """创建记录"""
        try:
            # 使用数据库格式的字典，避免包含计算字段
            if hasattr(model_instance, 'to_db_dict'):
                data = model_instance.to_db_dict()
            else:
                data = model_instance.to_dict()
            
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            
            query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
            self.db.execute(query, list(data.values()))
            self.db.commit()
            return True
        except sqlite3.Error as e:
            print(f"创建记录失败: {e}")
            return False
    
    def get_by_id(self, record_id: str) -> Optional[Any]:
        """根据ID获取记录"""
        try:
            cursor = self.db.execute(
                f"SELECT * FROM {self.table_name} WHERE id = ?",
                (record_id,)
            )
            row = cursor.fetchone()
            if row:
                return self.model_class.from_dict(dict(row))
            return None
        except sqlite3.Error as e:
            print(f"获取记录失败: {e}")
            return None
    
    def update(self, record_id: str, updates: Dict[str, Any]) -> bool:
        """更新记录"""
        try:
            if not updates:
                return True
            
            # 添加更新时间
            updates['updated_at'] = 'CURRENT_TIMESTAMP'
            
            set_clause = ', '.join([f"{key} = ?" for key in updates.keys() if key != 'updated_at'])
            set_clause += ', updated_at = CURRENT_TIMESTAMP'
            
            values = [value for key, value in updates.items() if key != 'updated_at']
            values.append(record_id)
            
            query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
            self.db.execute(query, values)
            self.db.commit()
            return True
        except sqlite3.Error as e:
            print(f"更新记录失败: {e}")
            return False
    
    def delete(self, record_id: str) -> bool:
        """删除记录"""
        try:
            self.db.execute(f"DELETE FROM {self.table_name} WHERE id = ?", (record_id,))
            self.db.commit()
            return True
        except sqlite3.Error as e:
            print(f"删除记录失败: {e}")
            return False
    
    def list_all(self, limit: Optional[int] = None, offset: int = 0) -> List[Any]:
        """获取所有记录"""
        try:
            query = f"SELECT * FROM {self.table_name} ORDER BY created_at DESC"
            if limit:
                query += f" LIMIT {limit} OFFSET {offset}"
            
            cursor = self.db.execute(query)
            rows = cursor.fetchall()
            return [self.model_class.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取记录列表失败: {e}")
            return []
    
    def count(self, where_clause: str = "", params: tuple = ()) -> int:
        """统计记录数量"""
        try:
            query = f"SELECT COUNT(*) FROM {self.table_name}"
            if where_clause:
                query += f" WHERE {where_clause}"
            
            cursor = self.db.execute(query, params)
            return cursor.fetchone()[0]
        except sqlite3.Error as e:
            print(f"统计记录失败: {e}")
            return 0
    
    def exists(self, record_id: str) -> bool:
        """检查记录是否存在"""
        try:
            cursor = self.db.execute(
                f"SELECT 1 FROM {self.table_name} WHERE id = ? LIMIT 1",
                (record_id,)
            )
            return cursor.fetchone() is not None
        except sqlite3.Error as e:
            print(f"检查记录存在性失败: {e}")
            return False