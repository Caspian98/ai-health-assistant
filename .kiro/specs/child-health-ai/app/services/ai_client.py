"""
AI客户端 - 统一的AI API调用接口

支持多种AI服务提供商：OpenAI, Anthropic, 本地模型等
"""

import os
import time
import json
import requests
from typing import Dict, List, Optional, Any
from flask import current_app
import logging

logger = logging.getLogger(__name__)


class AIClientError(Exception):
    """AI客户端异常"""
    pass


class BaseAIClient:
    """AI客户端基类"""
    
    def __init__(self, endpoint: str, api_key: str, timeout: int = 30, max_retries: int = 3):
        self.endpoint = endpoint
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
    
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """生成AI响应 - 子类需要实现"""
        raise NotImplementedError("Subclasses must implement generate_response")


class OpenAIClient(BaseAIClient):
    """OpenAI API客户端"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", **kwargs):
        super().__init__(
            endpoint="https://api.openai.com/v1/chat/completions",
            api_key=api_key,
            **kwargs
        )
        self.model = model
    
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """调用OpenAI API生成响应"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 构建消息
        messages = [
            {"role": "system", "content": "你是一个专业的儿童健康成长AI助手，为家长提供科学、安全的育儿建议。"},
            {"role": "user", "content": prompt}
        ]
        
        # 如果有上下文信息，添加到系统消息中
        if context:
            system_context = self._build_context_message(context)
            messages[0]["content"] += f"\n\n上下文信息：{system_context}"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 1000,
            "temperature": 0.7,
            "top_p": 0.9
        }
        
        return self._make_request(payload, headers)
    
    def _build_context_message(self, context: Dict[str, Any]) -> str:
        """构建上下文消息"""
        context_parts = []
        
        if context.get('age_group'):
            context_parts.append(f"儿童年龄段：{context['age_group']}")
        
        if context.get('age_months'):
            context_parts.append(f"具体月龄：{context['age_months']}个月")
        
        if context.get('gender'):
            context_parts.append(f"性别：{context['gender']}")
        
        if context.get('special_conditions'):
            context_parts.append(f"特殊情况：{context['special_conditions']}")
        
        return "；".join(context_parts)
    
    def _make_request(self, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """发送API请求"""
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.endpoint,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return {
                        'response': result['choices'][0]['message']['content'],
                        'confidence': 0.9,  # OpenAI不提供置信度，使用固定值
                        'model': self.model,
                        'usage': result.get('usage', {}),
                        'generated_at': time.time()
                    }
                else:
                    logger.warning(f"OpenAI API request failed: {response.status_code} - {response.text}")
                    if attempt == self.max_retries - 1:
                        raise AIClientError(f"OpenAI API error: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"OpenAI API request exception (attempt {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    raise AIClientError(f"OpenAI API connection error: {e}")
                
                time.sleep(2 ** attempt)  # 指数退避
        
        raise AIClientError("Max retries exceeded")


class AnthropicClient(BaseAIClient):
    """Anthropic Claude API客户端"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229", **kwargs):
        super().__init__(
            endpoint="https://api.anthropic.com/v1/messages",
            api_key=api_key,
            **kwargs
        )
        self.model = model
    
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """调用Anthropic API生成响应"""
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        # 构建系统提示
        system_prompt = "你是一个专业的儿童健康成长AI助手，为家长提供科学、安全的育儿建议。"
        
        if context:
            system_prompt += f"\n\n上下文信息：{self._build_context_message(context)}"
        
        payload = {
            "model": self.model,
            "max_tokens": 1000,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        return self._make_request(payload, headers)
    
    def _build_context_message(self, context: Dict[str, Any]) -> str:
        """构建上下文消息"""
        context_parts = []
        
        if context.get('age_group'):
            context_parts.append(f"儿童年龄段：{context['age_group']}")
        
        if context.get('age_months'):
            context_parts.append(f"具体月龄：{context['age_months']}个月")
        
        if context.get('gender'):
            context_parts.append(f"性别：{context['gender']}")
        
        if context.get('special_conditions'):
            context_parts.append(f"特殊情况：{context['special_conditions']}")
        
        return "；".join(context_parts)
    
    def _make_request(self, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """发送API请求"""
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.endpoint,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return {
                        'response': result['content'][0]['text'],
                        'confidence': 0.9,  # Anthropic不提供置信度，使用固定值
                        'model': self.model,
                        'usage': result.get('usage', {}),
                        'generated_at': time.time()
                    }
                else:
                    logger.warning(f"Anthropic API request failed: {response.status_code} - {response.text}")
                    if attempt == self.max_retries - 1:
                        raise AIClientError(f"Anthropic API error: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Anthropic API request exception (attempt {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    raise AIClientError(f"Anthropic API connection error: {e}")
                
                time.sleep(2 ** attempt)  # 指数退避
        
        raise AIClientError("Max retries exceeded")


class LocalModelClient(BaseAIClient):
    """本地模型客户端（如Ollama, vLLM等）"""
    
    def __init__(self, endpoint: str, model: str = "llama2", **kwargs):
        super().__init__(
            endpoint=endpoint,
            api_key="",  # 本地模型通常不需要API密钥
            **kwargs
        )
        self.model = model
    
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """调用本地模型API生成响应"""
        headers = {
            "Content-Type": "application/json"
        }
        
        # 构建完整提示
        full_prompt = "你是一个专业的儿童健康成长AI助手，为家长提供科学、安全的育儿建议。\n\n"
        
        if context:
            full_prompt += f"上下文信息：{self._build_context_message(context)}\n\n"
        
        full_prompt += f"用户问题：{prompt}\n\n请提供专业、安全的建议："
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "max_tokens": 1000,
            "temperature": 0.7,
            "stop": ["用户问题：", "Human:", "Assistant:"]
        }
        
        return self._make_request(payload, headers)
    
    def _build_context_message(self, context: Dict[str, Any]) -> str:
        """构建上下文消息"""
        context_parts = []
        
        if context.get('age_group'):
            context_parts.append(f"儿童年龄段：{context['age_group']}")
        
        if context.get('age_months'):
            context_parts.append(f"具体月龄：{context['age_months']}个月")
        
        if context.get('gender'):
            context_parts.append(f"性别：{context['gender']}")
        
        if context.get('special_conditions'):
            context_parts.append(f"特殊情况：{context['special_conditions']}")
        
        return "；".join(context_parts)
    
    def _make_request(self, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """发送API请求"""
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.endpoint,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # 不同本地模型的响应格式可能不同，这里处理常见格式
                    response_text = ""
                    if 'response' in result:
                        response_text = result['response']
                    elif 'choices' in result and result['choices']:
                        response_text = result['choices'][0].get('text', '')
                    elif 'text' in result:
                        response_text = result['text']
                    
                    return {
                        'response': response_text,
                        'confidence': 0.8,  # 本地模型使用固定置信度
                        'model': self.model,
                        'generated_at': time.time()
                    }
                else:
                    logger.warning(f"Local model API request failed: {response.status_code} - {response.text}")
                    if attempt == self.max_retries - 1:
                        raise AIClientError(f"Local model API error: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Local model API request exception (attempt {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    raise AIClientError(f"Local model API connection error: {e}")
                
                time.sleep(2 ** attempt)  # 指数退避
        
        raise AIClientError("Max retries exceeded")


class AIClientFactory:
    """AI客户端工厂类"""
    
    @staticmethod
    def create_client(provider: str = None, **kwargs) -> BaseAIClient:
        """创建AI客户端实例
        
        Args:
            provider: AI服务提供商 ('openai', 'anthropic', 'local')
            **kwargs: 其他配置参数
            
        Returns:
            AI客户端实例
        """
        # 从配置中获取参数
        endpoint = kwargs.get('endpoint') or current_app.config.get('AI_MODEL_ENDPOINT')
        api_key = kwargs.get('api_key') or current_app.config.get('AI_MODEL_API_KEY')
        timeout = kwargs.get('timeout') or current_app.config.get('AI_MODEL_TIMEOUT', 30)
        max_retries = kwargs.get('max_retries') or current_app.config.get('AI_MODEL_MAX_RETRIES', 3)
        
        # 如果没有指定provider，根据endpoint自动判断
        if not provider:
            if 'openai.com' in endpoint:
                provider = 'openai'
            elif 'anthropic.com' in endpoint:
                provider = 'anthropic'
            else:
                provider = 'local'
        
        if provider == 'openai':
            model = kwargs.get('model', 'gpt-3.5-turbo')
            return OpenAIClient(
                api_key=api_key,
                model=model,
                timeout=timeout,
                max_retries=max_retries
            )
        elif provider == 'anthropic':
            model = kwargs.get('model', 'claude-3-sonnet-20240229')
            return AnthropicClient(
                api_key=api_key,
                model=model,
                timeout=timeout,
                max_retries=max_retries
            )
        elif provider == 'local':
            model = kwargs.get('model', 'llama2')
            return LocalModelClient(
                endpoint=endpoint,
                model=model,
                timeout=timeout,
                max_retries=max_retries
            )
        else:
            raise ValueError(f"Unsupported AI provider: {provider}")


# 全局AI客户端实例
_ai_client = None

def get_ai_client() -> BaseAIClient:
    """获取AI客户端实例（单例模式）"""
    global _ai_client
    if _ai_client is None:
        _ai_client = AIClientFactory.create_client()
    return _ai_client

def set_ai_client(client: BaseAIClient):
    """设置AI客户端实例"""
    global _ai_client
    _ai_client = client