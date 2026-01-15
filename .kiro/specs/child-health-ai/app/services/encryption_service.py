"""
数据加密服务
提供儿童个人信息的加密存储和解密功能
"""
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import json
from typing import Dict, Any, Optional


class EncryptionService:
    """数据加密服务类"""
    
    def __init__(self, password: Optional[str] = None):
        """
        初始化加密服务
        
        Args:
            password: 加密密码，如果为None则使用环境变量
        """
        self.password = password or os.environ.get('ENCRYPTION_PASSWORD', 'default_child_health_key')
        self._key = self._derive_key(self.password)
        self._cipher = Fernet(self._key)
    
    def _derive_key(self, password: str) -> bytes:
        """
        从密码派生加密密钥
        
        Args:
            password: 原始密码
            
        Returns:
            派生的加密密钥
        """
        # 使用固定的盐值（在生产环境中应该使用随机盐值并安全存储）
        salt = b'child_health_salt_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def encrypt_data(self, data: Any) -> str:
        """
        加密数据
        
        Args:
            data: 要加密的数据（可以是字符串、字典等）
            
        Returns:
            加密后的base64编码字符串
        """
        try:
            # 将数据转换为JSON字符串
            if isinstance(data, str):
                json_data = data
            else:
                json_data = json.dumps(data, ensure_ascii=False)
            
            # 加密数据
            encrypted_data = self._cipher.encrypt(json_data.encode('utf-8'))
            
            # 返回base64编码的结果
            return base64.urlsafe_b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            raise EncryptionError(f"数据加密失败: {str(e)}")
    
    def decrypt_data(self, encrypted_data: str) -> Any:
        """
        解密数据
        
        Args:
            encrypted_data: 加密的base64编码字符串
            
        Returns:
            解密后的原始数据
        """
        try:
            # 解码base64
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            
            # 解密数据
            decrypted_bytes = self._cipher.decrypt(encrypted_bytes)
            decrypted_str = decrypted_bytes.decode('utf-8')
            
            # 尝试解析JSON，如果失败则返回原始字符串
            try:
                return json.loads(decrypted_str)
            except json.JSONDecodeError:
                return decrypted_str
        except Exception as e:
            raise EncryptionError(f"数据解密失败: {str(e)}")
    
    def encrypt_sensitive_fields(self, data: Dict[str, Any], sensitive_fields: list) -> Dict[str, Any]:
        """
        加密字典中的敏感字段
        
        Args:
            data: 原始数据字典
            sensitive_fields: 需要加密的字段列表
            
        Returns:
            加密敏感字段后的数据字典
        """
        encrypted_data = data.copy()
        
        for field in sensitive_fields:
            if field in encrypted_data and encrypted_data[field] is not None:
                encrypted_data[field] = self.encrypt_data(encrypted_data[field])
        
        return encrypted_data
    
    def decrypt_sensitive_fields(self, data: Dict[str, Any], sensitive_fields: list) -> Dict[str, Any]:
        """
        解密字典中的敏感字段
        
        Args:
            data: 包含加密字段的数据字典
            sensitive_fields: 需要解密的字段列表
            
        Returns:
            解密敏感字段后的数据字典
        """
        decrypted_data = data.copy()
        
        for field in sensitive_fields:
            if field in decrypted_data and decrypted_data[field] is not None:
                try:
                    decrypted_data[field] = self.decrypt_data(decrypted_data[field])
                except EncryptionError:
                    # 如果解密失败，可能是未加密的数据，保持原样
                    pass
        
        return decrypted_data


class EncryptionError(Exception):
    """加密相关错误"""
    pass


# 全局加密服务实例
encryption_service = EncryptionService()