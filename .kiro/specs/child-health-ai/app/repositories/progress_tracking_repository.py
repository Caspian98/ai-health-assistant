"""
进度跟踪数据访问类
"""
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
from .base_repository import BaseRepository
from ..models.progress_tracking import ProgressTracking

class ProgressTrackingRepository(BaseRepository):
    """进度跟踪数据访问类"""
    
    @property
    def table_name(self) -> str:
        return 'progress_tracking'
    
    @property
    def model_class(self):
        return ProgressTracking
    
    def get_by_child_id(self, child_id: str, status: Optional[str] = None) -> List[ProgressTracking]:
        """根据儿童ID获取进度跟踪记录"""
        try:
            if status:
                cursor = self.db.execute(
                    "SELECT * FROM progress_tracking WHERE child_id = ? AND implementation_status = ? ORDER BY created_at DESC",
                    (child_id, status)
                )
            else:
                cursor = self.db.execute(
                    "SELECT * FROM progress_tracking WHERE child_id = ? ORDER BY created_at DESC",
                    (child_id,)
                )
            
            rows = cursor.fetchall()
            return [ProgressTracking.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取进度跟踪记录失败: {e}")
            return []
    
    def get_by_advice_id(self, advice_id: str) -> Optional[ProgressTracking]:
        """根据建议ID获取进度跟踪记录"""
        try:
            cursor = self.db.execute(
                "SELECT * FROM progress_tracking WHERE advice_id = ? ORDER BY created_at DESC LIMIT 1",
                (advice_id,)
            )
            row = cursor.fetchone()
            if row:
                return ProgressTracking.from_dict(dict(row))
            return None
        except sqlite3.Error as e:
            print(f"获取建议进度跟踪失败: {e}")
            return None
    
    def get_active_trackings(self, child_id: Optional[str] = None) -> List[ProgressTracking]:
        """获取活跃的跟踪记录（进行中的）"""
        try:
            if child_id:
                cursor = self.db.execute(
                    "SELECT * FROM progress_tracking WHERE child_id = ? AND implementation_status = 'in_progress' ORDER BY created_at DESC",
                    (child_id,)
                )
            else:
                cursor = self.db.execute(
                    "SELECT * FROM progress_tracking WHERE implementation_status = 'in_progress' ORDER BY created_at DESC"
                )
            
            rows = cursor.fetchall()
            return [ProgressTracking.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取活跃跟踪记录失败: {e}")
            return []
    
    def get_overdue_trackings(self, child_id: Optional[str] = None) -> List[ProgressTracking]:
        """获取过期的跟踪记录"""
        try:
            today = date.today().isoformat()
            
            if child_id:
                cursor = self.db.execute(
                    """SELECT * FROM progress_tracking 
                       WHERE child_id = ? AND next_check_date < ? 
                       AND implementation_status IN ('not_started', 'in_progress')
                       ORDER BY next_check_date""",
                    (child_id, today)
                )
            else:
                cursor = self.db.execute(
                    """SELECT * FROM progress_tracking 
                       WHERE next_check_date < ? 
                       AND implementation_status IN ('not_started', 'in_progress')
                       ORDER BY next_check_date""",
                    (today,)
                )
            
            rows = cursor.fetchall()
            return [ProgressTracking.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取过期跟踪记录失败: {e}")
            return []
    
    def get_completed_trackings(self, child_id: str, days: int = 30) -> List[ProgressTracking]:
        """获取最近完成的跟踪记录"""
        try:
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            cursor = self.db.execute(
                """SELECT * FROM progress_tracking 
                   WHERE child_id = ? AND implementation_status = 'completed' 
                   AND updated_at >= ? ORDER BY completion_date DESC""",
                (child_id, since_date)
            )
            rows = cursor.fetchall()
            return [ProgressTracking.from_dict(dict(row)) for row in rows]
        except sqlite3.Error as e:
            print(f"获取已完成跟踪记录失败: {e}")
            return []
    
    def get_effectiveness_statistics(self, child_id: str) -> Dict[str, Any]:
        """获取效果统计"""
        try:
            cursor = self.db.execute(
                """SELECT 
                   AVG(effectiveness_rating) as avg_rating,
                   COUNT(CASE WHEN effectiveness_rating >= 4 THEN 1 END) as high_rating_count,
                   COUNT(CASE WHEN effectiveness_rating <= 2 THEN 1 END) as low_rating_count,
                   COUNT(*) as total_rated
                   FROM progress_tracking 
                   WHERE child_id = ? AND effectiveness_rating IS NOT NULL""",
                (child_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return {
                    'average_rating': round(row['avg_rating'] or 0, 2),
                    'high_rating_count': row['high_rating_count'],
                    'low_rating_count': row['low_rating_count'],
                    'total_rated': row['total_rated'],
                    'success_rate': round((row['high_rating_count'] / row['total_rated'] * 100) if row['total_rated'] > 0 else 0, 1)
                }
            return {}
        except sqlite3.Error as e:
            print(f"获取效果统计失败: {e}")
            return {}
    
    def get_status_statistics(self, child_id: Optional[str] = None) -> Dict[str, int]:
        """获取状态统计"""
        try:
            if child_id:
                cursor = self.db.execute(
                    """SELECT implementation_status, COUNT(*) as count 
                       FROM progress_tracking 
                       WHERE child_id = ? 
                       GROUP BY implementation_status""",
                    (child_id,)
                )
            else:
                cursor = self.db.execute(
                    """SELECT implementation_status, COUNT(*) as count 
                       FROM progress_tracking 
                       GROUP BY implementation_status"""
                )
            
            rows = cursor.fetchall()
            return {row['implementation_status']: row['count'] for row in rows}
        except sqlite3.Error as e:
            print(f"获取状态统计失败: {e}")
            return {}
    
    def update_status(self, tracking_id: str, status: str, rating: Optional[int] = None, feedback: str = '') -> bool:
        """更新跟踪状态"""
        try:
            updates = {'implementation_status': status}
            
            if status == 'completed':
                updates['completion_date'] = date.today().isoformat()
                if rating is not None:
                    updates['effectiveness_rating'] = rating
                if feedback:
                    updates['parent_feedback'] = feedback
            elif status == 'in_progress':
                updates['start_date'] = date.today().isoformat()
            elif status == 'abandoned' and feedback:
                updates['parent_feedback'] = f"放弃原因: {feedback}"
            
            return self.update(tracking_id, updates)
        except Exception as e:
            print(f"更新跟踪状态失败: {e}")
            return False
    
    def set_next_check_date(self, tracking_id: str, days_from_now: int = 7) -> bool:
        """设置下次检查日期"""
        try:
            next_date = (date.today() + timedelta(days=days_from_now)).isoformat()
            return self.update(tracking_id, {'next_check_date': next_date})
        except Exception as e:
            print(f"设置检查日期失败: {e}")
            return False
    
    def add_milestone(self, tracking_id: str, description: str) -> bool:
        """添加里程碑"""
        try:
            tracking = self.get_by_id(tracking_id)
            if tracking:
                tracking.add_milestone(description)
                return self.update(tracking_id, {
                    'milestones': tracking.serialize_json_field(tracking.milestones)
                })
            return False
        except Exception as e:
            print(f"添加里程碑失败: {e}")
            return False