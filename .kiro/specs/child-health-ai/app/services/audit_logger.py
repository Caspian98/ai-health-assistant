"""
审计日志服务
实现敏感数据的访问日志记录
"""
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from enum import Enum
import os


class LogLevel(Enum):
    """日志级别"""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AuditAction(Enum):
    """审计动作类型"""
    CREATE = "CREATE"
    READ = "READ"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    ACCESS_DENIED = "ACCESS_DENIED"
    ENCRYPTION = "ENCRYPTION"
    DECRYPTION = "DECRYPTION"


class AuditLogger:
    """审计日志记录器"""
    
    def __init__(self, log_file_path: str = "logs/audit.log"):
        """
        初始化审计日志记录器
        
        Args:
            log_file_path: 日志文件路径
        """
        self.log_file_path = log_file_path
        self._ensure_log_directory()
    
    def _ensure_log_directory(self):
        """确保日志目录存在"""
        log_dir = os.path.dirname(self.log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
    
    def log_access(self, 
                   user_id: str,
                   action: AuditAction,
                   resource_type: str,
                   resource_id: str,
                   success: bool = True,
                   details: Optional[Dict[str, Any]] = None,
                   ip_address: Optional[str] = None,
                   user_agent: Optional[str] = None):
        """
        记录访问日志
        
        Args:
            user_id: 用户ID
            action: 操作类型
            resource_type: 资源类型
            resource_id: 资源ID
            success: 操作是否成功
            details: 额外详情
            ip_address: IP地址
            user_agent: 用户代理
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'action': action.value,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'success': success,
            'ip_address': ip_address,
            'user_agent': user_agent,
            'details': details or {}
        }
        
        self._write_log_entry(log_entry, LogLevel.INFO if success else LogLevel.WARNING)
    
    def log_security_event(self,
                          event_type: str,
                          user_id: Optional[str] = None,
                          severity: LogLevel = LogLevel.WARNING,
                          details: Optional[Dict[str, Any]] = None,
                          ip_address: Optional[str] = None):
        """
        记录安全事件
        
        Args:
            event_type: 事件类型
            user_id: 用户ID
            severity: 严重程度
            details: 事件详情
            ip_address: IP地址
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': 'SECURITY_EVENT',
            'security_event_type': event_type,
            'user_id': user_id,
            'severity': severity.value,
            'ip_address': ip_address,
            'details': details or {}
        }
        
        self._write_log_entry(log_entry, severity)
    
    def log_data_encryption(self,
                           user_id: str,
                           data_type: str,
                           operation: str,  # 'encrypt' or 'decrypt'
                           success: bool = True,
                           error_message: Optional[str] = None):
        """
        记录数据加密/解密操作
        
        Args:
            user_id: 用户ID
            data_type: 数据类型
            operation: 操作类型（加密/解密）
            success: 操作是否成功
            error_message: 错误消息
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': 'DATA_ENCRYPTION',
            'user_id': user_id,
            'data_type': data_type,
            'operation': operation,
            'success': success,
            'error_message': error_message,
            'details': {}
        }
        
        self._write_log_entry(log_entry, LogLevel.INFO if success else LogLevel.ERROR)
    
    def log_child_data_access(self,
                             parent_id: str,
                             child_id: str,
                             action: AuditAction,
                             data_fields: List[str],
                             success: bool = True,
                             ip_address: Optional[str] = None):
        """
        记录儿童数据访问
        
        Args:
            parent_id: 家长ID
            child_id: 儿童ID
            action: 操作类型
            data_fields: 访问的数据字段
            success: 操作是否成功
            ip_address: IP地址
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': 'CHILD_DATA_ACCESS',
            'parent_id': parent_id,
            'child_id': child_id,
            'action': action.value,
            'data_fields': data_fields,
            'success': success,
            'ip_address': ip_address,
            'details': {
                'sensitive_data_accessed': any(field in ['name', 'birth_date', 'special_conditions'] for field in data_fields)
            }
        }
        
        self._write_log_entry(log_entry, LogLevel.INFO if success else LogLevel.WARNING)
    
    def _write_log_entry(self, log_entry: Dict[str, Any], level: LogLevel):
        """
        写入日志条目
        
        Args:
            log_entry: 日志条目
            level: 日志级别
        """
        try:
            # 添加日志级别
            log_entry['level'] = level.value
            
            # 转换为JSON字符串
            log_line = json.dumps(log_entry, ensure_ascii=False, separators=(',', ':'))
            
            # 写入文件
            with open(self.log_file_path, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
                
        except Exception as e:
            # 如果日志写入失败，至少打印到控制台
            print(f"Failed to write audit log: {e}")
            print(f"Log entry: {log_entry}")
    
    def get_user_access_history(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取用户访问历史
        
        Args:
            user_id: 用户ID
            limit: 返回记录数限制
            
        Returns:
            访问历史记录列表
        """
        history = []
        
        try:
            if not os.path.exists(self.log_file_path):
                return history
            
            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # 从后往前读取，获取最新的记录
            for line in reversed(lines):
                if len(history) >= limit:
                    break
                    
                try:
                    log_entry = json.loads(line.strip())
                    if log_entry.get('user_id') == user_id or log_entry.get('parent_id') == user_id:
                        history.append(log_entry)
                except json.JSONDecodeError:
                    continue
                    
        except Exception as e:
            print(f"Failed to read audit log: {e}")
            
        return history
    
    def get_security_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        获取安全事件
        
        Args:
            hours: 获取最近多少小时的事件
            
        Returns:
            安全事件列表
        """
        events = []
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        try:
            if not os.path.exists(self.log_file_path):
                return events
            
            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line.strip())
                        
                        # 检查是否是安全事件
                        if log_entry.get('event_type') == 'SECURITY_EVENT':
                            # 检查时间范围
                            log_time = datetime.fromisoformat(log_entry['timestamp']).timestamp()
                            if log_time >= cutoff_time:
                                events.append(log_entry)
                                
                    except (json.JSONDecodeError, ValueError):
                        continue
                        
        except Exception as e:
            print(f"Failed to read security events: {e}")
            
        return events


# 全局审计日志实例
audit_logger = AuditLogger()