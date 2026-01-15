"""
年龄段专用知识库模块

提供不同年龄段儿童的专业发展知识和指导内容
"""

from typing import Dict, List, Optional, Any
from enum import Enum
from .cache_manager import cached, cache_manager


class KnowledgeCategory(Enum):
    """知识类别枚举"""
    NUTRITION = "nutrition"                    # 营养
    SAFETY = "safety"                         # 安全
    DEVELOPMENT_MILESTONES = "milestones"     # 发展里程碑
    LEARNING = "learning"                     # 学习
    SOCIAL_SKILLS = "social"                  # 社交技能
    EMOTIONAL_REGULATION = "emotional"        # 情绪管理
    PHYSICAL_DEVELOPMENT = "physical"         # 身体发育
    PUBERTY_CHANGES = "puberty"              # 青春期变化
    INDEPENDENCE = "independence"             # 独立性
    MENTAL_HEALTH = "mental_health"          # 心理健康
    FUTURE_PLANNING = "future_planning"       # 未来规划


class AgeGroupKnowledgeBase:
    """年龄段专用知识库
    
    提供分年龄段的儿童发展知识、指导建议和常见问题解答
    """
    
    def __init__(self):
        """初始化知识库"""
        self.knowledge_base = self._initialize_knowledge_base()
    
    def _initialize_knowledge_base(self) -> Dict[str, Dict[str, Any]]:
        """初始化知识库内容"""
        return {
            "0-6": self._get_early_childhood_knowledge(),
            "6-12": self._get_school_age_knowledge(),
            "12-18": self._get_adolescence_knowledge()
        }
    
    def _get_early_childhood_knowledge(self) -> Dict[str, Any]:
        """获取0-6岁早期发展期知识库"""
        return {
            "nutrition": {
                "title": "营养和喂养指导",
                "content": {
                    "0-6months": {
                        "primary_nutrition": "母乳或配方奶",
                        "feeding_frequency": "每2-3小时一次",
                        "key_points": [
                            "母乳是最佳营养来源",
                            "按需喂养，观察饥饿信号",
                            "确保充足的维生素D补充",
                            "避免过早添加辅食"
                        ],
                        "warning_signs": [
                            "体重增长缓慢",
                            "频繁呕吐",
                            "拒绝进食",
                            "严重腹泻"
                        ]
                    },
                    "6-12months": {
                        "primary_nutrition": "母乳/配方奶 + 辅食",
                        "feeding_frequency": "奶类4-6次，辅食2-3次",
                        "key_points": [
                            "6个月开始添加辅食",
                            "从单一食物开始，逐步增加",
                            "注意食物过敏反应",
                            "培养自主进食能力"
                        ],
                        "recommended_foods": [
                            "铁强化米粉",
                            "蔬菜泥",
                            "水果泥",
                            "肉类泥"
                        ]
                    },
                    "1-3years": {
                        "primary_nutrition": "家庭饮食为主",
                        "feeding_frequency": "三餐两点",
                        "key_points": [
                            "营养均衡，食物多样化",
                            "控制糖分和盐分摄入",
                            "培养良好饮食习惯",
                            "避免挑食偏食"
                        ],
                        "daily_requirements": {
                            "奶类": "400-500ml",
                            "谷物": "100-150g",
                            "蔬菜": "150-200g",
                            "水果": "100-150g",
                            "肉蛋": "50-75g"
                        }
                    },
                    "3-6years": {
                        "primary_nutrition": "均衡膳食",
                        "feeding_frequency": "三餐两点",
                        "key_points": [
                            "建立规律饮食时间",
                            "鼓励尝试新食物",
                            "控制零食摄入",
                            "培养餐桌礼仪"
                        ],
                        "nutrition_focus": [
                            "充足的蛋白质支持生长",
                            "钙质促进骨骼发育",
                            "铁质预防贫血",
                            "维生素支持免疫系统"
                        ]
                    }
                }
            },
            "safety": {
                "title": "安全防护指导",
                "content": {
                    "home_safety": {
                        "infant_safety": [
                            "安全睡眠环境（仰卧睡觉）",
                            "防止窒息（避免松软物品）",
                            "水温控制（洗澡水37-40°C）",
                            "防止跌落（婴儿床护栏）"
                        ],
                        "toddler_safety": [
                            "安装安全门和护栏",
                            "锁好药品和清洁用品",
                            "防止触电（插座保护盖）",
                            "尖锐物品收纳"
                        ],
                        "preschool_safety": [
                            "教授基本安全规则",
                            "厨房安全（远离热源）",
                            "楼梯安全（扶手使用）",
                            "窗户安全（防护网）"
                        ]
                    },
                    "outdoor_safety": [
                        "交通安全教育",
                        "陌生人防范",
                        "游乐场安全",
                        "防晒和防蚊虫"
                    ],
                    "emergency_situations": [
                        "发热处理",
                        "外伤处理",
                        "中毒急救",
                        "窒息急救"
                    ]
                }
            },
            "milestones": {
                "title": "发展里程碑",
                "content": {
                    "motor_development": {
                        "0-3months": [
                            "抬头片刻",
                            "手脚活动",
                            "对声音有反应",
                            "眼睛跟踪物体"
                        ],
                        "3-6months": [
                            "翻身",
                            "坐立（有支撑）",
                            "抓握物品",
                            "发出咿呀声"
                        ],
                        "6-12months": [
                            "独立坐立",
                            "爬行",
                            "站立（有支撑）",
                            "说出第一个词"
                        ],
                        "1-2years": [
                            "独立行走",
                            "跑步",
                            "上下楼梯",
                            "词汇量50-200个"
                        ],
                        "2-3years": [
                            "跳跃",
                            "骑三轮车",
                            "简单句子",
                            "如厕训练"
                        ],
                        "3-6years": [
                            "单脚站立",
                            "画简单图形",
                            "复杂句子表达",
                            "社交游戏参与"
                        ]
                    },
                    "cognitive_development": {
                        "key_stages": [
                            "感知运动期（0-2岁）",
                            "前运算期（2-7岁）"
                        ],
                        "milestones": [
                            "物体恒存概念",
                            "符号思维发展",
                            "语言快速发展",
                            "想象力丰富"
                        ]
                    }
                }
            }
        }
    
    def _get_school_age_knowledge(self) -> Dict[str, Any]:
        """获取6-12岁学龄期知识库"""
        return {
            "learning": {
                "title": "学习能力发展",
                "content": {
                    "cognitive_development": {
                        "key_characteristics": [
                            "具体运算思维发展",
                            "逻辑推理能力增强",
                            "注意力持续时间延长",
                            "记忆策略开始形成"
                        ],
                        "learning_skills": [
                            "阅读理解能力",
                            "数学概念理解",
                            "科学探索兴趣",
                            "艺术创造能力"
                        ]
                    },
                    "study_habits": {
                        "environment": [
                            "安静的学习空间",
                            "充足的光线",
                            "整洁的桌面",
                            "减少干扰因素"
                        ],
                        "time_management": [
                            "制定学习计划",
                            "合理安排作业时间",
                            "劳逸结合",
                            "充足睡眠保证"
                        ],
                        "motivation": [
                            "设定可达成的目标",
                            "及时给予鼓励",
                            "培养内在动机",
                            "建立成就感"
                        ]
                    },
                    "learning_difficulties": {
                        "common_issues": [
                            "注意力不集中",
                            "阅读困难",
                            "数学学习障碍",
                            "写作困难"
                        ],
                        "support_strategies": [
                            "个性化教学方法",
                            "多感官学习",
                            "分步骤指导",
                            "专业评估和干预"
                        ]
                    }
                }
            },
            "social": {
                "title": "社交技能发展",
                "content": {
                    "peer_relationships": {
                        "friendship_development": [
                            "学会分享和合作",
                            "理解他人感受",
                            "解决冲突的能力",
                            "建立稳定友谊"
                        ],
                        "social_skills": [
                            "有效沟通",
                            "倾听他人",
                            "表达自己的需求",
                            "尊重差异"
                        ]
                    },
                    "group_activities": {
                        "benefits": [
                            "培养团队合作精神",
                            "学习规则遵守",
                            "发展领导能力",
                            "增强归属感"
                        ],
                        "recommended_activities": [
                            "体育运动",
                            "艺术创作",
                            "科学实验",
                            "社区服务"
                        ]
                    },
                    "bullying_prevention": {
                        "recognition_signs": [
                            "不愿上学",
                            "情绪变化",
                            "身体伤痕",
                            "社交退缩"
                        ],
                        "prevention_strategies": [
                            "建立自信心",
                            "教授应对技巧",
                            "寻求成人帮助",
                            "培养支持网络"
                        ]
                    }
                }
            },
            "emotional": {
                "title": "情绪管理",
                "content": {
                    "emotional_development": [
                        "情绪词汇丰富",
                        "情绪调节能力增强",
                        "共情能力发展",
                        "道德感形成"
                    ],
                    "regulation_strategies": [
                        "深呼吸技巧",
                        "积极自我对话",
                        "问题解决方法",
                        "寻求支持"
                    ],
                    "common_challenges": [
                        "学业压力",
                        "同伴压力",
                        "家庭期望",
                        "自我认知"
                    ]
                }
            },
            "physical": {
                "title": "身体发育",
                "content": {
                    "growth_patterns": [
                        "稳定的身高体重增长",
                        "运动技能精细化",
                        "体力和耐力增强",
                        "协调性提高"
                    ],
                    "nutrition_needs": [
                        "均衡营养摄入",
                        "充足的钙质",
                        "适量的蛋白质",
                        "维生素和矿物质"
                    ],
                    "physical_activity": [
                        "每天至少60分钟运动",
                        "多样化的运动形式",
                        "培养运动兴趣",
                        "安全运动意识"
                    ]
                }
            }
        }
    
    def _get_adolescence_knowledge(self) -> Dict[str, Any]:
        """获取12-18岁青春期知识库"""
        return {
            "puberty": {
                "title": "青春期身体变化",
                "content": {
                    "physical_changes": {
                        "boys": [
                            "身高快速增长",
                            "声音变化",
                            "肌肉发育",
                            "第二性征出现"
                        ],
                        "girls": [
                            "身高增长高峰",
                            "乳房发育",
                            "月经初潮",
                            "体型变化"
                        ],
                        "common_concerns": [
                            "身体形象焦虑",
                            "发育时间差异",
                            "皮肤问题",
                            "体重变化"
                        ]
                    },
                    "emotional_changes": [
                        "情绪波动增大",
                        "自我意识增强",
                        "独立性需求",
                        "同伴影响重要"
                    ],
                    "guidance_strategies": [
                        "开放的沟通",
                        "提供准确信息",
                        "尊重隐私需求",
                        "专业咨询支持"
                    ]
                }
            },
            "mental_health": {
                "title": "心理健康",
                "content": {
                    "common_issues": [
                        "焦虑和抑郁",
                        "学业压力",
                        "身份认同困惑",
                        "人际关系问题"
                    ],
                    "warning_signs": [
                        "持续的情绪低落",
                        "社交退缩",
                        "学业成绩下降",
                        "睡眠和食欲变化"
                    ],
                    "support_strategies": [
                        "建立信任关系",
                        "鼓励表达情感",
                        "寻求专业帮助",
                        "建立支持网络"
                    ],
                    "resilience_building": [
                        "培养应对技能",
                        "建立自我效能感",
                        "发展兴趣爱好",
                        "维持健康生活方式"
                    ]
                }
            },
            "independence": {
                "title": "独立性培养",
                "content": {
                    "life_skills": [
                        "时间管理",
                        "财务管理",
                        "家务技能",
                        "自我照顾"
                    ],
                    "decision_making": [
                        "分析问题能力",
                        "权衡利弊",
                        "承担责任",
                        "从错误中学习"
                    ],
                    "gradual_independence": [
                        "增加自主选择机会",
                        "设定合理边界",
                        "提供指导而非控制",
                        "鼓励自我反思"
                    ]
                }
            },
            "future_planning": {
                "title": "未来规划",
                "content": {
                    "academic_planning": [
                        "学科兴趣探索",
                        "升学路径规划",
                        "学习目标设定",
                        "考试准备策略"
                    ],
                    "career_exploration": [
                        "职业兴趣测试",
                        "实习和志愿服务",
                        "技能发展",
                        "网络建立"
                    ],
                    "life_goals": [
                        "价值观澄清",
                        "短期和长期目标",
                        "行动计划制定",
                        "定期评估调整"
                    ]
                }
            }
        }
    
    @cached(ttl=7200, key_prefix="kb_guidance")
    def get_age_specific_guidance(self, age_group: str, topic: str) -> Optional[Dict[str, Any]]:
        """获取特定年龄段和主题的指导内容
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            topic: 主题 (如 "nutrition", "safety", "learning" 等)
            
        Returns:
            指导内容字典，如果未找到则返回None
        """
        if age_group not in self.knowledge_base:
            return None
        
        return self.knowledge_base[age_group].get(topic)
    
    @cached(ttl=7200, key_prefix="kb_milestones")
    def get_development_milestones(self, age_group: str) -> Optional[Dict[str, Any]]:
        """获取特定年龄段的发展里程碑
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            
        Returns:
            发展里程碑信息
        """
        if age_group == "0-6":
            return self.knowledge_base["0-6"].get("milestones")
        elif age_group == "6-12":
            # 学龄期的发展里程碑主要体现在学习和社交方面
            return {
                "title": "学龄期发展里程碑",
                "content": {
                    "academic_milestones": [
                        "6-7岁：基础读写能力",
                        "8-9岁：数学运算能力",
                        "10-11岁：抽象思维萌芽",
                        "11-12岁：逻辑推理能力"
                    ],
                    "social_milestones": [
                        "建立稳定友谊",
                        "理解社会规则",
                        "发展道德感",
                        "团队合作能力"
                    ]
                }
            }
        elif age_group == "12-18":
            # 青春期的发展里程碑主要体现在身心发展方面
            return {
                "title": "青春期发展里程碑",
                "content": {
                    "physical_milestones": [
                        "12-14岁：青春期开始",
                        "14-16岁：快速生长期",
                        "16-18岁：接近成人体型"
                    ],
                    "cognitive_milestones": [
                        "抽象思维发展",
                        "批判性思维",
                        "未来规划能力",
                        "价值观形成"
                    ]
                }
            }
        
        return None
    
    @cached(ttl=7200, key_prefix="kb_concerns")
    def get_common_concerns(self, age_group: str) -> List[str]:
        """获取特定年龄段的常见关注点
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            
        Returns:
            常见关注点列表
        """
        concerns_map = {
            "0-6": [
                "喂养和营养问题",
                "睡眠习惯建立",
                "发育里程碑达成",
                "语言发展迟缓",
                "行为管理困难",
                "安全事故预防",
                "疫苗接种安排",
                "早期教育选择",
                "分离焦虑处理",
                "如厕训练问题"
            ],
            "6-12": [
                "学习成绩压力",
                "注意力不集中",
                "同伴关系问题",
                "情绪管理困难",
                "网络使用管理",
                "课外活动选择",
                "身体发育差异",
                "自信心建立",
                "责任感培养",
                "兴趣爱好发展"
            ],
            "12-18": [
                "青春期身体变化",
                "学业压力应对",
                "同伴压力影响",
                "情绪波动管理",
                "独立性与依赖",
                "未来规划焦虑",
                "网络成瘾风险",
                "早恋问题处理",
                "自我认同困惑",
                "亲子关系紧张"
            ]
        }
        
        return concerns_map.get(age_group, [])
    
    @cached(ttl=3600, key_prefix="kb_search")
    def search_knowledge(self, age_group: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """根据关键词搜索知识库内容
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            keywords: 搜索关键词列表
            
        Returns:
            匹配的知识内容列表
        """
        if age_group not in self.knowledge_base:
            return []
        
        results = []
        age_knowledge = self.knowledge_base[age_group]
        
        for topic, content in age_knowledge.items():
            # 检查标题是否包含关键词
            title = content.get("title", "")
            content_str = str(content)
            
            for keyword in keywords:
                if (keyword.lower() in title.lower() or 
                    keyword.lower() in content_str.lower()):
                    results.append({
                        "topic": topic,
                        "title": title,
                        "content": content,
                        "relevance_score": self._calculate_relevance(content_str, keywords)
                    })
                    break
        
        # 按相关性排序
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results
    
    def _calculate_relevance(self, content: str, keywords: List[str]) -> float:
        """计算内容与关键词的相关性分数
        
        Args:
            content: 内容字符串
            keywords: 关键词列表
            
        Returns:
            相关性分数 (0-1)
        """
        content_lower = content.lower()
        total_matches = 0
        
        for keyword in keywords:
            matches = content_lower.count(keyword.lower())
            total_matches += matches
        
        # 简单的相关性计算：匹配次数 / 内容长度
        if len(content) == 0:
            return 0.0
        
        return min(total_matches / len(content) * 1000, 1.0)
    
    def get_all_topics(self, age_group: str) -> List[str]:
        """获取特定年龄段的所有主题
        
        Args:
            age_group: 年龄段 ("0-6", "6-12", "12-18")
            
        Returns:
            主题列表
        """
        if age_group not in self.knowledge_base:
            return []
        
        return list(self.knowledge_base[age_group].keys())
    
    def validate_age_group(self, age_group: str) -> bool:
        """验证年龄段是否有效
        
        Args:
            age_group: 年龄段字符串
            
        Returns:
            是否有效
        """
        return age_group in self.knowledge_base