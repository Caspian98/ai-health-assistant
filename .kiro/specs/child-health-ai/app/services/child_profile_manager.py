"""
儿童档案管理核心类
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, date
from ..models.child import Child
from ..repositories.child_repository import ChildRepository


class ChildProfileManager:
    """儿童档案管理核心类，提供CRUD操作和年龄段分类逻辑"""
    
    def __init__(self, child_repo=None):
        self.child_repo = child_repo or ChildRepository()
    
    def create_child_profile(self, parent_id: str, child_data: dict) -> str:
        """
        创建儿童档案
        
        Args:
            parent_id: 家长ID
            child_data: 儿童数据字典
            
        Returns:
            str: 创建的儿童ID，失败返回空字符串
        """
        try:
            # 添加家长ID到数据中
            child_data['parent_id'] = parent_id
            
            # 创建儿童实例
            child = Child.from_dict(child_data)
            
            # 验证数据
            if not child.validate():
                raise ValueError("儿童档案数据验证失败")
            
            # 保存到数据库
            if self.child_repo.create(child):
                return child.id
            else:
                raise Exception("保存儿童档案到数据库失败")
                
        except Exception as e:
            print(f"创建儿童档案失败: {e}")
            return ""
    
    def get_child_profile(self, child_id: str) -> Optional[Dict[str, Any]]:
        """
        获取儿童档案
        
        Args:
            child_id: 儿童ID
            
        Returns:
            dict: 儿童档案数据，不存在返回None
        """
        try:
            child = self.child_repo.get_by_id(child_id)
            if child:
                # 确保年龄信息是最新的
                child.update_age()
                return child.to_dict()
            return None
        except Exception as e:
            print(f"获取儿童档案失败: {e}")
            return None
    
    def update_child_profile(self, child_id: str, updates: dict) -> bool:
        """
        更新儿童档案
        
        Args:
            child_id: 儿童ID
            updates: 更新数据字典
            
        Returns:
            bool: 更新是否成功
        """
        try:
            # 检查儿童是否存在
            if not self.child_repo.exists(child_id):
                return False
            
            # 如果更新了出生日期，需要重新计算年龄
            if 'birth_date' in updates:
                child = self.child_repo.get_by_id(child_id)
                if child:
                    child.birth_date = updates['birth_date']
                    child.update_age()
                    updates['current_age_months'] = child.current_age_months
                    updates['age_group'] = child.age_group
            
            # 更新数据库
            return self.child_repo.update(child_id, updates)
            
        except Exception as e:
            print(f"更新儿童档案失败: {e}")
            return False
    
    def list_children(self, parent_id: str) -> List[Dict[str, Any]]:
        """
        获取家长的所有儿童列表
        
        Args:
            parent_id: 家长ID
            
        Returns:
            list: 儿童档案列表
        """
        try:
            children = self.child_repo.get_by_parent_id(parent_id)
            result = []
            
            for child in children:
                # 确保年龄信息是最新的
                child.update_age()
                result.append(child.to_dict())
            
            return result
        except Exception as e:
            print(f"获取儿童列表失败: {e}")
            return []
    
    def get_age_group(self, child_id: str) -> str:
        """
        获取儿童年龄段
        
        Args:
            child_id: 儿童ID
            
        Returns:
            str: 年龄段 ("0-6", "6-12", "12-18")，失败返回空字符串
        """
        try:
            child = self.child_repo.get_by_id(child_id)
            if child:
                child.update_age()
                return child.age_group
            return ""
        except Exception as e:
            print(f"获取儿童年龄段失败: {e}")
            return ""
    
    def calculate_age_months(self, birth_date: date) -> int:
        """
        计算年龄（月数）
        
        Args:
            birth_date: 出生日期
            
        Returns:
            int: 年龄月数
        """
        try:
            if isinstance(birth_date, str):
                birth_date = datetime.strptime(birth_date, '%Y-%m-%d').date()
            elif isinstance(birth_date, datetime):
                birth_date = birth_date.date()
            
            today = date.today()
            months = (today.year - birth_date.year) * 12 + (today.month - birth_date.month)
            
            # 如果当前日期小于出生日期的日，减去一个月
            if today.day < birth_date.day:
                months -= 1
            
            return max(0, months)
        except Exception as e:
            print(f"计算年龄失败: {e}")
            return 0
    
    def classify_age_group(self, age_months: int) -> str:
        """
        根据年龄月数分类年龄段
        
        Args:
            age_months: 年龄月数
            
        Returns:
            str: 年龄段分类
        """
        if age_months <= 72:  # 0-6岁
            return '0-6'
        elif age_months <= 144:  # 6-12岁
            return '6-12'
        else:  # 12-18岁
            return '12-18'
    
    def get_development_stage(self, child_id: str) -> str:
        """
        获取儿童发展阶段
        
        Args:
            child_id: 儿童ID
            
        Returns:
            str: 发展阶段
        """
        try:
            child = self.child_repo.get_by_id(child_id)
            if child:
                child.update_age()
                return child.get_development_stage()
            return ""
        except Exception as e:
            print(f"获取发展阶段失败: {e}")
            return ""
    
    def get_children_by_age_group(self, age_group: str) -> List[Dict[str, Any]]:
        """
        根据年龄段获取儿童列表
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            
        Returns:
            list: 儿童档案列表
        """
        try:
            children = self.child_repo.get_by_age_group(age_group)
            return [child.to_dict() for child in children]
        except Exception as e:
            print(f"根据年龄段获取儿童列表失败: {e}")
            return []
    
    def search_children(self, parent_id: str, name_pattern: str) -> List[Dict[str, Any]]:
        """
        根据姓名搜索儿童档案
        
        Args:
            parent_id: 家长ID
            name_pattern: 姓名搜索模式
            
        Returns:
            list: 匹配的儿童档案列表
        """
        try:
            children = self.child_repo.search_by_name(parent_id, name_pattern)
            return [child.to_dict() for child in children]
        except Exception as e:
            print(f"搜索儿童档案失败: {e}")
            return []
    
    def delete_child_profile(self, child_id: str) -> bool:
        """
        删除儿童档案
        
        Args:
            child_id: 儿童ID
            
        Returns:
            bool: 删除是否成功
        """
        try:
            return self.child_repo.delete(child_id)
        except Exception as e:
            print(f"删除儿童档案失败: {e}")
            return False
    
    def batch_update_ages(self) -> int:
        """
        批量更新所有儿童的年龄信息
        
        Returns:
            int: 更新的儿童数量
        """
        try:
            return self.child_repo.batch_update_ages()
        except Exception as e:
            print(f"批量更新年龄失败: {e}")
            return 0
    
    def get_age_statistics(self) -> Dict[str, int]:
        """
        获取各年龄段儿童数量统计
        
        Returns:
            dict: 年龄段统计数据
        """
        try:
            return self.child_repo.get_statistics_by_age_group()
        except Exception as e:
            print(f"获取年龄段统计失败: {e}")
            return {}
    
    def get_children_with_special_conditions(self, parent_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取有特殊情况的儿童档案
        
        Args:
            parent_id: 家长ID，可选
            
        Returns:
            list: 有特殊情况的儿童档案列表
        """
        try:
            children = self.child_repo.get_children_with_special_conditions(parent_id)
            return [child.to_dict() for child in children]
        except Exception as e:
            print(f"获取特殊情况儿童列表失败: {e}")
            return []
    
    def add_special_condition(self, child_id: str, condition: str) -> bool:
        """
        为儿童添加特殊情况
        
        Args:
            child_id: 儿童ID
            condition: 特殊情况描述
            
        Returns:
            bool: 添加是否成功
        """
        try:
            child = self.child_repo.get_by_id(child_id)
            if child:
                child.add_special_condition(condition)
                return self.child_repo.update(child_id, {
                    'special_conditions': child.serialize_json_field(child.special_conditions)
                })
            return False
        except Exception as e:
            print(f"添加特殊情况失败: {e}")
            return False
    
    def remove_special_condition(self, child_id: str, condition: str) -> bool:
        """
        移除儿童的特殊情况
        
        Args:
            child_id: 儿童ID
            condition: 特殊情况描述
            
        Returns:
            bool: 移除是否成功
        """
        try:
            child = self.child_repo.get_by_id(child_id)
            if child:
                child.remove_special_condition(condition)
                return self.child_repo.update(child_id, {
                    'special_conditions': child.serialize_json_field(child.special_conditions)
                })
            return False
        except Exception as e:
            print(f"移除特殊情况失败: {e}")
            return False