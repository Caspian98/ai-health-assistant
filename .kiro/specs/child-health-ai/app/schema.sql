-- 儿童健康成长AI助手数据库架构

-- 儿童档案表
CREATE TABLE IF NOT EXISTS children (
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

-- 成长记录表
CREATE TABLE IF NOT EXISTS growth_records (
    id TEXT PRIMARY KEY,
    child_id TEXT NOT NULL,
    record_type TEXT NOT NULL,  -- 'consultation', 'milestone', 'concern'
    content TEXT NOT NULL,
    advice_given TEXT,
    follow_up_needed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id)
);

-- 进度跟踪表
CREATE TABLE IF NOT EXISTS progress_tracking (
    id TEXT PRIMARY KEY,
    child_id TEXT NOT NULL,
    advice_id TEXT NOT NULL,
    advice_content TEXT,  -- 建议内容
    advice_type TEXT DEFAULT 'general',  -- 建议类型
    implementation_status TEXT CHECK(implementation_status IN ('not_started', 'in_progress', 'completed', 'abandoned')),
    effectiveness_rating INTEGER CHECK(effectiveness_rating BETWEEN 1 AND 5),
    parent_feedback TEXT,
    next_check_date DATE,
    start_date DATE,  -- 开始实施日期
    completion_date DATE,  -- 完成日期
    milestones TEXT,  -- JSON格式存储里程碑记录
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (child_id) REFERENCES children(id)
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_children_parent_id ON children(parent_id);
CREATE INDEX IF NOT EXISTS idx_children_age_group ON children(age_group);
CREATE INDEX IF NOT EXISTS idx_growth_records_child_id ON growth_records(child_id);
CREATE INDEX IF NOT EXISTS idx_progress_tracking_child_id ON progress_tracking(child_id);