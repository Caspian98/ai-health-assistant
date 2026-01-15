"""
儿童档案数据访问类
"""
import sqlite3
from typing import List, Optional, Dict, Any
from .base_repository import BaseRepository
from ..models.child import Child

class ChildRepository(BaseRepository):
    """儿童档案数据访问类"""
    
    @property
    def table_name(self) -> str:
        return 'children'
    
    @property
    def model_class(self):
        return Child
    
    def get_by_parent_id(self, parent_id: str) -> List[Child]:
        """根据家长ID获取所有儿童档案"""
        try:
            cursor = self.db.execute(
                "SELECT * FROM children WHERE parent_id = ? ORDER BY created_at DESC",
                (parent_id,)
            )
            rows = cursor.fetchall()
            return [Child.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取家长儿童列表失败: {e}")
            return []
    
    def get_by_age_group(self, age_group: str) -> List[Child]:
        """根据年龄段获取儿童档案"""
        try:
            cursor = self.db.execute(
                "SELECT * FROM children WHERE age_group = ? ORDER BY current_age_months",
                (age_group,)
            )
            rows = cursor.fetchall()
            return [Child.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取年龄段儿童列表失败: {e}")
            return []
    
    def search_by_name(self, parent_id: str, name_pattern: str) -> List[Child]:
        """根据姓名搜索儿童档案"""
        try:
            cursor = self.db.execute(
                "SELECT * FROM children WHERE parent_id = ? AND name LIKE ? ORDER BY name",
                (parent_id, f"%{name_pattern}%")
            )
            rows = cursor.fetchall()
            return [Child.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"搜索儿童档案失败: {e}")
            return []
    
    def get_children_needing_age_update(self) -> List[Child]:
        """获取需要更新年龄的儿童档案"""
        try:
            # 查找超过30天未更新的档案
            cursor = self.db.execute(
                """SELECT * FROM children 
                   WHERE datetime(updated_at) < datetime('now', '-30 days')
                   ORDER BY updated_at"""
            )
            rows = cursor.fetchall()
            return [Child.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取需要更新年龄的儿童列表失败: {e}")
            return []
    
    def update_child_age(self, child_id: str) -> bool:
        """更新儿童年龄信息"""
        try:
            child = self.get_by_id(child_id)
            if child:
                child.update_age()
                return self.update(child_id, {
                    'current_age_months': child.current_age_months,
                    'age_group': child.age_group
                })
            return False
        except Exception as e:
            print(f"更新儿童年龄失败: {e}")
            return False
    
    def get_statistics_by_age_group(self) -> Dict[str, int]:
        """获取各年龄段儿童数量统计"""
        try:
            cursor = self.db.execute(
                """SELECT age_group, COUNT(*) as count 
                   FROM children 
                   GROUP BY age_group"""
            )
            rows = cursor.fetchall()
            return {row['age_group']: row['count'] for row in rows}
        except sqlite3.Error as e:
            print(f"获取年龄段统计失败: {e}")
            return {}
    
    def get_children_with_special_conditions(self, parent_id: Optional[str] = None) -> List[Child]:
        """获取有特殊情况的儿童档案"""
        try:
            if parent_id:
                cursor = self.db.execute(
                    """SELECT * FROM children 
                       WHERE parent_id = ? AND special_conditions IS NOT NULL 
                       AND special_conditions != '[]' AND special_conditions != ''
                       ORDER BY name""",
                    (parent_id,)
                )
            else:
                cursor = self.db.execute(
                    """SELECT * FROM children 
                       WHERE special_conditions IS NOT NULL 
                       AND special_conditions != '[]' AND special_conditions != ''
                       ORDER BY name"""
                )
            
            rows = cursor.fetchall()
            return [Child.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取特殊情况儿童列表失败: {e}")
            return []
    
    def batch_update_ages(self) -> int:
        """批量更新所有儿童的年龄信息"""
        updated_count = 0
        try:
            children = self.get_children_needing_age_update()
            for child in children:
                if self.update_child_age(child.id):
                    updated_count += 1
        except Exception as e:
            print(f"批量更新年龄失败: {e}")
        
        return updated_count