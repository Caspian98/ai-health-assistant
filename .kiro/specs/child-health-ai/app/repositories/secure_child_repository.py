"""
安全儿童档案仓库
集成加密和访问控制的儿童数据管理
"""
from typing import Dict, List, Optional, Any
from app.repositories.child_repository import ChildRepository
from app.services.encryption_service import encryption_service, EncryptionError
from app.services.access_control_service import access_control_service, PermissionDeniedError
from app.services.audit_logger import audit_logger, AuditAction
from app.models.child import Child


class SecureChildRepository(ChildRepository):
    """安全的儿童档案仓库"""
    
    # 需要加密的敏感字段
    SENSITIVE_FIELDS = ['name', 'special_conditions']
    
    def __init__(self):
        """
        初始化安全儿童档案仓库
        """
        super().__init__()
    
    def create_with_security(self, child_data: Dict[str, Any], access_token: str, ip_address: str = None) -> str:
        """
        安全创建儿童档案
        
        Args:
            child_data: 儿童数据
            access_token: 访问令牌
            ip_address: IP地址
            
        Returns:
            儿童ID
            
        Raises:
            PermissionDeniedError: 权限不足
            EncryptionError: 加密失败
        """
        # 验证权限
        if not access_control_service.check_permission(access_token, 'child_profile', 'write'):
            audit_logger.log_access(
                user_id=child_data.get('parent_id', 'unknown'),
                action=AuditAction.CREATE,
                resource_type='child_profile',
                resource_id='new',
                success=False,
                details={'reason': 'permission_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有创建儿童档案的权限")
        
        try:
            # 加密敏感字段
            encrypted_data = encryption_service.encrypt_sensitive_fields(
                child_data, self.SENSITIVE_FIELDS
            )
            
            # 创建儿童档案
            child = Child.from_dict(encrypted_data)
            success = super().create(child)
            child_id = child.id if success else None
            
            # 记录审计日志
            audit_logger.log_child_data_access(
                parent_id=child_data.get('parent_id'),
                child_id=child_id,
                action=AuditAction.CREATE,
                data_fields=list(child_data.keys()),
                success=True,
                ip_address=ip_address
            )
            
            # 记录加密操作
            audit_logger.log_data_encryption(
                user_id=child_data.get('parent_id'),
                data_type='child_profile',
                operation='encrypt',
                success=True
            )
            
            return child_id
            
        except Exception as e:
            # 记录失败日志
            audit_logger.log_access(
                user_id=child_data.get('parent_id', 'unknown'),
                action=AuditAction.CREATE,
                resource_type='child_profile',
                resource_id='new',
                success=False,
                details={'error': str(e)},
                ip_address=ip_address
            )
            raise
    
    def get_by_id_with_security(self, child_id: str, access_token: str, ip_address: str = None) -> Optional[Dict[str, Any]]:
        """
        安全获取儿童档案
        
        Args:
            child_id: 儿童ID
            access_token: 访问令牌
            ip_address: IP地址
            
        Returns:
            儿童档案数据
            
        Raises:
            PermissionDeniedError: 权限不足
        """
        # 验证权限
        if not access_control_service.check_permission(access_token, 'child_profile', 'read'):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'permission_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有读取儿童档案的权限")
        
        # 验证对特定儿童的访问权限
        if not access_control_service.check_child_access(access_token, child_id):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'child_access_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有访问该儿童档案的权限")
        
        try:
            # 获取加密的数据
            child_obj = super().get_by_id(child_id)
            if not child_obj:
                return None
            
            encrypted_data = child_obj.to_dict()
            
            # 解密敏感字段
            decrypted_data = encryption_service.decrypt_sensitive_fields(
                encrypted_data, self.SENSITIVE_FIELDS
            )
            
            # 获取令牌信息用于日志记录
            token_info = access_control_service.validate_access_token(access_token)
            parent_id = token_info.get('parent_id') if token_info else 'unknown'
            
            # 记录审计日志
            audit_logger.log_child_data_access(
                parent_id=parent_id,
                child_id=child_id,
                action=AuditAction.READ,
                data_fields=list(decrypted_data.keys()),
                success=True,
                ip_address=ip_address
            )
            
            # 记录解密操作
            audit_logger.log_data_encryption(
                user_id=parent_id,
                data_type='child_profile',
                operation='decrypt',
                success=True
            )
            
            return decrypted_data
            
        except Exception as e:
            # 记录失败日志
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'error': str(e)},
                ip_address=ip_address
            )
            raise
    
    def update_with_security(self, child_id: str, updates: Dict[str, Any], access_token: str, ip_address: str = None) -> bool:
        """
        安全更新儿童档案
        
        Args:
            child_id: 儿童ID
            updates: 更新数据
            access_token: 访问令牌
            ip_address: IP地址
            
        Returns:
            是否更新成功
            
        Raises:
            PermissionDeniedError: 权限不足
        """
        # 验证权限
        if not access_control_service.check_permission(access_token, 'child_profile', 'write'):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.UPDATE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'permission_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有更新儿童档案的权限")
        
        # 验证对特定儿童的访问权限
        if not access_control_service.check_child_access(access_token, child_id):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.UPDATE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'child_access_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有访问该儿童档案的权限")
        
        try:
            # 加密敏感字段
            encrypted_updates = encryption_service.encrypt_sensitive_fields(
                updates, self.SENSITIVE_FIELDS
            )
            
            # 更新数据
            success = super().update(child_id, encrypted_updates)
            
            # 获取令牌信息用于日志记录
            token_info = access_control_service.validate_access_token(access_token)
            parent_id = token_info.get('parent_id') if token_info else 'unknown'
            
            # 记录审计日志
            audit_logger.log_child_data_access(
                parent_id=parent_id,
                child_id=child_id,
                action=AuditAction.UPDATE,
                data_fields=list(updates.keys()),
                success=success,
                ip_address=ip_address
            )
            
            if success:
                # 记录加密操作
                audit_logger.log_data_encryption(
                    user_id=parent_id,
                    data_type='child_profile',
                    operation='encrypt',
                    success=True
                )
            
            return success
            
        except Exception as e:
            # 记录失败日志
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.UPDATE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'error': str(e)},
                ip_address=ip_address
            )
            raise
    
    def delete_with_security(self, child_id: str, access_token: str, ip_address: str = None) -> bool:
        """
        安全删除儿童档案
        
        Args:
            child_id: 儿童ID
            access_token: 访问令牌
            ip_address: IP地址
            
        Returns:
            是否删除成功
            
        Raises:
            PermissionDeniedError: 权限不足
        """
        # 验证权限（删除需要管理员权限）
        if not access_control_service.check_permission(access_token, 'child_profile', 'admin'):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.DELETE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'permission_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有删除儿童档案的权限")
        
        # 验证对特定儿童的访问权限
        if not access_control_service.check_child_access(access_token, child_id):
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.DELETE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'reason': 'child_access_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有访问该儿童档案的权限")
        
        try:
            # 删除数据
            success = super().delete(child_id)
            
            # 获取令牌信息用于日志记录
            token_info = access_control_service.validate_access_token(access_token)
            parent_id = token_info.get('parent_id') if token_info else 'unknown'
            
            # 记录审计日志
            audit_logger.log_child_data_access(
                parent_id=parent_id,
                child_id=child_id,
                action=AuditAction.DELETE,
                data_fields=['all'],
                success=success,
                ip_address=ip_address
            )
            
            return success
            
        except Exception as e:
            # 记录失败日志
            audit_logger.log_access(
                user_id='unknown',
                action=AuditAction.DELETE,
                resource_type='child_profile',
                resource_id=child_id,
                success=False,
                details={'error': str(e)},
                ip_address=ip_address
            )
            raise
    
    def list_by_parent_with_security(self, parent_id: str, access_token: str, ip_address: str = None) -> List[Dict[str, Any]]:
        """
        安全获取家长的儿童列表
        
        Args:
            parent_id: 家长ID
            access_token: 访问令牌
            ip_address: IP地址
            
        Returns:
            儿童列表
            
        Raises:
            PermissionDeniedError: 权限不足
        """
        # 验证权限
        if not access_control_service.check_permission(access_token, 'child_profile', 'read'):
            audit_logger.log_access(
                user_id=parent_id,
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id='list',
                success=False,
                details={'reason': 'permission_denied'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("没有读取儿童档案的权限")
        
        # 验证令牌所有者是否是请求的家长
        token_info = access_control_service.validate_access_token(access_token)
        if not token_info or token_info.get('parent_id') != parent_id:
            audit_logger.log_access(
                user_id=parent_id,
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id='list',
                success=False,
                details={'reason': 'parent_id_mismatch'},
                ip_address=ip_address
            )
            raise PermissionDeniedError("只能访问自己的儿童档案")
        
        try:
            # 获取加密的数据列表
            encrypted_children_objs = super().get_by_parent_id(parent_id)
            encrypted_children = [child.to_dict() for child in encrypted_children_objs]
            
            # 解密每个儿童的敏感字段
            decrypted_children = []
            for child_data in encrypted_children:
                decrypted_data = encryption_service.decrypt_sensitive_fields(
                    child_data, self.SENSITIVE_FIELDS
                )
                decrypted_children.append(decrypted_data)
            
            # 记录审计日志
            audit_logger.log_access(
                user_id=parent_id,
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id='list',
                success=True,
                details={'count': len(decrypted_children)},
                ip_address=ip_address
            )
            
            return decrypted_children
            
        except Exception as e:
            # 记录失败日志
            audit_logger.log_access(
                user_id=parent_id,
                action=AuditAction.READ,
                resource_type='child_profile',
                resource_id='list',
                success=False,
                details={'error': str(e)},
                ip_address=ip_address
            )
            raise