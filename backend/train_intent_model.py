import pandas as pd
import numpy as np
import pickle
import jieba
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import os

# 创建模型目录
os.makedirs('models', exist_ok=True)

# 从CSV文件加载训练数据
try:
    df = pd.read_csv('training_data.csv')
    print(f"已加载训练数据，共{len(df)}条记录")
    print(f"意图分布:\n{df['intent'].value_counts()}")
except FileNotFoundError:
    print("未找到training_data.csv文件，请先运行create_training_data.py创建训练数据")
    exit(1)

# 文本预处理函数
def preprocess_text(text):
    text = re.sub(r'[^\w\s]', '', text)  # 移除标点符号
    words = jieba.cut(text)  # 中文分词
    return ' '.join(words)

# 预处理文本
df['processed_text'] = df['text'].apply(preprocess_text)

# 分割训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    df['processed_text'], df['intent'], test_size=0.2, random_state=42
)

# 特征提取
vectorizer = TfidfVectorizer(max_features=1000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# 训练模型
model = MultinomialNB()
model.fit(X_train_vec, y_train)

# 评估模型
y_pred = model.predict(X_test_vec)
print(classification_report(y_test, y_pred))

# 保存模型和向量化器
with open('models/intent_model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('models/intent_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("模型训练完成并保存")
# 保存为CSV
df.to_csv('training_data.csv', index=False)

# 从CSV加载
df = pd.read_csv('training_data.csv')