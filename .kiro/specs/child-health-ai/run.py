"""
儿童健康成长AI助手应用启动文件
"""
from app import create_app
from app.database import create_tables

app = create_app()

if __name__ == '__main__':
    # 开发环境下直接创建表
    with app.app_context():
        create_tables()
    
    app.run(debug=True, host='0.0.0.0', port=5000)