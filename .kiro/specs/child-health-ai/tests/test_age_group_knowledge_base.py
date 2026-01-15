"""
年龄段专用知识库测试模块
"""

import unittest
from app.services.age_group_knowledge_base import AgeGroupKnowledgeBase, KnowledgeCategory


class TestAgeGroupKnowledgeBase(unittest.TestCase):
    """年龄段专用知识库测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.knowledge_base = AgeGroupKnowledgeBase()
    
    def test_initialization(self):
        """测试知识库初始化"""
        # 检查知识库是否包含所有年龄段
        self.assertIn("0-6", self.knowledge_base.knowledge_base)
        self.assertIn("6-12", self.knowledge_base.knowledge_base)
        self.assertIn("12-18", self.knowledge_base.knowledge_base)
        
        # 检查每个年龄段是否有内容
        for age_group in ["0-6", "6-12", "12-18"]:
            self.assertIsInstance(self.knowledge_base.knowledge_base[age_group], dict)
            self.assertGreater(len(self.knowledge_base.knowledge_base[age_group]), 0)
    
    def test_get_age_specific_guidance_early_childhood(self):
        """测试获取0-6岁年龄段指导"""
        # 测试营养指导
        nutrition_guidance = self.knowledge_base.get_age_specific_guidance("0-6", "nutrition")
        self.assertIsNotNone(nutrition_guidance)
        self.assertIn("title", nutrition_guidance)
        self.assertIn("content", nutrition_guidance)
        self.assertEqual(nutrition_guidance["title"], "营养和喂养指导")
        
        # 测试安全指导
        safety_guidance = self.knowledge_base.get_age_specific_guidance("0-6", "safety")
        self.assertIsNotNone(safety_guidance)
        self.assertIn("title", safety_guidance)
        self.assertIn("content", safety_guidance)
        
        # 测试发展里程碑
        milestones = self.knowledge_base.get_age_specific_guidance("0-6", "milestones")
        self.assertIsNotNone(milestones)
        self.assertIn("title", milestones)
        self.assertIn("content", milestones)
    
    def test_get_age_specific_guidance_school_age(self):
        """测试获取6-12岁年龄段指导"""
        # 测试学习指导
        learning_guidance = self.knowledge_base.get_age_specific_guidance("6-12", "learning")
        self.assertIsNotNone(learning_guidance)
        self.assertIn("title", learning_guidance)
        self.assertIn("content", learning_guidance)
        self.assertEqual(learning_guidance["title"], "学习能力发展")
        
        # 测试社交技能指导
        social_guidance = self.knowledge_base.get_age_specific_guidance("6-12", "social")
        self.assertIsNotNone(social_guidance)
        self.assertIn("title", social_guidance)
        self.assertIn("content", social_guidance)
        
        # 测试情绪管理指导
        emotional_guidance = self.knowledge_base.get_age_specific_guidance("6-12", "emotional")
        self.assertIsNotNone(emotional_guidance)
        self.assertIn("title", emotional_guidance)
        self.assertIn("content", emotional_guidance)
    
    def test_get_age_specific_guidance_adolescence(self):
        """测试获取12-18岁年龄段指导"""
        # 测试青春期指导
        puberty_guidance = self.knowledge_base.get_age_specific_guidance("12-18", "puberty")
        self.assertIsNotNone(puberty_guidance)
        self.assertIn("title", puberty_guidance)
        self.assertIn("content", puberty_guidance)
        self.assertEqual(puberty_guidance["title"], "青春期身体变化")
        
        # 测试心理健康指导
        mental_health_guidance = self.knowledge_base.get_age_specific_guidance("12-18", "mental_health")
        self.assertIsNotNone(mental_health_guidance)
        self.assertIn("title", mental_health_guidance)
        self.assertIn("content", mental_health_guidance)
        
        # 测试独立性指导
        independence_guidance = self.knowledge_base.get_age_specific_guidance("12-18", "independence")
        self.assertIsNotNone(independence_guidance)
        self.assertIn("title", independence_guidance)
        self.assertIn("content", independence_guidance)
        
        # 测试未来规划指导
        future_planning_guidance = self.knowledge_base.get_age_specific_guidance("12-18", "future_planning")
        self.assertIsNotNone(future_planning_guidance)
        self.assertIn("title", future_planning_guidance)
        self.assertIn("content", future_planning_guidance)
    
    def test_get_age_specific_guidance_invalid_inputs(self):
        """测试无效输入的处理"""
        # 测试无效年龄段
        result = self.knowledge_base.get_age_specific_guidance("invalid", "nutrition")
        self.assertIsNone(result)
        
        # 测试无效主题
        result = self.knowledge_base.get_age_specific_guidance("0-6", "invalid_topic")
        self.assertIsNone(result)
        
        # 测试都无效
        result = self.knowledge_base.get_age_specific_guidance("invalid", "invalid_topic")
        self.assertIsNone(result)
    
    def test_get_development_milestones(self):
        """测试获取发展里程碑"""
        # 测试0-6岁发展里程碑
        milestones_0_6 = self.knowledge_base.get_development_milestones("0-6")
        self.assertIsNotNone(milestones_0_6)
        self.assertIn("title", milestones_0_6)
        self.assertIn("content", milestones_0_6)
        
        # 测试6-12岁发展里程碑
        milestones_6_12 = self.knowledge_base.get_development_milestones("6-12")
        self.assertIsNotNone(milestones_6_12)
        self.assertIn("title", milestones_6_12)
        self.assertIn("content", milestones_6_12)
        self.assertEqual(milestones_6_12["title"], "学龄期发展里程碑")
        
        # 测试12-18岁发展里程碑
        milestones_12_18 = self.knowledge_base.get_development_milestones("12-18")
        self.assertIsNotNone(milestones_12_18)
        self.assertIn("title", milestones_12_18)
        self.assertIn("content", milestones_12_18)
        self.assertEqual(milestones_12_18["title"], "青春期发展里程碑")
        
        # 测试无效年龄段
        result = self.knowledge_base.get_development_milestones("invalid")
        self.assertIsNone(result)
    
    def test_get_common_concerns(self):
        """测试获取常见关注点"""
        # 测试0-6岁常见关注点
        concerns_0_6 = self.knowledge_base.get_common_concerns("0-6")
        self.assertIsInstance(concerns_0_6, list)
        self.assertGreater(len(concerns_0_6), 0)
        self.assertIn("喂养和营养问题", concerns_0_6)
        self.assertIn("睡眠习惯建立", concerns_0_6)
        
        # 测试6-12岁常见关注点
        concerns_6_12 = self.knowledge_base.get_common_concerns("6-12")
        self.assertIsInstance(concerns_6_12, list)
        self.assertGreater(len(concerns_6_12), 0)
        self.assertIn("学习成绩压力", concerns_6_12)
        self.assertIn("同伴关系问题", concerns_6_12)
        
        # 测试12-18岁常见关注点
        concerns_12_18 = self.knowledge_base.get_common_concerns("12-18")
        self.assertIsInstance(concerns_12_18, list)
        self.assertGreater(len(concerns_12_18), 0)
        self.assertIn("青春期身体变化", concerns_12_18)
        self.assertIn("学业压力应对", concerns_12_18)
        
        # 测试无效年龄段
        concerns_invalid = self.knowledge_base.get_common_concerns("invalid")
        self.assertEqual(concerns_invalid, [])
    
    def test_search_knowledge(self):
        """测试知识搜索功能"""
        # 测试营养相关搜索
        results = self.knowledge_base.search_knowledge("0-6", ["营养", "喂养"])
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # 检查结果结构
        for result in results:
            self.assertIn("topic", result)
            self.assertIn("title", result)
            self.assertIn("content", result)
            self.assertIn("relevance_score", result)
            self.assertIsInstance(result["relevance_score"], float)
        
        # 测试学习相关搜索
        results = self.knowledge_base.search_knowledge("6-12", ["学习", "教育"])
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # 测试青春期相关搜索
        results = self.knowledge_base.search_knowledge("12-18", ["青春期", "心理"])
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # 测试无匹配关键词
        results = self.knowledge_base.search_knowledge("0-6", ["不存在的关键词"])
        self.assertIsInstance(results, list)
        
        # 测试无效年龄段
        results = self.knowledge_base.search_knowledge("invalid", ["营养"])
        self.assertEqual(results, [])
    
    def test_get_all_topics(self):
        """测试获取所有主题"""
        # 测试0-6岁主题
        topics_0_6 = self.knowledge_base.get_all_topics("0-6")
        self.assertIsInstance(topics_0_6, list)
        self.assertGreater(len(topics_0_6), 0)
        self.assertIn("nutrition", topics_0_6)
        self.assertIn("safety", topics_0_6)
        self.assertIn("milestones", topics_0_6)
        
        # 测试6-12岁主题
        topics_6_12 = self.knowledge_base.get_all_topics("6-12")
        self.assertIsInstance(topics_6_12, list)
        self.assertGreater(len(topics_6_12), 0)
        self.assertIn("learning", topics_6_12)
        self.assertIn("social", topics_6_12)
        self.assertIn("emotional", topics_6_12)
        
        # 测试12-18岁主题
        topics_12_18 = self.knowledge_base.get_all_topics("12-18")
        self.assertIsInstance(topics_12_18, list)
        self.assertGreater(len(topics_12_18), 0)
        self.assertIn("puberty", topics_12_18)
        self.assertIn("mental_health", topics_12_18)
        self.assertIn("independence", topics_12_18)
        self.assertIn("future_planning", topics_12_18)
        
        # 测试无效年龄段
        topics_invalid = self.knowledge_base.get_all_topics("invalid")
        self.assertEqual(topics_invalid, [])
    
    def test_validate_age_group(self):
        """测试年龄段验证"""
        # 测试有效年龄段
        self.assertTrue(self.knowledge_base.validate_age_group("0-6"))
        self.assertTrue(self.knowledge_base.validate_age_group("6-12"))
        self.assertTrue(self.knowledge_base.validate_age_group("12-18"))
        
        # 测试无效年龄段
        self.assertFalse(self.knowledge_base.validate_age_group("invalid"))
        self.assertFalse(self.knowledge_base.validate_age_group("0-18"))
        self.assertFalse(self.knowledge_base.validate_age_group(""))
        self.assertFalse(self.knowledge_base.validate_age_group(None))
    
    def test_calculate_relevance(self):
        """测试相关性计算"""
        # 测试基本相关性计算
        content = "这是关于营养和喂养的内容，包含营养指导"
        keywords = ["营养", "喂养"]
        relevance = self.knowledge_base._calculate_relevance(content, keywords)
        self.assertIsInstance(relevance, float)
        self.assertGreaterEqual(relevance, 0.0)
        self.assertLessEqual(relevance, 1.0)
        
        # 测试无匹配关键词
        relevance = self.knowledge_base._calculate_relevance(content, ["不存在"])
        self.assertEqual(relevance, 0.0)
        
        # 测试空内容
        relevance = self.knowledge_base._calculate_relevance("", ["营养"])
        self.assertEqual(relevance, 0.0)
    
    def test_knowledge_content_structure(self):
        """测试知识内容结构的完整性"""
        # 检查0-6岁知识结构
        early_childhood = self.knowledge_base.knowledge_base["0-6"]
        self.assertIn("nutrition", early_childhood)
        self.assertIn("safety", early_childhood)
        self.assertIn("milestones", early_childhood)
        
        # 检查营养内容结构
        nutrition = early_childhood["nutrition"]
        self.assertIn("title", nutrition)
        self.assertIn("content", nutrition)
        
        nutrition_content = nutrition["content"]
        self.assertIn("0-6months", nutrition_content)
        self.assertIn("6-12months", nutrition_content)
        self.assertIn("1-3years", nutrition_content)
        self.assertIn("3-6years", nutrition_content)
        
        # 检查6-12岁知识结构
        school_age = self.knowledge_base.knowledge_base["6-12"]
        self.assertIn("learning", school_age)
        self.assertIn("social", school_age)
        self.assertIn("emotional", school_age)
        self.assertIn("physical", school_age)
        
        # 检查12-18岁知识结构
        adolescence = self.knowledge_base.knowledge_base["12-18"]
        self.assertIn("puberty", adolescence)
        self.assertIn("mental_health", adolescence)
        self.assertIn("independence", adolescence)
        self.assertIn("future_planning", adolescence)
    
    def test_knowledge_content_completeness(self):
        """测试知识内容的完整性"""
        # 检查每个年龄段都有足够的内容
        for age_group in ["0-6", "6-12", "12-18"]:
            topics = self.knowledge_base.get_all_topics(age_group)
            self.assertGreaterEqual(len(topics), 3, f"年龄段 {age_group} 的主题数量不足")
            
            # 检查每个主题都有标题和内容
            for topic in topics:
                guidance = self.knowledge_base.get_age_specific_guidance(age_group, topic)
                self.assertIsNotNone(guidance, f"年龄段 {age_group} 的主题 {topic} 内容为空")
                self.assertIn("title", guidance, f"年龄段 {age_group} 的主题 {topic} 缺少标题")
                self.assertIn("content", guidance, f"年龄段 {age_group} 的主题 {topic} 缺少内容")
                self.assertIsInstance(guidance["title"], str)
                self.assertGreater(len(guidance["title"]), 0)


if __name__ == '__main__':
    unittest.main()