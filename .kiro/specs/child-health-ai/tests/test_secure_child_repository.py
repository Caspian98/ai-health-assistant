"""
测试安全儿童档案仓库
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch
from app.repositories.secure_child_repository import SecureChildRepository
from app.services.access_control_service import PermissionDeniedError
from app.services.encryption_service import EncryptionError


class TestSecureChildRepository:
    """测试安全儿童档案仓库类"""
    
    def setup_method(self):
        """测试前设置"""
        # 创建临时数据库
        self.temp_db = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db')
        self.temp_db.close()
        
        # 创建安全仓库实例
        with patch('app.database.get_db'):
            self.secure_repo = SecureChildRepository()
        
        # 测试数据
        self.test_child_data = {
            "parent_id": "parent_001",
            "name": "小明",
            "birth_date": "2019-01-01",
            "gender": "male",
            "current_age_months": 60,
            "age_group": "0-6",
            "special_conditions": "过敏体质"
        }
        
        self.test_access_token = "test_token_123"
        self.test_ip_address = "192.168.1.1"
    
    def teardown_method(self):
        """测试后清理"""
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    @patch('app.repositories.secure_child_repository.encryption_service')
    def test_create_with_security_success(self, mock_encryption, mock_audit, mock_access_control):
        """测试安全创建儿童档案成功"""
        # 模拟权限检查通过
        mock_access_control.check_permission.return_value = True
        
        # 模拟加密服务
        encrypted_data = self.test_child_data.copy()
        encrypted_data["name"] = "encrypted_name"
        encrypted_data["special_conditions"] = "encrypted_conditions"
        mock_encryption.encrypt_sensitive_fields.return_value = encrypted_data
        
        # 模拟父类创建方法
        with patch.object(self.secure_repo.__class__.__bases__[0], 'create', return_value="child_001"):
            result = self.secure_repo.create_with_security(
                self.test_child_data, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证结果
        assert result == "child_001"
        
        # 验证权限检查被调用
        mock_access_control.check_permission.assert_called_once_with(
            self.test_access_token, 'child_profile', 'write'
        )
        
        # 验证加密被调用
        mock_encryption.encrypt_sensitive_fields.assert_called_once_with(
            self.test_child_data, self.secure_repo.SENSITIVE_FIELDS
        )
        
        # 验证审计日志被记录
        assert mock_audit.log_child_data_access.called
        assert mock_audit.log_data_encryption.called
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    def test_create_with_security_permission_denied(self, mock_audit, mock_access_control):
        """测试创建儿童档案权限被拒绝"""
        # 模拟权限检查失败
        mock_access_control.check_permission.return_value = False
        
        # 验证抛出权限拒绝异常
        with pytest.raises(PermissionDeniedError):
            self.secure_repo.create_with_security(
                self.test_child_data, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证失败日志被记录
        mock_audit.log_access.assert_called_once()
        call_args = mock_audit.log_access.call_args[1]
        assert call_args['success'] == False
        assert call_args['details']['reason'] == 'permission_denied'
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    @patch('app.repositories.secure_child_repository.encryption_service')
    def test_get_by_id_with_security_success(self, mock_encryption, mock_audit, mock_access_control):
        """测试安全获取儿童档案成功"""
        child_id = "child_001"
        
        # 模拟权限检查通过
        mock_access_control.check_permission.return_value = True
        mock_access_control.check_child_access.return_value = True
        mock_access_control.validate_access_token.return_value = {
            'parent_id': 'parent_001'
        }
        
        # 模拟加密数据
        encrypted_data = self.test_child_data.copy()
        encrypted_data["name"] = "encrypted_name"
        encrypted_data["special_conditions"] = "encrypted_conditions"
        
        # 模拟解密服务
        mock_encryption.decrypt_sensitive_fields.return_value = self.test_child_data
        
        # 模拟父类获取方法
        with patch.object(self.secure_repo.__class__.__bases__[0], 'get_by_id', return_value=encrypted_data):
            result = self.secure_repo.get_by_id_with_security(
                child_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证结果
        assert result == self.test_child_data
        
        # 验证权限检查被调用
        mock_access_control.check_permission.assert_called_once_with(
            self.test_access_token, 'child_profile', 'read'
        )
        mock_access_control.check_child_access.assert_called_once_with(
            self.test_access_token, child_id
        )
        
        # 验证解密被调用
        mock_encryption.decrypt_sensitive_fields.assert_called_once_with(
            encrypted_data, self.secure_repo.SENSITIVE_FIELDS
        )
        
        # 验证审计日志被记录
        assert mock_audit.log_child_data_access.called
        assert mock_audit.log_data_encryption.called
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    def test_get_by_id_with_security_permission_denied(self, mock_audit, mock_access_control):
        """测试获取儿童档案权限被拒绝"""
        child_id = "child_001"
        
        # 模拟权限检查失败
        mock_access_control.check_permission.return_value = False
        
        # 验证抛出权限拒绝异常
        with pytest.raises(PermissionDeniedError):
            self.secure_repo.get_by_id_with_security(
                child_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证失败日志被记录
        mock_audit.log_access.assert_called_once()
        call_args = mock_audit.log_access.call_args[1]
        assert call_args['success'] == False
        assert call_args['details']['reason'] == 'permission_denied'
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    def test_get_by_id_with_security_child_access_denied(self, mock_audit, mock_access_control):
        """测试获取儿童档案时儿童访问权限被拒绝"""
        child_id = "child_001"
        
        # 模拟基本权限检查通过，但儿童访问权限失败
        mock_access_control.check_permission.return_value = True
        mock_access_control.check_child_access.return_value = False
        
        # 验证抛出权限拒绝异常
        with pytest.raises(PermissionDeniedError):
            self.secure_repo.get_by_id_with_security(
                child_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证失败日志被记录
        mock_audit.log_access.assert_called()
        call_args = mock_audit.log_access.call_args[1]
        assert call_args['success'] == False
        assert call_args['details']['reason'] == 'child_access_denied'
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    @patch('app.repositories.secure_child_repository.encryption_service')
    def test_update_with_security_success(self, mock_encryption, mock_audit, mock_access_control):
        """测试安全更新儿童档案成功"""
        child_id = "child_001"
        updates = {"name": "小明更新", "age": 61}
        
        # 模拟权限检查通过
        mock_access_control.check_permission.return_value = True
        mock_access_control.check_child_access.return_value = True
        mock_access_control.validate_access_token.return_value = {
            'parent_id': 'parent_001'
        }
        
        # 模拟加密服务
        encrypted_updates = updates.copy()
        encrypted_updates["name"] = "encrypted_name_updated"
        mock_encryption.encrypt_sensitive_fields.return_value = encrypted_updates
        
        # 模拟父类更新方法
        with patch.object(self.secure_repo.__class__.__bases__[0], 'update', return_value=True):
            result = self.secure_repo.update_with_security(
                child_id, 
                updates, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证结果
        assert result == True
        
        # 验证权限检查被调用
        mock_access_control.check_permission.assert_called_once_with(
            self.test_access_token, 'child_profile', 'write'
        )
        mock_access_control.check_child_access.assert_called_once_with(
            self.test_access_token, child_id
        )
        
        # 验证加密被调用
        mock_encryption.encrypt_sensitive_fields.assert_called_once_with(
            updates, self.secure_repo.SENSITIVE_FIELDS
        )
        
        # 验证审计日志被记录
        assert mock_audit.log_child_data_access.called
        assert mock_audit.log_data_encryption.called
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    def test_delete_with_security_success(self, mock_audit, mock_access_control):
        """测试安全删除儿童档案成功"""
        child_id = "child_001"
        
        # 模拟权限检查通过（删除需要admin权限）
        mock_access_control.check_permission.return_value = True
        mock_access_control.check_child_access.return_value = True
        mock_access_control.validate_access_token.return_value = {
            'parent_id': 'parent_001'
        }
        
        # 模拟父类删除方法
        with patch.object(self.secure_repo.__class__.__bases__[0], 'delete', return_value=True):
            result = self.secure_repo.delete_with_security(
                child_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证结果
        assert result == True
        
        # 验证权限检查被调用（删除需要admin权限）
        mock_access_control.check_permission.assert_called_once_with(
            self.test_access_token, 'child_profile', 'admin'
        )
        
        # 验证审计日志被记录
        assert mock_audit.log_child_data_access.called
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    @patch('app.repositories.secure_child_repository.encryption_service')
    def test_list_by_parent_with_security_success(self, mock_encryption, mock_audit, mock_access_control):
        """测试安全获取家长儿童列表成功"""
        parent_id = "parent_001"
        
        # 模拟权限检查通过
        mock_access_control.check_permission.return_value = True
        mock_access_control.validate_access_token.return_value = {
            'parent_id': parent_id
        }
        
        # 模拟加密数据列表
        encrypted_children = [
            {
                "id": "child_001",
                "name": "encrypted_name_1",
                "age": 60,
                "special_conditions": "encrypted_conditions_1"
            },
            {
                "id": "child_002", 
                "name": "encrypted_name_2",
                "age": 36,
                "special_conditions": None
            }
        ]
        
        # 模拟解密数据列表
        decrypted_children = [
            {
                "id": "child_001",
                "name": "小明",
                "age": 60,
                "special_conditions": "过敏体质"
            },
            {
                "id": "child_002",
                "name": "小红", 
                "age": 36,
                "special_conditions": None
            }
        ]
        
        mock_encryption.decrypt_sensitive_fields.side_effect = decrypted_children
        
        # 模拟父类列表方法
        with patch.object(self.secure_repo.__class__.__bases__[0], 'list_by_parent', return_value=encrypted_children):
            result = self.secure_repo.list_by_parent_with_security(
                parent_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证结果
        assert len(result) == 2
        assert result == decrypted_children
        
        # 验证权限检查被调用
        mock_access_control.check_permission.assert_called_once_with(
            self.test_access_token, 'child_profile', 'read'
        )
        
        # 验证解密被调用
        assert mock_encryption.decrypt_sensitive_fields.call_count == 2
        
        # 验证审计日志被记录
        assert mock_audit.log_access.called
    
    @patch('app.repositories.secure_child_repository.access_control_service')
    @patch('app.repositories.secure_child_repository.audit_logger')
    def test_list_by_parent_with_security_parent_mismatch(self, mock_audit, mock_access_control):
        """测试获取儿童列表时家长ID不匹配"""
        parent_id = "parent_001"
        
        # 模拟权限检查通过，但令牌中的parent_id不匹配
        mock_access_control.check_permission.return_value = True
        mock_access_control.validate_access_token.return_value = {
            'parent_id': 'parent_002'  # 不同的parent_id
        }
        
        # 验证抛出权限拒绝异常
        with pytest.raises(PermissionDeniedError):
            self.secure_repo.list_by_parent_with_security(
                parent_id, 
                self.test_access_token, 
                self.test_ip_address
            )
        
        # 验证失败日志被记录
        mock_audit.log_access.assert_called_once()
        call_args = mock_audit.log_access.call_args[1]
        assert call_args['success'] == False
        assert call_args['details']['reason'] == 'parent_id_mismatch'