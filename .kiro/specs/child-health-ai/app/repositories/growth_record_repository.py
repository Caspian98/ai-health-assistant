"""
成长记录数据访问类
"""
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from .base_repository import BaseRepository
from ..models.growth_record import GrowthRecord

class GrowthRecordRepository(BaseRepository):
    """成长记录数据访问类"""
    
    @property
    def table_name(self) -> str:
        return 'growth_records'
    
    @property
    def model_class(self):
        return GrowthRecord
    
    def get_by_child_id(self, child_id: str, limit: Optional[int] = None) -> List[GrowthRecord]:
        """根据儿童ID获取成长记录"""
        try:
            query = "SELECT * FROM growth_records WHERE child_id = ? ORDER BY created_at DESC"
            params = [child_id]
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = self.db.execute(query, params)
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取儿童成长记录失败: {e}")
            return []
    
    def get_by_record_type(self, child_id: str, record_type: str) -> List[GrowthRecord]:
        """根据记录类型获取成长记录"""
        try:
            cursor = self.db.execute(
                "SELECT * FROM growth_records WHERE child_id = ? AND record_type = ? ORDER BY created_at DESC",
                (child_id, record_type)
            )
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取特定类型成长记录失败: {e}")
            return []
    
    def get_records_needing_follow_up(self, child_id: Optional[str] = None) -> List[GrowthRecord]:
        """获取需要跟进的记录"""
        try:
            if child_id:
                cursor = self.db.execute(
                    "SELECT * FROM growth_records WHERE child_id = ? AND follow_up_needed = 1 ORDER BY created_at",
                    (child_id,)
                )
            else:
                cursor = self.db.execute(
                    "SELECT * FROM growth_records WHERE follow_up_needed = 1 ORDER BY created_at"
                )
            
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取需要跟进的记录失败: {e}")
            return []
    
    def get_urgent_records(self, child_id: Optional[str] = None) -> List[GrowthRecord]:
        """获取紧急记录"""
        try:
            if child_id:
                cursor = self.db.execute(
                    "SELECT * FROM growth_records WHERE child_id = ? AND severity_level = 'urgent' ORDER BY created_at DESC",
                    (child_id,)
                )
            else:
                cursor = self.db.execute(
                    "SELECT * FROM growth_records WHERE severity_level = 'urgent' ORDER BY created_at DESC"
                )
            
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取紧急记录失败: {e}")
            return []
    
    def get_recent_records(self, child_id: str, days: int = 30) -> List[GrowthRecord]:
        """获取最近的记录"""
        try:
            since_date = datetime.now() - timedelta(days=days)
            cursor = self.db.execute(
                "SELECT * FROM growth_records WHERE child_id = ? AND created_at >= ? ORDER BY created_at DESC",
                (child_id, since_date.isoformat())
            )
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取最近记录失败: {e}")
            return []
    
    def search_records(self, child_id: str, keyword: str) -> List[GrowthRecord]:
        """搜索记录内容"""
        try:
            cursor = self.db.execute(
                """SELECT * FROM growth_records 
                   WHERE child_id = ? AND (content LIKE ? OR advice_given LIKE ?)
                   ORDER BY created_at DESC""",
                (child_id, f"%{keyword}%", f"%{keyword}%")
            )
            rows = cursor.fetchall()
            return [GrowthRecord.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"搜索记录失败: {e}")
            return []
    
    def get_statistics_by_type(self, child_id: str) -> Dict[str, int]:
        """获取记录类型统计"""
        try:
            cursor = self.db.execute(
                """SELECT record_type, COUNT(*) as count 
                   FROM growth_records 
                   WHERE child_id = ? 
                   GROUP BY record_type""",
                (child_id,)
            )
            rows = cursor.fetchall()
            return {row['record_type']: row['count'] for row in rows}
        except sqlite3.Error as e:
            print(f"获取记录类型统计失败: {e}")
            return {}
    
    def get_monthly_record_count(self, child_id: str, months: int = 12) -> Dict[str, int]:
        """获取月度记录数量统计"""
        try:
            cursor = self.db.execute(
                """SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as count
                   FROM growth_records 
                   WHERE child_id = ? AND created_at >= datetime('now', '-{} months')
                   GROUP BY strftime('%Y-%m', created_at)
                   ORDER BY month""".format(months),
                (child_id,)
            )
            rows = cursor.fetchall()
            return {row['month']: row['count'] for row in rows}
        except sqlite3.Error as e:
            print(f"获取月度记录统计失败: {e}")
            return {}
    
    def mark_follow_up_completed(self, record_id: str) -> bool:
        """标记跟进完成"""
        try:
            return self.update(record_id, {'follow_up_needed': False})
        except Exception as e:
            print(f"标记跟进完成失败: {e}")
            return False
    
    def update_severity_level(self, record_id: str, severity_level: str) -> bool:
        """更新严重程度"""
        try:
            if severity_level in ['normal', 'attention', 'urgent']:
                return self.update(record_id, {'severity_level': severity_level})
            return False
        except Exception as e:
            print(f"更新严重程度失败: {e}")
            return False