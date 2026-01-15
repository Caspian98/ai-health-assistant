import sqlite3
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def init_database():
    """初始化数据库"""
    # 确保database目录存在
    os.makedirs('../database', exist_ok=True)
    
    # 连接数据库
    db_path = '../database/health_assistant.db'
    conn = sqlite3.connect(db_path)
    
    try:
        # 读取SQL文件
        with open('schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # 执行SQL脚本
        conn.executescript(sql_script)
        conn.commit()
        
        print("✅ 数据库初始化成功！")
        print(f"📍 数据库位置: {os.path.abspath(db_path)}")
        
        # 验证表是否创建成功
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("\n📋 已创建的表:")
        for table in tables:
            print(f"  - {table[0]}")
            
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    init_database()