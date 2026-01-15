"""
测试加密服务
"""
import pytest
from app.services.encryption_service import EncryptionService, EncryptionError


class TestEncryptionService:
    """测试加密服务类"""
    
    def setup_method(self):
        """测试前设置"""
        self.encryption_service = EncryptionService("test_password")
    
    def test_encrypt_decrypt_string(self):
        """测试字符串加密解密"""
        original_data = "这是一个测试字符串"
        
        # 加密
        encrypted_data = self.encryption_service.encrypt_data(original_data)
        assert encrypted_data != original_data
        assert isinstance(encrypted_data, str)
        
        # 解密
        decrypted_data = self.encryption_service.decrypt_data(encrypted_data)
        assert decrypted_data == original_data
    
    def test_encrypt_decrypt_dict(self):
        """测试字典加密解密"""
        original_data = {
            "name": "小明",
            "age": 5,
            "conditions": ["过敏", "哮喘"]
        }
        
        # 加密
        encrypted_data = self.encryption_service.encrypt_data(original_data)
        assert encrypted_data != str(original_data)
        assert isinstance(encrypted_data, str)
        
        # 解密
        decrypted_data = self.encryption_service.decrypt_data(encrypted_data)
        assert decrypted_data == original_data
    
    def test_encrypt_sensitive_fields(self):
        """测试敏感字段加密"""
        original_data = {
            "id": "child_001",
            "name": "小明",
            "age": 5,
            "special_conditions": "过敏体质",
            "parent_id": "parent_001"
        }
        
        sensitive_fields = ["name", "special_conditions"]
        
        # 加密敏感字段
        encrypted_data = self.encryption_service.encrypt_sensitive_fields(
            original_data, sensitive_fields
        )
        
        # 验证非敏感字段未被加密
        assert encrypted_data["id"] == original_data["id"]
        assert encrypted_data["age"] == original_data["age"]
        assert encrypted_data["parent_id"] == original_data["parent_id"]
        
        # 验证敏感字段已被加密
        assert encrypted_data["name"] != original_data["name"]
        assert encrypted_data["special_conditions"] != original_data["special_conditions"]
    
    def test_decrypt_sensitive_fields(self):
        """测试敏感字段解密"""
        original_data = {
            "id": "child_001",
            "name": "小明",
            "age": 5,
            "special_conditions": "过敏体质",
            "parent_id": "parent_001"
        }
        
        sensitive_fields = ["name", "special_conditions"]
        
        # 先加密
        encrypted_data = self.encryption_service.encrypt_sensitive_fields(
            original_data, sensitive_fields
        )
        
        # 再解密
        decrypted_data = self.encryption_service.decrypt_sensitive_fields(
            encrypted_data, sensitive_fields
        )
        
        # 验证解密后数据与原始数据一致
        assert decrypted_data == original_data
    
    def test_encrypt_none_values(self):
        """测试None值的处理"""
        data_with_none = {
            "name": "小明",
            "special_conditions": None,
            "age": 5
        }
        
        sensitive_fields = ["name", "special_conditions"]
        
        # 加密包含None值的数据
        encrypted_data = self.encryption_service.encrypt_sensitive_fields(
            data_with_none, sensitive_fields
        )
        
        # None值应该保持不变
        assert encrypted_data["special_conditions"] is None
        assert encrypted_data["name"] != data_with_none["name"]
        
        # 解密
        decrypted_data = self.encryption_service.decrypt_sensitive_fields(
            encrypted_data, sensitive_fields
        )
        
        assert decrypted_data == data_with_none
    
    def test_invalid_encrypted_data(self):
        """测试无效加密数据的处理"""
        with pytest.raises(EncryptionError):
            self.encryption_service.decrypt_data("invalid_encrypted_data")
    
    def test_different_passwords_produce_different_results(self):
        """测试不同密码产生不同的加密结果"""
        data = "测试数据"
        
        service1 = EncryptionService("password1")
        service2 = EncryptionService("password2")
        
        encrypted1 = service1.encrypt_data(data)
        encrypted2 = service2.encrypt_data(data)
        
        # 不同密码应该产生不同的加密结果
        assert encrypted1 != encrypted2
        
        # 用错误的密码解密应该失败
        with pytest.raises(EncryptionError):
            service1.decrypt_data(encrypted2)
    
    def test_empty_string_encryption(self):
        """测试空字符串加密"""
        empty_string = ""
        
        encrypted = self.encryption_service.encrypt_data(empty_string)
        decrypted = self.encryption_service.decrypt_data(encrypted)
        
        assert decrypted == empty_string
    
    def test_unicode_data_encryption(self):
        """测试Unicode数据加密"""
        unicode_data = "测试中文数据 🎉 emoji"
        
        encrypted = self.encryption_service.encrypt_data(unicode_data)
        decrypted = self.encryption_service.decrypt_data(encrypted)
        
        assert decrypted == unicode_data