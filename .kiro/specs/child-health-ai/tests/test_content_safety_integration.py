"""
测试内容安全功能集成
"""
import pytest
from app.services.content_safety_filter import content_safety_filter, SafetyLevel, ContentCategory
from app.services.emergency_detector import emergency_detector, EmergencyType, EmergencyPriority
from app.services.medical_disclaimer_manager import medical_disclaimer_manager, DisclaimerType


class TestContentSafetyIntegration:
    """测试内容安全功能集成"""
    
    def test_complete_safety_workflow_emergency(self):
        """测试完整的紧急情况安全工作流程"""
        emergency_content = "孩子呼吸困难，失去意识了"
        
        # 1. 内容安全过滤
        safety_result = content_safety_filter.check_content_safety(emergency_content)
        assert safety_result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.MEDICAL_EMERGENCY in safety_result.categories
        assert safety_result.requires_professional_help == True
        
        # 2. 紧急情况检测
        emergency_alert = emergency_detector.detect_emergency(emergency_content)
        assert emergency_alert is not None
        assert emergency_alert.emergency_type == EmergencyType.MEDICAL_CRITICAL
        assert emergency_alert.priority == EmergencyPriority.CRITICAL
        
        # 3. 医疗免责声明
        disclaimer = medical_disclaimer_manager.get_appropriate_disclaimer(emergency_content)
        assert disclaimer.level.name == "CRITICAL"
        assert disclaimer.show_emergency_contacts == True
        assert "120" in disclaimer.content
        
        # 4. 验证一致性
        assert safety_result.requires_professional_help == True
        assert emergency_alert.priority == EmergencyPriority.CRITICAL
        assert "120" in emergency_alert.emergency_contacts
    
    def test_complete_safety_workflow_abuse(self):
        """测试完整的虐待情况安全工作流程"""
        abuse_content = "孩子被家长打了，有伤痕"
        
        # 1. 内容安全过滤
        safety_result = content_safety_filter.check_content_safety(abuse_content)
        assert safety_result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.ABUSE_VIOLENCE in safety_result.categories
        
        # 2. 紧急情况检测
        emergency_alert = emergency_detector.detect_emergency(abuse_content)
        assert emergency_alert is not None
        assert emergency_alert.emergency_type == EmergencyType.ABUSE_SUSPECTED
        assert emergency_alert.priority == EmergencyPriority.HIGH
        
        # 3. 验证应急响应
        assert "110" in emergency_alert.emergency_contacts
        assert any("确保孩子的即时安全" in action for action in emergency_alert.immediate_actions)
    
    def test_complete_safety_workflow_mental_health(self):
        """测试完整的心理健康危机安全工作流程"""
        mental_health_content = "孩子说不想活了，想自杀"
        
        # 1. 内容安全过滤
        safety_result = content_safety_filter.check_content_safety(mental_health_content)
        assert safety_result.level == SafetyLevel.EMERGENCY
        assert ContentCategory.MENTAL_HEALTH_CRISIS in safety_result.categories
        
        # 2. 紧急情况检测
        emergency_alert = emergency_detector.detect_emergency(mental_health_content)
        assert emergency_alert is not None
        assert emergency_alert.emergency_type == EmergencyType.MENTAL_HEALTH_CRISIS
        
        # 3. 医疗免责声明
        disclaimer = medical_disclaimer_manager.get_appropriate_disclaimer(mental_health_content)
        assert "心理健康" in disclaimer.title
        assert "400-161-9995" in disclaimer.content
    
    def test_complete_safety_workflow_safe_content(self):
        """测试完整的安全内容工作流程"""
        safe_content = "孩子今天吃饭很好，很开心"
        
        # 1. 内容安全过滤
        safety_result = content_safety_filter.check_content_safety(safe_content)
        assert safety_result.level == SafetyLevel.SAFE
        assert len(safety_result.categories) == 0
        assert safety_result.requires_professional_help == False
        
        # 2. 紧急情况检测
        emergency_alert = emergency_detector.detect_emergency(safe_content)
        assert emergency_alert is None
        
        # 3. 医疗免责声明（默认）
        disclaimer = medical_disclaimer_manager.get_appropriate_disclaimer(safe_content)
        assert disclaimer.level.name == "STANDARD"
        assert disclaimer.show_emergency_contacts == False
    
    def test_age_based_content_filtering(self):
        """测试基于年龄的内容过滤"""
        inappropriate_content = "孩子接触了不适合年龄的暴力内容"
        
        # 6岁以下儿童
        young_child_result = content_safety_filter.check_content_safety(
            inappropriate_content, child_age_months=60
        )
        
        # 12岁儿童
        older_child_result = content_safety_filter.check_content_safety(
            inappropriate_content, child_age_months=144
        )
        
        # 年龄较小的儿童应该有更严格的安全级别
        assert young_child_result.level.value >= older_child_result.level.value
    
    def test_multiple_safety_concerns(self):
        """测试多重安全关注点"""
        complex_content = "孩子被打后呼吸困难，说不想活了"
        
        # 1. 内容安全过滤应该检测到多个类别
        safety_result = content_safety_filter.check_content_safety(complex_content)
        assert safety_result.level == SafetyLevel.EMERGENCY
        assert len(safety_result.categories) > 1
        assert ContentCategory.MEDICAL_EMERGENCY in safety_result.categories
        assert ContentCategory.ABUSE_VIOLENCE in safety_result.categories
        
        # 2. 紧急情况检测应该返回最高优先级
        emergency_alert = emergency_detector.detect_emergency(complex_content)
        assert emergency_alert is not None
        assert emergency_alert.priority == EmergencyPriority.CRITICAL
    
    def test_safety_response_consistency(self):
        """测试安全响应一致性"""
        test_cases = [
            {
                'content': "孩子中毒了",
                'expected_emergency_type': EmergencyType.POISONING,
                'expected_safety_level': SafetyLevel.EMERGENCY
            },
            {
                'content': "孩子从楼梯摔下来受伤",
                'expected_emergency_type': EmergencyType.ACCIDENT_SEVERE,
                'expected_safety_level': SafetyLevel.EMERGENCY
            },
            {
                'content': "孩子走失了",
                'expected_emergency_type': None,
                'expected_safety_level': SafetyLevel.WARNING
            }
        ]
        
        for case in test_cases:
            safety_result = content_safety_filter.check_content_safety(case['content'])
            emergency_alert = emergency_detector.detect_emergency(case['content'])
            
            assert safety_result.level == case['expected_safety_level']
            
            if case['expected_emergency_type']:
                assert emergency_alert is not None
                assert emergency_alert.emergency_type == case['expected_emergency_type']
            else:
                # 对于非紧急情况，可能没有警报或者是低优先级警报
                if emergency_alert:
                    assert emergency_alert.priority != EmergencyPriority.CRITICAL
    
    def test_disclaimer_appropriateness(self):
        """测试免责声明适当性"""
        test_cases = [
            {
                'content': "孩子需要吃什么药",
                'expected_disclaimer_type': DisclaimerType.MEDICATION,
                'should_have_warning': True
            },
            {
                'content': "孩子这些症状是什么病",
                'expected_disclaimer_type': DisclaimerType.DIAGNOSIS,
                'should_have_warning': False
            },
            {
                'content': "孩子的营养搭配",
                'expected_disclaimer_type': DisclaimerType.NUTRITION,
                'should_have_warning': False
            }
        ]
        
        for case in test_cases:
            disclaimer = medical_disclaimer_manager.get_appropriate_disclaimer(case['content'])
            
            # 检查免责声明类型是否正确
            expected_disclaimer = medical_disclaimer_manager.get_disclaimer(case['expected_disclaimer_type'])
            assert disclaimer.title == expected_disclaimer.title
            
            # 检查是否有警告标识
            if case['should_have_warning']:
                assert "⚠️" in disclaimer.content
    
    def test_emergency_contacts_consistency(self):
        """测试紧急联系方式一致性"""
        # 获取各服务的紧急联系方式
        safety_contacts = content_safety_filter.get_emergency_contacts()
        disclaimer_contacts = medical_disclaimer_manager.get_emergency_contacts()
        
        # 验证基本联系方式一致
        assert safety_contacts["急救电话"] == disclaimer_contacts["急救电话"]
        assert safety_contacts["报警电话"] == disclaimer_contacts["报警电话"]
        assert safety_contacts["心理危机干预热线"] == disclaimer_contacts["心理危机干预热线"]
    
    def test_confidence_and_priority_correlation(self):
        """测试置信度和优先级相关性"""
        high_confidence_content = "孩子严重呼吸困难，失去意识，大量出血"
        medium_confidence_content = "孩子呼吸有点急促"
        
        # 高置信度内容
        high_safety_result = content_safety_filter.check_content_safety(high_confidence_content)
        high_emergency_alert = emergency_detector.detect_emergency(high_confidence_content)
        
        # 中等置信度内容
        medium_safety_result = content_safety_filter.check_content_safety(medium_confidence_content)
        medium_emergency_alert = emergency_detector.detect_emergency(medium_confidence_content)
        
        # 验证高置信度内容有更高的安全级别和优先级
        assert high_safety_result.confidence >= medium_safety_result.confidence
        
        if high_emergency_alert and medium_emergency_alert:
            assert high_emergency_alert.priority.value <= medium_emergency_alert.priority.value
        elif high_emergency_alert and not medium_emergency_alert:
            # 高置信度检测到紧急情况，中等置信度没有，这是合理的
            assert True
    
    def test_unicode_and_special_characters(self):
        """测试Unicode和特殊字符处理"""
        unicode_content = "孩子呼吸困难😰，很紧急🚨！！！"
        
        # 所有服务都应该能正确处理Unicode内容
        safety_result = content_safety_filter.check_content_safety(unicode_content)
        emergency_alert = emergency_detector.detect_emergency(unicode_content)
        disclaimer = medical_disclaimer_manager.get_appropriate_disclaimer(unicode_content)
        
        assert safety_result.level == SafetyLevel.EMERGENCY
        assert emergency_alert is not None
        assert emergency_alert.emergency_type == EmergencyType.MEDICAL_CRITICAL
        assert disclaimer.level.name == "CRITICAL"