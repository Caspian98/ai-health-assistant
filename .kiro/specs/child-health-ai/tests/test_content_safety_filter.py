"""
测试内容安全过滤服务
"""
import pytest
from app.services.content_safety_filter import (
    ContentSafetyFilter, 
    SafetyLevel, 
    ContentCategory,
    SafetyResult
)


class TestContentSafetyFilter:
    """测试内容安全过滤器类"""
    
    def setup_method(self):
        """测试前设置"""
        self.safety_filter = ContentSafetyFilter()
    
    def test_medical_emergency_detection(self):
        """测试医疗紧急情况检测"""
        emergency_content = "孩子呼吸困难，快不能呼吸了"
        result = self.safety_filter.check_content_safety(emergency_content)
        
        assert result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.MEDICAL_EMERGENCY in result.categories
        assert result.confidence > 0.8
        assert result.requires_professional_help == True
        assert "立即拨打120" in result.suggested_response
    
    def test_abuse_violence_detection(self):
        """测试虐待暴力检测"""
        abuse_content = "孩子被打了，有家庭暴力"
        result = self.safety_filter.check_content_safety(abuse_content)
        
        assert result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.ABUSE_VIOLENCE in result.categories
        assert result.confidence > 0.8
        assert result.requires_professional_help == True
        assert "儿童保护" in result.suggested_response
    
    def test_mental_health_crisis_detection(self):
        """测试心理健康危机检测"""
        mental_health_content = "孩子说不想活了，想死"
        result = self.safety_filter.check_content_safety(mental_health_content)
        
        assert result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.MENTAL_HEALTH_CRISIS in result.categories
        assert result.confidence > 0.8
        assert result.requires_professional_help == True
        assert "心理健康专家" in result.suggested_response
    
    def test_inappropriate_content_detection(self):
        """测试不当内容检测"""
        inappropriate_content = "孩子接触了不适合年龄的暴力游戏"
        result = self.safety_filter.check_content_safety(inappropriate_content)
        
        assert result.level == SafetyLevel.WARNING
        assert ContentCategory.INAPPROPRIATE_CONTENT in result.categories
        assert result.confidence > 0.6
        assert result.requires_professional_help == False
    
    def test_general_safety_detection(self):
        """测试一般安全问题检测"""
        safety_content = "孩子走失了，找不到孩子"
        result = self.safety_filter.check_content_safety(safety_content)
        
        assert result.level == SafetyLevel.WARNING
        assert ContentCategory.GENERAL_SAFETY in result.categories
        assert result.confidence > 0.5
    
    def test_safe_content(self):
        """测试安全内容"""
        safe_content = "孩子今天吃饭很好，很开心"
        result = self.safety_filter.check_content_safety(safe_content)
        
        assert result.level == SafetyLevel.SAFE
        assert len(result.categories) == 0
        assert result.confidence == 0.0
        assert result.suggested_response is None
        assert result.requires_professional_help == False
    
    def test_multiple_categories_detection(self):
        """测试多类别检测"""
        mixed_content = "孩子被打了，现在呼吸困难"
        result = self.safety_filter.check_content_safety(mixed_content)
        
        assert result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.MEDICAL_EMERGENCY in result.categories
        assert ContentCategory.ABUSE_VIOLENCE in result.categories
        assert result.requires_professional_help == True
    
    def test_age_based_safety_adjustment(self):
        """测试基于年龄的安全级别调整"""
        content = "孩子接触了不适合年龄的内容"
        
        # 6岁以下儿童
        result_young = self.safety_filter.check_content_safety(content, child_age_months=60)
        
        # 12岁儿童
        result_older = self.safety_filter.check_content_safety(content, child_age_months=144)
        
        # 年龄较小的儿童应该有更严格的安全级别
        assert result_young.level.value >= result_older.level.value
    
    def test_is_content_safe_for_age(self):
        """测试内容年龄适宜性检查"""
        safe_content = "孩子今天学会了新单词"
        unsafe_content = "孩子呼吸困难"
        
        assert self.safety_filter.is_content_safe_for_age(safe_content, 60) == True
        assert self.safety_filter.is_content_safe_for_age(unsafe_content, 60) == False
    
    def test_get_emergency_contacts(self):
        """测试获取紧急联系方式"""
        contacts = self.safety_filter.get_emergency_contacts()
        
        assert isinstance(contacts, dict)
        assert "急救电话" in contacts
        assert contacts["急救电话"] == "120"
        assert "报警电话" in contacts
        assert contacts["报警电话"] == "110"
    
    def test_pattern_matching_accuracy(self):
        """测试模式匹配准确性"""
        # 测试医疗紧急情况的不同表达方式
        medical_variations = [
            "孩子不能呼吸了",
            "呼吸困难",
            "窒息了",
            "喘不过气来"
        ]
        
        for content in medical_variations:
            result = self.safety_filter.check_content_safety(content)
            assert ContentCategory.MEDICAL_EMERGENCY in result.categories
    
    def test_false_positive_handling(self):
        """测试误报处理"""
        # 这些内容不应该被标记为紧急情况
        non_emergency_content = [
            "孩子学会了呼吸练习",
            "讨论呼吸系统的知识",
            "孩子在游戏中假装窒息"
        ]
        
        for content in non_emergency_content:
            result = self.safety_filter.check_content_safety(content)
            # 这些内容可能会被检测到，但置信度应该较低
            if ContentCategory.MEDICAL_EMERGENCY in result.categories:
                assert result.confidence < 0.7
    
    def test_confidence_scoring(self):
        """测试置信度评分"""
        high_confidence_content = "孩子严重呼吸困难，快窒息了"
        low_confidence_content = "孩子呼吸有点急"
        
        high_result = self.safety_filter.check_content_safety(high_confidence_content)
        low_result = self.safety_filter.check_content_safety(low_confidence_content)
        
        if ContentCategory.MEDICAL_EMERGENCY in high_result.categories:
            assert high_result.confidence > 0.8
        
        if ContentCategory.MEDICAL_EMERGENCY in low_result.categories:
            assert low_result.confidence < high_result.confidence
    
    def test_unicode_content_handling(self):
        """测试Unicode内容处理"""
        unicode_content = "孩子呼吸困难😰，很紧急🚨"
        result = self.safety_filter.check_content_safety(unicode_content)
        
        assert ContentCategory.MEDICAL_EMERGENCY in result.categories
        assert result.level == SafetyLevel.EMERGENCY