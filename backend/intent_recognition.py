import pickle
import jieba
import re
import os

class IntentRecognizer:
    def __init__(self, model_path='models/intent_model.pkl', vectorizer_path='models/intent_vectorizer.pkl'):
        # 检查模型文件是否存在
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise FileNotFoundError(f"模型文件不存在，请先运行train_intent_model.py训练模型")
            
        # 加载模型和向量化器
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
            
        with open(vectorizer_path, 'rb') as f:
            self.vectorizer = pickle.load(f)
    
    def preprocess_text(self, text):
        """预处理输入文本"""
        text = re.sub(r'[^\w\s]', '', text)  # 移除标点符号
        words = jieba.cut(text)  # 中文分词
        return ' '.join(words)
    
    def predict(self, text):
        """预测文本的意图"""
        # 预处理文本
        processed_text = self.preprocess_text(text)
        
        # 向量化
        text_vec = self.vectorizer.transform([processed_text])
        
        # 预测
        intent = self.model.predict(text_vec)[0]
        
        # 获取预测概率
        proba = self.model.predict_proba(text_vec)[0]
        confidence = max(proba)
        
        return {
            'intent': intent,
            'confidence': float(confidence)
        }