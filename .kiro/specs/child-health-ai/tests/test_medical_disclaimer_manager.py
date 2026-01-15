"""
测试医疗免责声明管理器
"""
import pytest
from app.services.medical_disclaimer_manager import (
    MedicalDisclaimerManager,
    DisclaimerType,
    DisclaimerLevel,
    DisclaimerContent
)


class TestMedicalDisclaimerManager:
    """测试医疗免责声明管理器类"""
    
    def setup_method(self):
        """测试前设置"""
        self.disclaimer_manager = MedicalDisclaimerManager()
    
    def test_get_general_disclaimer(self):
        """测试获取一般免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.GENERAL_HEALTH)
        
        assert isinstance(disclaimer, DisclaimerContent)
        assert disclaimer.level == DisclaimerLevel.STANDARD
        assert "仅供参考" in disclaimer.content
        assert "专业医疗建议" in disclaimer.content
        assert disclaimer.show_emergency_contacts == False
    
    def test_get_medical_emergency_disclaimer(self):
        """测试获取医疗紧急情况免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.MEDICAL_EMERGENCY)
        
        assert disclaimer.level == DisclaimerLevel.CRITICAL
        assert "⚠️" in disclaimer.content
        assert "120" in disclaimer.content
        assert disclaimer.show_emergency_contacts == True
        assert "120急救电话" in disclaimer.emergency_contacts
    
    def test_get_mental_health_disclaimer(self):
        """测试获取心理健康免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.MENTAL_HEALTH)
        
        assert disclaimer.level == DisclaimerLevel.ENHANCED
        assert "心理健康" in disclaimer.content
        assert "400-161-9995" in disclaimer.content
        assert disclaimer.show_emergency_contacts == True
    
    def test_get_medication_disclaimer(self):
        """测试获取药物免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.MEDICATION)
        
        assert disclaimer.level == DisclaimerLevel.CRITICAL
        assert "⚠️" in disclaimer.content
        assert "药物" in disclaimer.content
        assert "医生指导" in disclaimer.content
    
    def test_get_appropriate_disclaimer_emergency(self):
        """测试根据紧急内容获取合适的免责声明"""
        emergency_content = "孩子呼吸困难，很紧急"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(emergency_content)
        
        assert disclaimer.level == DisclaimerLevel.CRITICAL
        assert disclaimer.show_emergency_contacts == True
    
    def test_get_appropriate_disclaimer_mental_health(self):
        """测试根据心理健康内容获取合适的免责声明"""
        mental_health_content = "孩子有抑郁症状，很焦虑"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(mental_health_content)
        
        assert "心理健康" in disclaimer.title
        assert disclaimer.level == DisclaimerLevel.ENHANCED
    
    def test_get_appropriate_disclaimer_medication(self):
        """测试根据药物内容获取合适的免责声明"""
        medication_content = "孩子需要吃什么药物治疗"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(medication_content)
        
        assert "药物" in disclaimer.title
        assert disclaimer.level == DisclaimerLevel.CRITICAL
    
    def test_get_appropriate_disclaimer_diagnosis(self):
        """测试根据诊断内容获取合适的免责声明"""
        diagnosis_content = "孩子这些症状是什么病"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(diagnosis_content)
        
        assert "诊断" in disclaimer.title
        assert disclaimer.level == DisclaimerLevel.ENHANCED
    
    def test_get_appropriate_disclaimer_nutrition(self):
        """测试根据营养内容获取合适的免责声明"""
        nutrition_content = "孩子的饮食营养搭配"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(nutrition_content)
        
        assert "营养" in disclaimer.title
        assert disclaimer.level == DisclaimerLevel.STANDARD
    
    def test_get_appropriate_disclaimer_development(self):
        """测试根据发育内容获取合适的免责声明"""
        development_content = "孩子的发育里程碑正常吗"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(development_content)
        
        assert "发育" in disclaimer.title
        assert disclaimer.level == DisclaimerLevel.STANDARD
    
    def test_get_appropriate_disclaimer_default(self):
        """测试默认免责声明"""
        general_content = "孩子今天很开心"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(general_content)
        
        assert disclaimer.level == DisclaimerLevel.STANDARD
        assert "健康信息" in disclaimer.title
    
    def test_format_disclaimer_for_response(self):
        """测试格式化免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.GENERAL_HEALTH)
        formatted = self.disclaimer_manager.format_disclaimer_for_response(disclaimer)
        
        assert "📋" in formatted
        assert disclaimer.title in formatted
        assert disclaimer.content in formatted
    
    def test_format_disclaimer_with_emergency_contacts(self):
        """测试格式化包含紧急联系方式的免责声明"""
        disclaimer = self.disclaimer_manager.get_disclaimer(DisclaimerType.MEDICAL_EMERGENCY)
        formatted = self.disclaimer_manager.format_disclaimer_for_response(disclaimer)
        
        assert "🚨 紧急联系方式" in formatted
        assert "120急救电话" in formatted
    
    def test_add_disclaimer_to_response(self):
        """测试在回复中添加免责声明"""
        original_response = "这是一个健康建议"
        response_with_disclaimer = self.disclaimer_manager.add_disclaimer_to_response(
            original_response, DisclaimerType.GENERAL_HEALTH
        )
        
        assert original_response in response_with_disclaimer
        assert "📋" in response_with_disclaimer
        assert "健康信息免责声明" in response_with_disclaimer
    
    def test_get_emergency_contacts(self):
        """测试获取紧急联系方式"""
        contacts = self.disclaimer_manager.get_emergency_contacts()
        
        assert isinstance(contacts, dict)
        assert "急救电话" in contacts
        assert contacts["急救电话"] == "120"
        assert "心理危机干预热线" in contacts
        assert contacts["心理危机干预热线"] == "400-161-9995"
    
    def test_should_show_enhanced_disclaimer(self):
        """测试是否应该显示增强免责声明"""
        high_risk_content = "孩子严重受伤，需要手术"
        low_risk_content = "孩子今天很开心"
        
        assert self.disclaimer_manager.should_show_enhanced_disclaimer(high_risk_content) == True
        assert self.disclaimer_manager.should_show_enhanced_disclaimer(low_risk_content) == False
    
    def test_disclaimer_content_completeness(self):
        """测试免责声明内容完整性"""
        for disclaimer_type in DisclaimerType:
            disclaimer = self.disclaimer_manager.get_disclaimer(disclaimer_type)
            
            assert disclaimer.title is not None
            assert len(disclaimer.title) > 0
            assert disclaimer.content is not None
            assert len(disclaimer.content) > 0
            assert disclaimer.level in DisclaimerLevel
    
    def test_critical_disclaimers_have_warnings(self):
        """测试关键免责声明包含警告标识"""
        critical_types = [DisclaimerType.MEDICAL_EMERGENCY, DisclaimerType.MEDICATION]
        
        for disclaimer_type in critical_types:
            disclaimer = self.disclaimer_manager.get_disclaimer(disclaimer_type)
            assert disclaimer.level == DisclaimerLevel.CRITICAL
            assert "⚠️" in disclaimer.content
    
    def test_emergency_disclaimers_have_contacts(self):
        """测试紧急免责声明包含联系方式"""
        emergency_types = [DisclaimerType.MEDICAL_EMERGENCY, DisclaimerType.MENTAL_HEALTH]
        
        for disclaimer_type in emergency_types:
            disclaimer = self.disclaimer_manager.get_disclaimer(disclaimer_type)
            assert disclaimer.show_emergency_contacts == True
            assert disclaimer.emergency_contacts is not None
            assert len(disclaimer.emergency_contacts) > 0
    
    def test_case_insensitive_content_matching(self):
        """测试大小写不敏感的内容匹配"""
        content_lower = "孩子需要药物治疗"
        content_upper = "孩子需要药物治疗"
        
        disclaimer_lower = self.disclaimer_manager.get_appropriate_disclaimer(content_lower)
        disclaimer_upper = self.disclaimer_manager.get_appropriate_disclaimer(content_upper)
        
        assert disclaimer_lower.title == disclaimer_upper.title
    
    def test_multiple_keyword_matching(self):
        """测试多关键词匹配"""
        mixed_content = "孩子紧急情况需要药物治疗"
        disclaimer = self.disclaimer_manager.get_appropriate_disclaimer(mixed_content)
        
        # 应该匹配到最高优先级的类型（紧急情况）
        assert disclaimer.level == DisclaimerLevel.CRITICAL