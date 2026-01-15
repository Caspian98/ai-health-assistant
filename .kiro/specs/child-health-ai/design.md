# 儿童健康成长AI助手设计文档

## 概述

儿童健康成长AI助手是一个基于现有健康助手平台扩展的智能系统，专门为0-18岁儿童的健康成长提供个性化指导。系统将利用现有的Flask后端架构、意图识别系统和动态提示词管理机制，新增儿童专用的知识库、年龄段分类逻辑和定制化建议生成功能。

## 架构设计

### 系统架构图

```mermaid
graph TB
    A[前端界面] --> B[API网关]
    B --> C[儿童档案管理]
    B --> D[意图识别增强]
    B --> E[年龄段分类器]
    
    C --> F[儿童信息存储]
    D --> G[儿童专用意图模型]
    E --> H[年龄段知识库]
    
    G --> I[动态提示词管理]
    H --> I
    I --> J[AI推理引擎]
    
    J --> K[建议生成器]
    K --> L[进度跟踪系统]
    L --> M[反馈收集]
    
    F --> N[SQLite数据库]
    H --> O[儿童发展知识库]
    M --> P[日志系统]
```

### 核心组件

1. **儿童档案管理模块** - 管理多个儿童的基本信息和成长记录
2. **年龄段分类器** - 根据年龄提供针对性的建议逻辑
3. **儿童专用意图识别** - 扩展现有意图识别，增加儿童健康相关意图
4. **年龄段知识库** - 分年龄段的专业儿童发展知识
5. **建议生成器** - 基于年龄段和问题类型生成定制化建议
6. **进度跟踪系统** - 跟踪建议实施效果和儿童成长变化

## 组件和接口设计

### 1. 儿童档案管理模块

```python
class ChildProfileManager:
    def create_child_profile(self, parent_id: str, child_data: dict) -> str
    def get_child_profile(self, child_id: str) -> dict
    def update_child_profile(self, child_id: str, updates: dict) -> bool
    def list_children(self, parent_id: str) -> list
    def get_age_group(self, child_id: str) -> str  # "0-6", "6-12", "12-18"
```

**接口设计：**
- `POST /api/children` - 创建儿童档案
- `GET /api/children/{child_id}` - 获取儿童信息
- `PUT /api/children/{child_id}` - 更新儿童信息
- `GET /api/children` - 获取家长的所有儿童列表

### 2. 年龄段分类器

```python
class AgeGroupClassifier:
    def classify_age_group(self, age_months: int) -> str
    def get_development_stage(self, age_months: int) -> dict
    def get_age_specific_concerns(self, age_group: str) -> list
```

**年龄段划分：**
- **0-6岁（早期发展期）**：0-72个月
  - 0-12个月：婴儿期
  - 13-36个月：幼儿期
  - 37-72个月：学龄前期
- **6-12岁（学龄期）**：73-144个月
- **12-18岁（青春期）**：145-216个月

### 3. 儿童专用意图识别

扩展现有的`IntentRecognizer`类，新增儿童健康相关意图：

```python
class ChildHealthIntentRecognizer(IntentRecognizer):
    CHILD_HEALTH_INTENTS = {
        'growth_development': 1001,    # 生长发育咨询
        'nutrition_feeding': 1002,     # 营养喂养
        'behavior_psychology': 1003,   # 行为心理
        'safety_prevention': 1004,     # 安全预防
        'learning_education': 1005,    # 学习教育
        'sleep_habits': 1006,          # 睡眠习惯
        'social_skills': 1007,         # 社交技能
        'puberty_changes': 1008,       # 青春期变化
        'parent_guidance': 1009,       # 家长指导
        'emergency_child': 1010        # 儿童紧急情况
    }
```

### 4. 年龄段知识库

```python
class AgeGroupKnowledgeBase:
    def __init__(self):
        self.knowledge_base = {
            "0-6": {
                "development_milestones": {...},
                "nutrition_guidelines": {...},
                "safety_concerns": {...},
                "common_issues": {...}
            },
            "6-12": {
                "learning_development": {...},
                "social_skills": {...},
                "physical_development": {...},
                "emotional_regulation": {...}
            },
            "12-18": {
                "puberty_changes": {...},
                "independence_building": {...},
                "mental_health": {...},
                "future_planning": {...}
            }
        }
    
    def get_age_specific_guidance(self, age_group: str, topic: str) -> dict
    def get_development_milestones(self, age_group: str) -> list
    def get_common_concerns(self, age_group: str) -> list
```

### 5. 建议生成器

