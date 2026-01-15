import sqlite3
import pandas as pd
from datetime import datetime, timedelta

def collect_user_feedback():
    """收集用户反馈数据用于模型改进"""
    conn = sqlite3.connect('database/health_assistant.db')
    
    # 创建反馈表
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS intent_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            predicted_intent TEXT,
            actual_intent TEXT,
            confidence REAL,
            feedback_type TEXT,  -- 'correct', 'incorrect', 'uncertain'
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 分析最近的意图识别结果
    recent_data = pd.read_sql_query(
        "SELECT * FROM message_intents WHERE created_at > ?",
        conn, params=[datetime.now() - timedelta(days=7)]
    )
    
    # 识别低置信度的预测
    low_confidence = recent_data[recent_data['confidence'] < 0.7]
    print(f"发现{len(low_confidence)}条低置信度预测，需要人工标注")
    
    conn.close()
    return low_confidence

def retrain_model_with_feedback():
    """使用反馈数据重新训练模型"""
    conn = sqlite3.connect('database/health_assistant.db')
    
    # 获取已标注的反馈数据
    feedback_data = pd.read_sql_query(
        "SELECT user_message, actual_intent FROM intent_feedback WHERE actual_intent IS NOT NULL",
        conn
    )
    
    if len(feedback_data) > 10:  # 有足够的反馈数据时重新训练
        # 合并原始训练数据和反馈数据
        original_data = pd.read_csv('enhanced_training_data.csv')
        combined_data = pd.concat([
            original_data[['text', 'intent']],
            feedback_data.rename(columns={'user_message': 'text', 'actual_intent': 'intent'})
        ])
        
        # 保存合并后的数据
        combined_data.to_csv('updated_training_data.csv', index=False)
        
        # 重新训练模型
        from enhanced_intent_model import EnhancedIntentRecognizer
        recognizer = EnhancedIntentRecognizer()
        recognizer.train_model('updated_training_data.csv')
        
        print("模型已使用反馈数据重新训练")
    
    conn.close()