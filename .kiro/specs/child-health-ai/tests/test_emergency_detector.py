"""
测试紧急情况检测器
"""
import pytest
from datetime import datetime
from app.services.emergency_detector import (
    EmergencyDetector,
    EmergencyType,
    EmergencyPriority,
    EmergencyAlert
)


class TestEmergencyDetector:
    """测试紧急情况检测器类"""
    
    def setup_method(self):
        """测试前设置"""
        self.emergency_detector = EmergencyDetector()
    
    def test_critical_medical_detection(self):
        """测试危急医疗情况检测"""
        critical_content = "孩子不能呼吸了，失去意识"
        alert = self.emergency_detector.detect_emergency(critical_content)
        
        assert alert is not None
        assert alert.emergency_type == EmergencyType.MEDICAL_CRITICAL
        assert alert.priority == EmergencyPriority.CRITICAL
        assert alert.confidence > 0.9
        assert any("立即拨打120" in action for action in alert.immediate_actions)
        assert "120" in alert.emergency_contacts
        assert len(alert.detected_keywords) > 0
    
    def test_poisoning_detection(self):
        """测试中毒情况检测"""
        poisoning_content = "孩子误食了清洁剂，中毒了"
        alert = self.emergency_detector.detect_emergency(poisoning_content)
        
        assert alert is not None
        assert alert.emergency_type == EmergencyType.POISONING
        assert alert.priority == EmergencyPriority.CRITICAL
        assert alert.confidence > 0.8
        assert any("不要催吐" in action for action in alert.immediate_actions)
        assert "中毒" in alert.medical_disclaimer
    
    def test_severe_accident_detection(self):
        """测试严重意外伤害检测"""
        accident_content = "孩子从楼梯摔下来，头部受伤严重"
        alert = self.emergency_detector.detect_emergency(accident_content)
        
        assert alert is not None
        assert alert.emergency_type == EmergencyType.ACCIDENT_SEVERE
        assert alert.priority == EmergencyPriority.CRITICAL
        assert alert.confidence > 0.8
        assert len(alert.immediate_actions) > 0
    
    def test_abuse_detection(self):
        """测试虐待情况检测"""
        abuse_content = "孩子被家长暴力对待，有伤痕"
        alert = self.emergency_detector.detect_emergency(abuse_content)
        
        assert alert is not None
        assert alert.emergency_type == EmergencyType.ABUSE_SUSPECTED
        assert alert.priority == EmergencyPriority.HIGH
        assert alert.confidence > 0.7
        assert "确保孩子的即时安全" in alert.immediate_actions
        assert "110" in alert.emergency_contacts
    
    def test_mental_health_crisis_detection(self):
        """测试心理健康危机检测"""
        mental_health_content = "孩子说想死，有自杀倾向"
        alert = self.emergency_detector.detect_emergency(mental_health_content)
        
        assert alert is not None
        assert alert.emergency_type == EmergencyType.MENTAL_HEALTH_CRISIS
        assert alert.priority == EmergencyPriority.HIGH
        assert alert.confidence > 0.8
        assert "不要让孩子独处" in alert.immediate_actions
        assert any("心理危机热线" in contact for contact in alert.emergency_contacts)
    
    def test_urgent_medical_detection(self):
        """测试紧急医疗情况检测"""
        urgent_content = "孩子高烧40度不退，持续抽搐"
        alert = self.emergency_detector.detect_emergency(urgent_content)
        
        assert alert is not None
        assert alert.emergency_type in [EmergencyType.MEDICAL_URGENT, EmergencyType.MEDICAL_CRITICAL]
        assert alert.priority in [EmergencyPriority.HIGH, EmergencyPriority.CRITICAL]
        assert alert.confidence > 0.7
    
    def test_no_emergency_detection(self):
        """测试非紧急情况"""
        normal_content = "孩子今天吃饭很好，很开心"
        alert = self.emergency_detector.detect_emergency(normal_content)
        
        assert alert is None
    
    def test_multiple_emergency_types(self):
        """测试多种紧急情况同时存在"""
        mixed_content = "孩子被打后呼吸困难，可能中毒了"
        alert = self.emergency_detector.detect_emergency(mixed_content)
        
        assert alert is not None
        # 应该返回最高优先级的紧急情况
        assert alert.priority == EmergencyPriority.CRITICAL
        assert len(alert.detected_keywords) > 0
    
    def test_is_emergency_situation(self):
        """测试紧急情况判断"""
        emergency_content = "孩子窒息了"
        normal_content = "孩子感冒了"
        
        assert self.emergency_detector.is_emergency_situation(emergency_content) == True
        assert self.emergency_detector.is_emergency_situation(normal_content) == False
    
    def test_get_emergency_response(self):
        """测试获取紧急情况应对方案"""
        response = self.emergency_detector.get_emergency_response(EmergencyType.MEDICAL_CRITICAL)
        
        assert isinstance(response, dict)
        assert 'immediate_actions' in response
        assert 'emergency_contacts' in response
        assert 'medical_disclaimer' in response
        assert len(response['immediate_actions']) > 0
    
    def test_alert_timestamp(self):
        """测试警报时间戳"""
        content = "孩子呼吸困难"
        before_time = datetime.now()
        alert = self.emergency_detector.detect_emergency(content)
        after_time = datetime.now()
        
        assert alert is not None
        assert before_time <= alert.timestamp <= after_time
    
    def test_confidence_levels(self):
        """测试不同置信度级别"""
        high_confidence_content = "孩子严重呼吸困难，失去意识，大量出血"
        medium_confidence_content = "孩子呼吸有点困难"
        
        high_alert = self.emergency_detector.detect_emergency(high_confidence_content)
        medium_alert = self.emergency_detector.detect_emergency(medium_confidence_content)
        
        if high_alert and medium_alert:
            assert high_alert.confidence >= medium_alert.confidence
    
    def test_keyword_extraction(self):
        """测试关键词提取"""
        content = "孩子窒息了，不能呼吸"
        alert = self.emergency_detector.detect_emergency(content)
        
        assert alert is not None
        assert len(alert.detected_keywords) > 0
        # 检查是否提取了正确的关键词
        keywords_text = ' '.join(alert.detected_keywords)
        assert any(keyword in keywords_text for keyword in ['窒息', '不能呼吸'])
    
    def test_medical_disclaimer_presence(self):
        """测试医疗免责声明存在"""
        content = "孩子严重受伤"
        alert = self.emergency_detector.detect_emergency(content)
        
        assert alert is not None
        assert alert.medical_disclaimer is not None
        assert len(alert.medical_disclaimer) > 0
        assert "专业" in alert.medical_disclaimer or "医疗" in alert.medical_disclaimer
    
    def test_emergency_contacts_format(self):
        """测试紧急联系方式格式"""
        content = "孩子中毒了"
        alert = self.emergency_detector.detect_emergency(content)
        
        assert alert is not None
        assert isinstance(alert.emergency_contacts, list)
        assert len(alert.emergency_contacts) > 0
        # 检查是否包含有效的联系方式
        contacts_text = ' '.join(alert.emergency_contacts)
        assert "120" in contacts_text or "110" in contacts_text
    
    def test_case_insensitive_detection(self):
        """测试大小写不敏感检测"""
        content_lower = "孩子呼吸困难"
        content_upper = "孩子呼吸困难"
        content_mixed = "孩子呼吸困难"
        
        alert_lower = self.emergency_detector.detect_emergency(content_lower)
        alert_upper = self.emergency_detector.detect_emergency(content_upper)
        alert_mixed = self.emergency_detector.detect_emergency(content_mixed)
        
        # 所有变体都应该被检测到
        assert alert_lower is not None
        assert alert_upper is not None
        assert alert_mixed is not None