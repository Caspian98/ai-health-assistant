"""
测试审计日志服务
"""
import pytest
import os
import json
import tempfile
from datetime import datetime
from app.services.audit_logger import AuditLogger, AuditAction, LogLevel


class TestAuditLogger:
    """测试审计日志服务类"""
    
    def setup_method(self):
        """测试前设置"""
        # 使用临时文件作为日志文件
        self.temp_log_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log')
        self.temp_log_file.close()
        self.audit_logger = AuditLogger(self.temp_log_file.name)
    
    def teardown_method(self):
        """测试后清理"""
        # 删除临时日志文件
        if os.path.exists(self.temp_log_file.name):
            os.unlink(self.temp_log_file.name)
    
    def test_log_access(self):
        """测试访问日志记录"""
        self.audit_logger.log_access(
            user_id="parent_001",
            action=AuditAction.READ,
            resource_type="child_profile",
            resource_id="child_001",
            success=True,
            details={"test": "data"},
            ip_address="192.168.1.1",
            user_agent="TestAgent/1.0"
        )
        
        # 验证日志文件存在且有内容
        assert os.path.exists(self.temp_log_file.name)
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['user_id'] == "parent_001"
        assert log_entry['action'] == "READ"
        assert log_entry['resource_type'] == "child_profile"
        assert log_entry['resource_id'] == "child_001"
        assert log_entry['success'] == True
        assert log_entry['ip_address'] == "192.168.1.1"
        assert log_entry['user_agent'] == "TestAgent/1.0"
        assert log_entry['details'] == {"test": "data"}
        assert log_entry['level'] == "INFO"
    
    def test_log_security_event(self):
        """测试安全事件日志记录"""
        self.audit_logger.log_security_event(
            event_type="FAILED_LOGIN",
            user_id="parent_001",
            severity=LogLevel.WARNING,
            details={"attempts": 3},
            ip_address="192.168.1.1"
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['event_type'] == "SECURITY_EVENT"
        assert log_entry['security_event_type'] == "FAILED_LOGIN"
        assert log_entry['user_id'] == "parent_001"
        assert log_entry['severity'] == "WARNING"
        assert log_entry['ip_address'] == "192.168.1.1"
        assert log_entry['details'] == {"attempts": 3}
        assert log_entry['level'] == "WARNING"
    
    def test_log_data_encryption(self):
        """测试数据加密日志记录"""
        self.audit_logger.log_data_encryption(
            user_id="parent_001",
            data_type="child_profile",
            operation="encrypt",
            success=True
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['event_type'] == "DATA_ENCRYPTION"
        assert log_entry['user_id'] == "parent_001"
        assert log_entry['data_type'] == "child_profile"
        assert log_entry['operation'] == "encrypt"
        assert log_entry['success'] == True
        assert log_entry['error_message'] is None
        assert log_entry['level'] == "INFO"
    
    def test_log_data_encryption_failure(self):
        """测试数据加密失败日志记录"""
        self.audit_logger.log_data_encryption(
            user_id="parent_001",
            data_type="child_profile",
            operation="decrypt",
            success=False,
            error_message="Invalid encryption key"
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['success'] == False
        assert log_entry['error_message'] == "Invalid encryption key"
        assert log_entry['level'] == "ERROR"
    
    def test_log_child_data_access(self):
        """测试儿童数据访问日志记录"""
        self.audit_logger.log_child_data_access(
            parent_id="parent_001",
            child_id="child_001",
            action=AuditAction.UPDATE,
            data_fields=["name", "age", "special_conditions"],
            success=True,
            ip_address="192.168.1.1"
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['event_type'] == "CHILD_DATA_ACCESS"
        assert log_entry['parent_id'] == "parent_001"
        assert log_entry['child_id'] == "child_001"
        assert log_entry['action'] == "UPDATE"
        assert log_entry['data_fields'] == ["name", "age", "special_conditions"]
        assert log_entry['success'] == True
        assert log_entry['ip_address'] == "192.168.1.1"
        assert log_entry['details']['sensitive_data_accessed'] == True  # 因为包含name和special_conditions
    
    def test_log_child_data_access_non_sensitive(self):
        """测试非敏感儿童数据访问日志记录"""
        self.audit_logger.log_child_data_access(
            parent_id="parent_001",
            child_id="child_001",
            action=AuditAction.READ,
            data_fields=["age", "gender"],
            success=True
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['details']['sensitive_data_accessed'] == False  # 不包含敏感字段
    
    def test_get_user_access_history(self):
        """测试获取用户访问历史"""
        # 记录多条日志
        self.audit_logger.log_access(
            user_id="parent_001",
            action=AuditAction.READ,
            resource_type="child_profile",
            resource_id="child_001",
            success=True
        )
        
        self.audit_logger.log_child_data_access(
            parent_id="parent_001",
            child_id="child_001",
            action=AuditAction.UPDATE,
            data_fields=["name"],
            success=True
        )
        
        # 记录其他用户的日志（不应该被包含）
        self.audit_logger.log_access(
            user_id="parent_002",
            action=AuditAction.READ,
            resource_type="child_profile",
            resource_id="child_002",
            success=True
        )
        
        # 获取用户访问历史
        history = self.audit_logger.get_user_access_history("parent_001", limit=10)
        
        assert len(history) == 2
        assert all(entry.get('user_id') == "parent_001" or entry.get('parent_id') == "parent_001" for entry in history)
    
    def test_get_security_events(self):
        """测试获取安全事件"""
        # 记录安全事件
        self.audit_logger.log_security_event(
            event_type="FAILED_LOGIN",
            user_id="parent_001",
            severity=LogLevel.WARNING
        )
        
        # 记录普通访问日志（不应该被包含）
        self.audit_logger.log_access(
            user_id="parent_001",
            action=AuditAction.READ,
            resource_type="child_profile",
            resource_id="child_001",
            success=True
        )
        
        # 获取安全事件
        events = self.audit_logger.get_security_events(hours=24)
        
        assert len(events) == 1
        assert events[0]['event_type'] == "SECURITY_EVENT"
        assert events[0]['security_event_type'] == "FAILED_LOGIN"
    
    def test_multiple_log_entries(self):
        """测试多条日志记录"""
        # 记录多条日志
        for i in range(5):
            self.audit_logger.log_access(
                user_id=f"parent_{i:03d}",
                action=AuditAction.READ,
                resource_type="child_profile",
                resource_id=f"child_{i:03d}",
                success=True
            )
        
        # 验证所有日志都被记录
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        assert len(lines) == 5
        
        # 验证每行都是有效的JSON
        for line in lines:
            log_entry = json.loads(line.strip())
            assert 'timestamp' in log_entry
            assert 'user_id' in log_entry
            assert 'action' in log_entry
    
    def test_unicode_logging(self):
        """测试Unicode字符日志记录"""
        self.audit_logger.log_access(
            user_id="家长_001",
            action=AuditAction.READ,
            resource_type="儿童档案",
            resource_id="儿童_001",
            success=True,
            details={"消息": "测试中文日志"}
        )
        
        with open(self.temp_log_file.name, 'r', encoding='utf-8') as f:
            log_content = f.read().strip()
            log_entry = json.loads(log_content)
        
        assert log_entry['user_id'] == "家长_001"
        assert log_entry['resource_type'] == "儿童档案"
        assert log_entry['details']['消息'] == "测试中文日志"