"""
基础意图识别器模块
"""
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
import re
import json
from datetime import datetime


class IntentRecognizer(ABC):
    """基础意图识别器抽象类"""
    
    def __init__(self):
        self.intents = {}
        self.patterns = {}
        self.training_data = []
    
    @abstractmethod
    def recognize_intent(self, text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        识别文本中的意图
        
        Args:
            text: 输入文本
            context: 上下文信息
            
        Returns:
            dict: 意图识别结果
        """
        pass
    
    @abstractmethod
    def get_intent_name(self, intent_code: int) -> str:
        """
        根据意图编码获取意图名称
        
        Args:
            intent_code: 意图编码
            
        Returns:
            str: 意图名称
        """
        pass
    
    def preprocess_text(self, text: str) -> str:
        """
        预处理文本
        
        Args:
            text: 原始文本
            
        Returns:
            str: 预处理后的文本
        """
        # 转换为小写
        text = text.lower().strip()
        
        # 移除多余的空格
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留中文、英文、数字、基本标点）
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s，。！？、；：""''（）【】]+', '', text)
        
        # 移除多余的感叹号和问号
        text = re.sub(r'[！]{2,}', '', text)
        text = re.sub(r'[？]{2,}', '？', text)
        
        return text
    
    def extract_keywords(self, text: str) -> List[str]:
        """
        提取关键词
        
        Args:
            text: 输入文本
            
        Returns:
            list: 关键词列表
        """
        # 简单的关键词提取，基于常见的分隔符
        keywords = []
        
        # 按标点符号分割
        segments = re.split(r'[，。！？、；：\s]+', text)
        
        for segment in segments:
            if len(segment) > 1:  # 过滤单字符
                keywords.append(segment.strip())
        
        return [kw for kw in keywords if kw]
    
    def calculate_confidence(self, matches: List[str], total_patterns: int) -> float:
        """
        计算置信度
        
        Args:
            matches: 匹配的模式列表
            total_patterns: 总模式数
            
        Returns:
            float: 置信度 (0-1)
        """
        if total_patterns == 0:
            return 0.0
        
        return min(len(matches) / total_patterns, 1.0)
    
    def add_training_data(self, text: str, intent_code: int, metadata: Optional[Dict] = None):
        """
        添加训练数据
        
        Args:
            text: 训练文本
            intent_code: 意图编码
            metadata: 元数据
        """
        training_item = {
            'text': text,
            'intent_code': intent_code,
            'metadata': metadata or {},
            'created_at': datetime.now().isoformat()
        }
        self.training_data.append(training_item)
    
    def save_training_data(self, filepath: str):
        """
        保存训练数据到文件
        
        Args:
            filepath: 文件路径
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.training_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存训练数据失败: {e}")
    
    def load_training_data(self, filepath: str):
        """
        从文件加载训练数据
        
        Args:
            filepath: 文件路径
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.training_data = json.load(f)
        except Exception as e:
            print(f"加载训练数据失败: {e}")
            self.training_data = []