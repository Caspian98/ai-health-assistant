import pandas as pd
import numpy as np
import pickle
import jieba
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
import os

class EnhancedIntentRecognizer:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.pipeline = None
        
    def preprocess_text(self, text):
        """增强的文本预处理"""
        # 转换为小写
        text = text.lower()
        # 移除特殊字符，保留中文、英文、数字
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', text)
        # 中文分词
        words = jieba.cut(text)
        # 过滤停用词（可以添加自定义停用词列表）
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        words = [word for word in words if word not in stop_words and len(word) > 1]
        return ' '.join(words)
    
    # 在train_model方法中修改数据文件路径
    def train_model(self, data_file='enhanced_training_data_v2.csv'):
        """训练增强的意图识别模型"""
        # 加载训练数据
        df = pd.read_csv(data_file)
        
        print(f"加载训练数据：{len(df)}条")
        
        # 预处理文本
        df['processed_text'] = df['text'].apply(self.preprocess_text)
        
        # 分割数据
        X_train, X_test, y_train, y_test = train_test_split(
            df['processed_text'], df['intent'], 
            test_size=0.2, random_state=42, stratify=df['intent']
        )
        
        # 创建管道，尝试不同的模型
        models = {
            'rf': RandomForestClassifier(n_estimators=100, random_state=42),
            'svm': SVC(probability=True, random_state=42),
        }
        
        best_score = 0
        best_model = None
        
        for name, model in models.items():
            # 创建管道
            pipeline = Pipeline([
                ('tfidf', TfidfVectorizer(
                    max_features=2000,
                    ngram_range=(1, 2),  # 使用1-gram和2-gram
                    min_df=1,
                    max_df=0.8
                )),
                ('classifier', model)
            ])
            
            # 交叉验证
            scores = cross_val_score(pipeline, X_train, y_train, cv=5)
            avg_score = scores.mean()
            
            print(f"{name} 交叉验证得分: {avg_score:.4f} (+/- {scores.std() * 2:.4f})")
            
            if avg_score > best_score:
                best_score = avg_score
                best_model = pipeline
        
        # 训练最佳模型
        best_model.fit(X_train, y_train)
        
        # 测试集评估
        y_pred = best_model.predict(X_test)
        print("\n测试集分类报告:")
        print(classification_report(y_test, y_pred))
        
        # 保存模型
        self.pipeline = best_model
        os.makedirs('models', exist_ok=True)
        with open('models/enhanced_intent_model.pkl', 'wb') as f:
            pickle.dump(best_model, f)
        
        print("\n增强模型训练完成并保存")
        return best_model
    
    def predict(self, text, threshold=0.6):
        """预测意图"""
        if self.pipeline is None:
            try:
                with open('models/enhanced_intent_model.pkl', 'rb') as f:
                    self.pipeline = pickle.load(f)
            except FileNotFoundError:
                return {'intent': 'unknown', 'confidence': 0.0}
        
        processed_text = self.preprocess_text(text)
        
        # 预测概率
        probabilities = self.pipeline.predict_proba([processed_text])[0]
        max_prob = max(probabilities)
        
        if max_prob >= threshold:
            intent_idx = list(probabilities).index(max_prob)
            intent = self.pipeline.classes_[intent_idx]
            return {
                'intent': intent,
                'confidence': float(max_prob)
            }
        else:
            return {
                'intent': 'unknown',
                'confidence': float(max_prob)
            }

if __name__ == "__main__":
    recognizer = EnhancedIntentRecognizer()
    recognizer.train_model()