"""
测试安全功能集成
"""
import pytest
from app.services.encryption_service import EncryptionService
from app.services.access_control_service import AccessControlService
from app.services.audit_logger import AuditLogger, AuditAction
import tempfile
import os


class TestSecurityIntegration:
    """测试安全功能集成"""
    
    def setup_method(self):
        """测试前设置"""
        self.encryption_service = EncryptionService("test_password")
        self.access_control = AccessControlService()
        
        # 创建临时日志文件
        self.temp_log_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log')
        self.temp_log_file.close()
        self.audit_logger = AuditLogger(self.temp_log_file.name)
        
        # 测试数据
        self.test_child_data = {
            "id": "child_001",
            "parent_id": "parent_001",
            "name": "小明",
            "birth_date": "2019-01-01",
            "gender": "male",
            "current_age_months": 60,
            "age_group": "0-6",
            "special_conditions": "过敏体质"
        }
    
    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_log_file.name):
            os.unlink(self.temp_log_file.name)
    
    def test_complete_security_workflow(self):
        """测试完整的安全工作流程"""
        # 1. 生成访问令牌
        permissions = self.access_control.get_user_permissions("parent_001")
        token = self.access_control.generate_access_token("parent_001", permissions)
        
        # 2. 验证权限
        assert self.access_control.check_permission(token, 'child_profile', 'write') == True
        
        # 3. 加密敏感数据
        sensitive_fields = ['name', 'special_conditions']
        encrypted_data = self.encryption_service.encrypt_sensitive_fields(
            self.test_child_data, sensitive_fields
        )
        
        # 验证敏感字段已加密
        assert encrypted_data['name'] != self.test_child_data['name']
        assert encrypted_data['special_conditions'] != self.test_child_data['special_conditions']
        assert encrypted_data['id'] == self.test_child_data['id']  # 非敏感字段未加密
        
        # 4. 记录审计日志
        self.audit_logger.log_child_data_access(
            parent_id="parent_001",
            child_id="child_001",
            action=AuditAction.CREATE,
            data_fields=list(self.test_child_data.keys()),
            success=True,
            ip_address="192.168.1.1"
        )
        
        # 5. 解密数据
        decrypted_data = self.encryption_service.decrypt_sensitive_fields(
            encrypted_data, sensitive_fields
        )
        
        # 验证解密后数据正确
        assert decrypted_data == self.test_child_data
        
        # 6. 验证审计日志
        history = self.audit_logger.get_user_access_history("parent_001", limit=10)
        assert len(history) == 1
        assert history[0]['parent_id'] == "parent_001"
        assert history[0]['child_id'] == "child_001"
        assert history[0]['action'] == "CREATE"
        assert history[0]['success'] == True
    
    def test_permission_denied_workflow(self):
        """测试权限拒绝工作流程"""
        # 1. 生成受限权限的令牌
        limited_permissions = {
            'child_profile': self.access_control.PERMISSION_LEVELS['read']  # 只有读权限
        }
        token = self.access_control.generate_access_token("parent_001", limited_permissions)
        
        # 2. 尝试写操作应该被拒绝
        assert self.access_control.check_permission(token, 'child_profile', 'write') == False
        
        # 3. 记录权限拒绝日志
        self.audit_logger.log_access(
            user_id="parent_001",
            action=AuditAction.CREATE,
            resource_type="child_profile",
            resource_id="child_001",
            success=False,
            details={'reason': 'permission_denied'},
            ip_address="192.168.1.1"
        )
        
        # 4. 验证安全事件记录
        self.audit_logger.log_security_event(
            event_type="PERMISSION_DENIED",
            user_id="parent_001",
            details={'resource': 'child_profile', 'action': 'write'}
        )
        
        # 5. 验证日志记录
        history = self.audit_logger.get_user_access_history("parent_001", limit=10)
        assert len(history) == 2  # 一个访问日志，一个安全事件日志
        
        # 查找访问失败的日志
        access_logs = [log for log in history if log.get('action') == 'CREATE']
        assert len(access_logs) == 1
        assert access_logs[0]['success'] == False
        assert access_logs[0]['details']['reason'] == 'permission_denied'
        
        security_events = self.audit_logger.get_security_events(hours=1)
        assert len(security_events) == 1
        assert security_events[0]['security_event_type'] == "PERMISSION_DENIED"
    
    def test_encryption_failure_handling(self):
        """测试加密失败处理"""
        # 使用不同的加密服务尝试解密
        encryption_service1 = EncryptionService("password1")
        encryption_service2 = EncryptionService("password2")
        
        # 用第一个服务加密
        encrypted_data = encryption_service1.encrypt_data("敏感数据")
        
        # 用第二个服务尝试解密应该失败
        with pytest.raises(Exception):
            encryption_service2.decrypt_data(encrypted_data)
        
        # 记录加密失败日志
        self.audit_logger.log_data_encryption(
            user_id="parent_001",
            data_type="child_profile",
            operation="decrypt",
            success=False,
            error_message="Invalid encryption key"
        )
        
        # 验证错误日志
        history = self.audit_logger.get_user_access_history("parent_001", limit=10)
        assert len(history) == 1
        assert history[0]['success'] == False
        assert history[0]['error_message'] == "Invalid encryption key"
    
    def test_token_expiration_security(self):
        """测试令牌过期安全机制"""
        # 设置短期过期时间
        self.access_control.session_timeout = 1
        
        # 生成令牌
        permissions = self.access_control.get_user_permissions("parent_001")
        token = self.access_control.generate_access_token("parent_001", permissions)
        
        # 立即验证应该有效
        assert self.access_control.validate_access_token(token) is not None
        
        # 等待过期
        import time
        time.sleep(1.1)
        
        # 验证令牌已过期
        assert self.access_control.validate_access_token(token) is None
        
        # 尝试使用过期令牌应该失败
        assert self.access_control.check_permission(token, 'child_profile', 'read') == False
    
    def test_failed_login_lockout(self):
        """测试登录失败锁定机制"""
        user_identifier = "parent_001"
        
        # 模拟多次失败尝试
        for i in range(self.access_control.max_failed_attempts):
            self.access_control.record_failed_attempt(user_identifier)
            
            # 记录失败尝试日志
            self.audit_logger.log_security_event(
                event_type="FAILED_LOGIN_ATTEMPT",
                user_id=user_identifier,
                details={'attempt_number': i + 1}
            )
        
        # 验证账户被锁定
        assert self.access_control.is_locked(user_identifier) == True
        
        # 记录账户锁定事件
        self.audit_logger.log_security_event(
            event_type="ACCOUNT_LOCKED",
            user_id=user_identifier,
            details={'reason': 'too_many_failed_attempts'}
        )
        
        # 验证安全事件记录
        security_events = self.audit_logger.get_security_events(hours=1)
        lockout_events = [e for e in security_events if e['security_event_type'] == 'ACCOUNT_LOCKED']
        assert len(lockout_events) == 1
        assert lockout_events[0]['user_id'] == user_identifier