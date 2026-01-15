"""
测试访问控制服务
"""
import pytest
import time
from app.services.access_control_service import (
    AccessControlService, 
    PermissionDeniedError, 
    TokenExpiredError
)


class TestAccessControlService:
    """测试访问控制服务类"""
    
    def setup_method(self):
        """测试前设置"""
        self.access_control = AccessControlService()
        self.test_parent_id = "parent_001"
        self.test_permissions = {
            'child_profile': self.access_control.PERMISSION_LEVELS['write'],
            'growth_record': self.access_control.PERMISSION_LEVELS['read'],
            'sensitive_data': self.access_control.PERMISSION_LEVELS['read']
        }
    
    def test_generate_access_token(self):
        """测试生成访问令牌"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        # 验证令牌信息
        token_info = self.access_control.validate_access_token(token)
        assert token_info is not None
        assert token_info['parent_id'] == self.test_parent_id
        assert token_info['permissions'] == self.test_permissions
    
    def test_validate_access_token(self):
        """测试验证访问令牌"""
        # 生成有效令牌
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 验证有效令牌
        token_info = self.access_control.validate_access_token(token)
        assert token_info is not None
        assert token_info['parent_id'] == self.test_parent_id
        
        # 验证无效令牌
        invalid_token_info = self.access_control.validate_access_token("invalid_token")
        assert invalid_token_info is None
    
    def test_check_permission_valid(self):
        """测试有效权限检查"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 检查有权限的操作
        assert self.access_control.check_permission(token, 'child_profile', 'write') == True
        assert self.access_control.check_permission(token, 'child_profile', 'read') == True
        assert self.access_control.check_permission(token, 'growth_record', 'read') == True
    
    def test_check_permission_insufficient(self):
        """测试权限不足的情况"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 检查权限不足的操作
        assert self.access_control.check_permission(token, 'growth_record', 'write') == False
        assert self.access_control.check_permission(token, 'child_profile', 'admin') == False
    
    def test_check_permission_invalid_resource(self):
        """测试无效资源类型"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 检查无效资源类型
        assert self.access_control.check_permission(token, 'invalid_resource', 'read') == False
    
    def test_check_permission_invalid_level(self):
        """测试无效权限级别"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 检查无效权限级别
        assert self.access_control.check_permission(token, 'child_profile', 'invalid_level') == False
    
    def test_check_child_access(self):
        """测试儿童访问权限检查"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 这里假设验证通过（实际实现中需要查询数据库）
        assert self.access_control.check_child_access(token, "child_001") == True
    
    def test_record_failed_attempt(self):
        """测试记录失败尝试"""
        identifier = "test_user"
        
        # 记录失败尝试
        self.access_control.record_failed_attempt(identifier)
        
        # 验证失败记录存在
        assert identifier in self.access_control._failed_attempts
        assert self.access_control._failed_attempts[identifier]['count'] == 1
    
    def test_account_lockout(self):
        """测试账户锁定机制"""
        identifier = "test_user"
        
        # 记录多次失败尝试
        for _ in range(self.access_control.max_failed_attempts):
            self.access_control.record_failed_attempt(identifier)
        
        # 验证账户被锁定
        assert self.access_control.is_locked(identifier) == True
    
    def test_clear_failed_attempts(self):
        """测试清除失败尝试记录"""
        identifier = "test_user"
        
        # 记录失败尝试
        self.access_control.record_failed_attempt(identifier)
        assert identifier in self.access_control._failed_attempts
        
        # 清除失败记录
        self.access_control.clear_failed_attempts(identifier)
        assert identifier not in self.access_control._failed_attempts
    
    def test_revoke_token(self):
        """测试撤销访问令牌"""
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 验证令牌有效
        assert self.access_control.validate_access_token(token) is not None
        
        # 撤销令牌
        assert self.access_control.revoke_token(token) == True
        
        # 验证令牌已失效
        assert self.access_control.validate_access_token(token) is None
        
        # 再次撤销应该返回False
        assert self.access_control.revoke_token(token) == False
    
    def test_token_expiration(self):
        """测试令牌过期"""
        # 创建短期令牌（1秒过期）
        self.access_control.session_timeout = 1
        
        token = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        
        # 立即验证应该有效
        assert self.access_control.validate_access_token(token) is not None
        
        # 等待过期
        time.sleep(1.1)
        
        # 验证令牌已过期
        assert self.access_control.validate_access_token(token) is None
    
    def test_cleanup_expired_tokens(self):
        """测试清理过期令牌"""
        # 创建短期令牌
        self.access_control.session_timeout = 1
        
        token1 = self.access_control.generate_access_token(
            self.test_parent_id, self.test_permissions
        )
        token2 = self.access_control.generate_access_token(
            "parent_002", self.test_permissions
        )
        
        # 等待过期
        time.sleep(1.1)
        
        # 清理过期令牌
        self.access_control.cleanup_expired_tokens()
        
        # 验证令牌已被清理
        assert token1 not in self.access_control._access_tokens
        assert token2 not in self.access_control._access_tokens
    
    def test_get_user_permissions(self):
        """测试获取用户权限"""
        permissions = self.access_control.get_user_permissions(self.test_parent_id)
        
        assert isinstance(permissions, dict)
        assert 'child_profile' in permissions
        assert 'growth_record' in permissions
        assert permissions['child_profile'] == self.access_control.PERMISSION_LEVELS['write']
    
    def test_permission_levels(self):
        """测试权限级别定义"""
        levels = self.access_control.PERMISSION_LEVELS
        
        assert levels['read'] < levels['write']
        assert levels['write'] < levels['admin']
    
    def test_resource_types(self):
        """测试资源类型定义"""
        resources = self.access_control.RESOURCE_TYPES
        
        assert 'child_profile' in resources
        assert 'growth_record' in resources
        assert 'progress_tracking' in resources
        assert 'sensitive_data' in resources