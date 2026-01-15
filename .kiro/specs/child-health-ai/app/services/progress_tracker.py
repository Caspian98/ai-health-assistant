"""
进度跟踪核心服务类
"""
import uuid
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Any, Tuple
from ..models.progress_tracking import ProgressTracking
from ..repositories.progress_tracking_repository import ProgressTrackingRepository
from ..repositories.child_repository import ChildRepository
from .child_profile_manager import ChildProfileManager

class ProgressTracker:
    """进度跟踪核心服务类"""
    
    def __init__(self, db_connection=None):
        if db_connection:
            # For testing, we need to create repositories with custom db connection
            self.progress_repo = ProgressTrackingRepository()
            self.progress_repo.db = db_connection
            self.child_repo = ChildRepository()
            self.child_repo.db = db_connection
            self.child_manager = ChildProfileManager(self.child_repo)
        else:
            # Normal operation using Flask's get_db()
            self.progress_repo = ProgressTrackingRepository()
            self.child_repo = ChildRepository()
            self.child_manager = ChildProfileManager(self.child_repo)
    
    def create_tracking(self, child_id: str, advice_content: str, 
                       advice_type: str = 'general', 
                       check_interval_days: int = 7) -> Optional[str]:
        """
        创建新的进度跟踪记录
        
        Args:
            child_id: 儿童ID
            advice_content: 建议内容
            advice_type: 建议类型
            check_interval_days: 检查间隔天数
            
        Returns:
            跟踪记录ID，失败返回None
        """
        try:
            # 验证儿童是否存在
            child = self.child_repo.get_by_id(child_id)
            if not child:
                print(f"儿童不存在: {child_id}")
                return None
            
            # 生成建议ID
            advice_id = str(uuid.uuid4())
            
            # 创建跟踪记录
            tracking_data = {
                'id': str(uuid.uuid4()),
                'child_id': child_id,
                'advice_id': advice_id,
                'advice_content': advice_content,
                'advice_type': advice_type,
                'implementation_status': 'not_started',
                'next_check_date': (date.today() + timedelta(days=check_interval_days)).isoformat(),
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            tracking = ProgressTracking.from_dict(tracking_data)
            
            if self.progress_repo.create(tracking):
                print(f"创建进度跟踪成功: {tracking.id}")
                return tracking.id
            else:
                print("创建进度跟踪失败")
                return None
                
        except Exception as e:
            print(f"创建进度跟踪异常: {e}")
            return None
    
    def start_implementation(self, tracking_id: str) -> bool:
        """
        开始实施建议
        
        Args:
            tracking_id: 跟踪记录ID
            
        Returns:
            是否成功
        """
        try:
            tracking = self.progress_repo.get_by_id(tracking_id)
            if not tracking:
                print(f"跟踪记录不存在: {tracking_id}")
                return False
            
            if tracking.implementation_status != 'not_started':
                print(f"跟踪记录状态不正确: {tracking.implementation_status}")
                return False
            
            # 更新状态为进行中
            success = self.progress_repo.update_status(tracking_id, 'in_progress')
            
            if success:
                print(f"开始实施建议: {tracking_id}")
                # 设置下次检查日期（7天后）
                self.progress_repo.set_next_check_date(tracking_id, 7)
            
            return success
            
        except Exception as e:
            print(f"开始实施建议异常: {e}")
            return False
    
    def complete_implementation(self, tracking_id: str, effectiveness_rating: int, 
                              feedback: str = '') -> bool:
        """
        完成建议实施
        
        Args:
            tracking_id: 跟踪记录ID
            effectiveness_rating: 效果评分 (1-5)
            feedback: 家长反馈
            
        Returns:
            是否成功
        """
        try:
            if not (1 <= effectiveness_rating <= 5):
                print(f"效果评分无效: {effectiveness_rating}")
                return False
            
            tracking = self.progress_repo.get_by_id(tracking_id)
            if not tracking:
                print(f"跟踪记录不存在: {tracking_id}")
                return False
            
            # 更新状态为已完成
            success = self.progress_repo.update_status(
                tracking_id, 'completed', effectiveness_rating, feedback
            )
            
            if success:
                print(f"完成建议实施: {tracking_id}, 评分: {effectiveness_rating}")
                
                # 如果效果不佳（评分<=2），建议创建后续跟踪
                if effectiveness_rating <= 2:
                    self._suggest_follow_up(tracking_id)
            
            return success
            
        except Exception as e:
            print(f"完成建议实施异常: {e}")
            return False
    
    def abandon_implementation(self, tracking_id: str, reason: str = '') -> bool:
        """
        放弃建议实施
        
        Args:
            tracking_id: 跟踪记录ID
            reason: 放弃原因
            
        Returns:
            是否成功
        """
        try:
            tracking = self.progress_repo.get_by_id(tracking_id)
            if not tracking:
                print(f"跟踪记录不存在: {tracking_id}")
                return False
            
            success = self.progress_repo.update_status(tracking_id, 'abandoned', feedback=reason)
            
            if success:
                print(f"放弃建议实施: {tracking_id}, 原因: {reason}")
            
            return success
            
        except Exception as e:
            print(f"放弃建议实施异常: {e}")
            return False
    
    def add_milestone(self, tracking_id: str, description: str) -> bool:
        """
        添加实施里程碑
        
        Args:
            tracking_id: 跟踪记录ID
            description: 里程碑描述
            
        Returns:
            是否成功
        """
        try:
            success = self.progress_repo.add_milestone(tracking_id, description)
            
            if success:
                print(f"添加里程碑成功: {tracking_id} - {description}")
            
            return success
            
        except Exception as e:
            print(f"添加里程碑异常: {e}")
            return False
    
    def collect_feedback(self, tracking_id: str, feedback: str, 
                        rating: Optional[int] = None) -> bool:
        """
        收集家长反馈
        
        Args:
            tracking_id: 跟踪记录ID
            feedback: 反馈内容
            rating: 可选的效果评分
            
        Returns:
            是否成功
        """
        try:
            tracking = self.progress_repo.get_by_id(tracking_id)
            if not tracking:
                print(f"跟踪记录不存在: {tracking_id}")
                return False
            
            updates = {'parent_feedback': feedback}
            
            if rating is not None and 1 <= rating <= 5:
                updates['effectiveness_rating'] = rating
            
            success = self.progress_repo.update(tracking_id, updates)
            
            if success:
                print(f"收集反馈成功: {tracking_id}")
            
            return success
            
        except Exception as e:
            print(f"收集反馈异常: {e}")
            return False
    
    def get_child_progress_summary(self, child_id: str) -> Dict[str, Any]:
        """
        获取儿童进度总结
        
        Args:
            child_id: 儿童ID
            
        Returns:
            进度总结信息
        """
        try:
            # 获取基本统计
            status_stats = self.progress_repo.get_status_statistics(child_id)
            effectiveness_stats = self.progress_repo.get_effectiveness_statistics(child_id)
            
            # 获取活跃跟踪
            active_trackings = self.progress_repo.get_active_trackings(child_id)
            
            # 获取过期跟踪
            overdue_trackings = self.progress_repo.get_overdue_trackings(child_id)
            
            # 获取最近完成的跟踪
            recent_completed = self.progress_repo.get_completed_trackings(child_id, 30)
            
            return {
                'child_id': child_id,
                'status_statistics': status_stats,
                'effectiveness_statistics': effectiveness_stats,
                'active_trackings_count': len(active_trackings),
                'overdue_trackings_count': len(overdue_trackings),
                'recent_completed_count': len(recent_completed),
                'active_trackings': [t.to_dict() for t in active_trackings],
                'overdue_trackings': [t.to_dict() for t in overdue_trackings],
                'recent_completed': [t.to_dict() for t in recent_completed[:5]]  # 最近5个
            }
            
        except Exception as e:
            print(f"获取进度总结异常: {e}")
            return {}
    
    def get_tracking_details(self, tracking_id: str) -> Optional[Dict[str, Any]]:
        """
        获取跟踪详情
        
        Args:
            tracking_id: 跟踪记录ID
            
        Returns:
            跟踪详情，失败返回None
        """
        try:
            tracking = self.progress_repo.get_by_id(tracking_id)
            if not tracking:
                return None
            
            # 获取儿童信息
            child = self.child_repo.get_by_id(tracking.child_id)
            child_info = child.to_dict() if child else {}
            
            tracking_dict = tracking.to_dict()
            tracking_dict['child_info'] = child_info
            
            return tracking_dict
            
        except Exception as e:
            print(f"获取跟踪详情异常: {e}")
            return None
    
    def check_overdue_trackings(self) -> List[Dict[str, Any]]:
        """
        检查所有过期的跟踪记录
        
        Returns:
            过期跟踪记录列表
        """
        try:
            overdue_trackings = self.progress_repo.get_overdue_trackings()
            
            result = []
            for tracking in overdue_trackings:
                child = self.child_repo.get_by_id(tracking.child_id)
                
                result.append({
                    'tracking': tracking.to_dict(),
                    'child': child.to_dict() if child else {},
                    'overdue_days': (date.today() - tracking.next_check_date).days if tracking.next_check_date else 0
                })
            
            return result
            
        except Exception as e:
            print(f"检查过期跟踪异常: {e}")
            return []
    
    def generate_progress_report(self, child_id: str, days: int = 30) -> Dict[str, Any]:
        """
        生成进度报告
        
        Args:
            child_id: 儿童ID
            days: 报告时间范围（天数）
            
        Returns:
            进度报告
        """
        try:
            # 获取儿童信息
            child = self.child_repo.get_by_id(child_id)
            if not child:
                return {}
            
            # 获取时间范围内的跟踪记录
            all_trackings = self.progress_repo.get_by_child_id(child_id)
            
            # 过滤时间范围
            cutoff_date = datetime.now() - timedelta(days=days)
            recent_trackings = [
                t for t in all_trackings 
                if datetime.fromisoformat(t.created_at.replace('Z', '+00:00')) >= cutoff_date
            ]
            
            # 统计分析
            total_count = len(recent_trackings)
            completed_count = len([t for t in recent_trackings if t.implementation_status == 'completed'])
            in_progress_count = len([t for t in recent_trackings if t.implementation_status == 'in_progress'])
            abandoned_count = len([t for t in recent_trackings if t.implementation_status == 'abandoned'])
            
            # 效果分析
            rated_trackings = [t for t in recent_trackings if t.effectiveness_rating is not None]
            avg_rating = sum(t.effectiveness_rating for t in rated_trackings) / len(rated_trackings) if rated_trackings else 0
            
            return {
                'child_info': child.to_dict(),
                'report_period_days': days,
                'total_trackings': total_count,
                'completed_count': completed_count,
                'in_progress_count': in_progress_count,
                'abandoned_count': abandoned_count,
                'completion_rate': round(completed_count / total_count * 100, 1) if total_count > 0 else 0,
                'average_effectiveness': round(avg_rating, 2),
                'recent_trackings': [t.to_dict() for t in recent_trackings],
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"生成进度报告异常: {e}")
            return {}
    
    def _suggest_follow_up(self, tracking_id: str):
        """
        建议后续跟踪（内部方法）
        
        Args:
            tracking_id: 原跟踪记录ID
        """
        try:
            tracking = self.progress_repo.get_by_id(tracking_id)
            if tracking:
                print(f"建议为跟踪记录 {tracking_id} 创建后续跟踪，因为效果评分较低")
                # 这里可以添加自动创建后续跟踪的逻辑
                # 或者发送通知给家长
                
        except Exception as e:
            print(f"建议后续跟踪异常: {e}")
    
    def update_check_schedule(self, tracking_id: str, days_from_now: int) -> bool:
        """
        更新检查计划
        
        Args:
            tracking_id: 跟踪记录ID
            days_from_now: 从现在开始的天数
            
        Returns:
            是否成功
        """
        try:
            return self.progress_repo.set_next_check_date(tracking_id, days_from_now)
            
        except Exception as e:
            print(f"更新检查计划异常: {e}")
            return False
    
    def get_effectiveness_trends(self, child_id: str, months: int = 6) -> Dict[str, Any]:
        """
        获取效果趋势分析
        
        Args:
            child_id: 儿童ID
            months: 分析月数
            
        Returns:
            趋势分析数据
        """
        try:
            # 获取指定时间范围内的已完成跟踪
            cutoff_date = datetime.now() - timedelta(days=months * 30)
            all_trackings = self.progress_repo.get_by_child_id(child_id, 'completed')
            
            # 过滤时间范围并按月分组
            monthly_data = {}
            for tracking in all_trackings:
                if tracking.effectiveness_rating is not None:
                    created_date = datetime.fromisoformat(tracking.created_at.replace('Z', '+00:00'))
                    if created_date >= cutoff_date:
                        month_key = created_date.strftime('%Y-%m')
                        if month_key not in monthly_data:
                            monthly_data[month_key] = []
                        monthly_data[month_key].append(tracking.effectiveness_rating)
            
            # 计算每月平均效果
            monthly_averages = {}
            for month, ratings in monthly_data.items():
                monthly_averages[month] = round(sum(ratings) / len(ratings), 2)
            
            return {
                'child_id': child_id,
                'analysis_months': months,
                'monthly_averages': monthly_averages,
                'overall_trend': self._calculate_trend(list(monthly_averages.values())),
                'total_completed': len([t for t in all_trackings if t.effectiveness_rating is not None])
            }
            
        except Exception as e:
            print(f"获取效果趋势异常: {e}")
            return {}
    
    def _calculate_trend(self, values: List[float]) -> str:
        """
        计算趋势方向
        
        Args:
            values: 数值列表
            
        Returns:
            趋势描述
        """
        if len(values) < 2:
            return 'insufficient_data'
        
        # 简单的线性趋势计算
        first_half = sum(values[:len(values)//2]) / (len(values)//2)
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
        
        diff = second_half - first_half
        
        if diff > 0.3:
            return 'improving'
        elif diff < -0.3:
            return 'declining'
        else:
            return 'stable'