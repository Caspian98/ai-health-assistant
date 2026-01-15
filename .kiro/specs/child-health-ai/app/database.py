"""
数据库初始化和管理模块
"""
import sqlite3
import os
from flask import current_app, g
from contextlib import contextmanager
import threading
import time

# 数据库连接池
_connection_pool = threading.local()

def get_db():
    """获取数据库连接（优化版本）"""
    if 'db' not in g:
        db_path = current_app.config['DATABASE_URL'].replace('sqlite:///', '')
        g.db = sqlite3.connect(
            db_path,
            timeout=30.0,  # 增加超时时间
            check_same_thread=False
        )
        g.db.row_factory = sqlite3.Row
        
        # 启用WAL模式以提高并发性能
        g.db.execute('PRAGMA journal_mode=WAL')
        # 优化SQLite性能设置
        g.db.execute('PRAGMA synchronous=NORMAL')
        g.db.execute('PRAGMA cache_size=10000')
        g.db.execute('PRAGMA temp_store=MEMORY')
        g.db.execute('PRAGMA mmap_size=268435456')  # 256MB
        
    return g.db

@contextmanager
def get_db_connection():
    """获取数据库连接的上下文管理器"""
    db = get_db()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        pass  # 连接由Flask管理，不需要手动关闭

def close_db(e=None):
    """关闭数据库连接"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db(app):
    """初始化数据库"""
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql') as f:
            db.executescript(f.read().decode('utf8'))
    
    # 注册关闭数据库连接的回调
    app.teardown_appcontext(close_db)

def create_tables():
    """创建数据库表"""
    db = get_db()
    
    # 创建儿童档案表
    db.execute('''
        CREATE TABLE IF NOT EXISTS children (
            id TEXT PRIMARY KEY,
            parent_id TEXT NOT NULL,
            name TEXT NOT NULL,
            birth_date DATE NOT NULL,
            gender TEXT CHECK(gender IN ('male', 'female')),
            current_age_months INTEGER NOT NULL,
            age_group TEXT CHECK(age_group IN ('0-6', '6-12', '12-18')),
            special_conditions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建成长记录表
    db.execute('''
        CREATE TABLE IF NOT EXISTS growth_records (
            id TEXT PRIMARY KEY,
            child_id TEXT NOT NULL,
            record_type TEXT NOT NULL,
            content TEXT NOT NULL,
            advice_given TEXT,
            follow_up_needed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (child_id) REFERENCES children(id)
        )
    ''')
    
    # 创建进度跟踪表
    db.execute('''
        CREATE TABLE IF NOT EXISTS progress_tracking (
            id TEXT PRIMARY KEY,
            child_id TEXT NOT NULL,
            advice_id TEXT NOT NULL,
            advice_content TEXT,
            advice_type TEXT DEFAULT 'general',
            implementation_status TEXT CHECK(implementation_status IN ('not_started', 'in_progress', 'completed', 'abandoned')),
            effectiveness_rating INTEGER CHECK(effectiveness_rating BETWEEN 1 AND 5),
            parent_feedback TEXT,
            next_check_date DATE,
            start_date DATE,
            completion_date DATE,
            milestones TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (child_id) REFERENCES children(id)
        )
    ''')
    
    # 创建索引以提高查询性能
    db.execute('CREATE INDEX IF NOT EXISTS idx_children_parent_id ON children(parent_id)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_children_age_group ON children(age_group)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_children_birth_date ON children(birth_date)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_growth_records_child_id ON growth_records(child_id)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_growth_records_created_at ON growth_records(created_at)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_progress_tracking_child_id ON progress_tracking(child_id)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_progress_tracking_status ON progress_tracking(implementation_status)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_progress_tracking_created_at ON progress_tracking(created_at)')
    
    # 复合索引以优化常见查询
    db.execute('CREATE INDEX IF NOT EXISTS idx_children_parent_age ON children(parent_id, age_group)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_progress_child_status ON progress_tracking(child_id, implementation_status)')
    
    # 分析表以优化查询计划
    db.execute('ANALYZE')
    
    db.commit()

def optimize_database():
    """数据库优化操作"""
    db = get_db()
    
    # 清理和优化数据库
    db.execute('VACUUM')
    db.execute('ANALYZE')
    
    # 更新统计信息
    db.execute('PRAGMA optimize')
    
    db.commit()

def get_database_stats():
    """获取数据库统计信息"""
    db = get_db()
    
    stats = {}
    
    # 获取表大小信息
    tables = ['children', 'growth_records', 'progress_tracking']
    for table in tables:
        cursor = db.execute(f'SELECT COUNT(*) as count FROM {table}')
        stats[f'{table}_count'] = cursor.fetchone()['count']
    
    # 获取数据库文件大小
    cursor = db.execute('PRAGMA page_count')
    page_count = cursor.fetchone()[0]
    cursor = db.execute('PRAGMA page_size')
    page_size = cursor.fetchone()[0]
    stats['database_size_bytes'] = page_count * page_size
    
    return stats