```python
class ChildHealthAdviceGenerator:
    def generate_advice(self, child_profile: dict, question: str, intent: dict) -> dict
    def customize_for_age_group(self, base_advice: str, age_group: str) -> str
    def add_safety_warnings(self, advice: dict, age_group: str) -> dict
    def format_for_parents(self, advice: dict) -> dict
```

## 数据模型

### 儿童档案表 (children)

```sql
CREATE TABLE children (
    id TEXT PRIMARY KEY,
    parent_id TEXT NOT NULL,
    name TEXT NOT NULL,
    birth_date DATE NOT NULL,
    gender TEXT CHECK(gender IN ('male', 'female')),
    current_age_months INTEGER NOT NULL,
    age_group TEXT CHECK(age_group IN ('0-6', '6-12', '12-18')),
    special_conditions TEXT,  -- JSON格式存储特殊情况
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 成长记录表 (growth_records)

```sql
CREATE TABLE growth_records (
    id TEXT PRIMARY KEY,
    child_id TEXT NOT NULL,
    record_type TEXT NOT NULL,  -- 'consultation', 'milestone', 'concern'
    content TEXT NOT NULL,
    advice_given TEXT,
    follow_up_needed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id)
);
```

### 进度跟踪表 (progress_tracking)

```sql
CREATE TABLE progress_tracking (
    id TEXT PRIMARY KEY,
    child_id TEXT NOT NULL,
    advice_id TEXT NOT NULL,
    implementation_status TEXT CHECK(implementation_status IN ('not_started', 'in_progress', 'completed', 'abandoned')),
    effectiveness_rating INTEGER CHECK(effectiveness_rating BETWEEN 1 AND 5),
    parent_feedback TEXT,
    next_check_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id)
);
```

## 错误处理

### 错误类型定义

```python
class ChildHealthError(Exception):
    pass

class AgeGroupError(ChildHealthError):
    """年龄段相关错误"""
    pass

class ChildProfileError(ChildHealthError):
    """儿童档案相关错误"""
    pass

class SafetyWarningError(ChildHealthError):
    """安全警告相关错误"""
    pass
```

### 错误处理策略

1. **输入验证错误**：返回具体的验证失败信息
2. **年龄段识别错误**：使用默认的通用建议
3. **知识库查询失败**：降级到基础建议模板
4. **安全相关问题**：强制显示专业医疗建议提示

## 测试策略

### 单元测试

1. **儿童档案管理测试**
   - 创建、更新、删除儿童档案
   - 年龄计算和年龄段分类
   - 多儿童管理

2. **意图识别测试**
   - 儿童健康相关问题的意图识别准确性
   - 不同年龄段问题的分类效果
   - 边界情况处理

3. **建议生成测试**
   - 不同年龄段建议的差异化
   - 安全警告的正确触发
   - 建议内容的完整性

### 集成测试

1. **端到端流程测试**
   - 从问题输入到建议生成的完整流程
   - 多轮对话的上下文保持
   - 进度跟踪功能

2. **数据一致性测试**
   - 儿童档案与建议记录的关联
   - 进度跟踪数据的准确性

### 安全测试

1. **儿童隐私保护测试**
   - 敏感信息的加密存储
   - 访问权限控制
   - 数据删除的完整性

2. **内容安全测试**
   - 不适宜内容的过滤
   - 紧急情况的正确识别和处理

## 性能考虑

### 响应时间优化

1. **知识库缓存**：将常用的年龄段知识缓存在内存中
2. **意图识别优化**：针对儿童健康问题优化模型性能
3. **数据库索引**：为常用查询字段建立索引

### 扩展性设计

1. **模块化架构**：各组件独立，便于单独扩展
2. **配置化知识库**：支持动态更新儿童发展知识
3. **插件化建议生成**：支持添加新的建议生成策略

## 安全和隐私

### 数据保护措施

1. **加密存储**：儿童个人信息使用AES加密
2. **访问控制**：基于家长身份的权限管理
3. **数据最小化**：只收集必要的儿童信息
4. **定期清理**：自动删除过期的临时数据

### 合规性考虑

1. **儿童隐私法规**：遵循COPPA等儿童隐私保护法规
2. **医疗建议免责**：明确系统提供的是健康指导而非医疗诊断
3. **紧急情况处理**：对可能的安全风险提供明确的专业医疗建议

### 内容安全

1. **敏感话题处理**：对涉及儿童安全的敏感话题提供谨慎的回应
2. **专业边界**：明确区分健康指导和医疗诊断的边界
3. **紧急情况识别**：自动识别需要立即医疗关注的情况