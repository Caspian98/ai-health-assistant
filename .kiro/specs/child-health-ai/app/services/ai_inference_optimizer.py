"""
AI推理优化器

优化AI模型推理性能，包括请求批处理、结果缓存等
"""

import time
import asyncio
import threading
from typing import Dict, List, Optional, Any, Callable
from queue import Queue, Empty
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, Future
import json
import hashlib
from .cache_manager import cached, cache_manager


@dataclass
class InferenceRequest:
    """推理请求数据结构"""
    request_id: str
    prompt: str
    context: Dict[str, Any]
    callback: Optional[Callable] = None
    priority: int = 0  # 优先级，数字越大优先级越高
    created_at: float = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = time.time()


@dataclass
class InferenceResult:
    """推理结果数据结构"""
    request_id: str
    result: Any
    processing_time: float
    cached: bool = False
    error: Optional[str] = None


class AIInferenceOptimizer:
    """AI推理优化器"""
    
    def __init__(self, max_workers: int = 4, batch_size: int = 5, batch_timeout: float = 0.1):
        """初始化推理优化器
        
        Args:
            max_workers: 最大工作线程数
            batch_size: 批处理大小
            batch_timeout: 批处理超时时间（秒）
        """
        self.max_workers = max_workers
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout
        
        # 请求队列
        self.request_queue = Queue()
        self.result_cache = {}
        
        # 线程池
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # 批处理相关
        self.batch_processor_running = False
        self.batch_thread = None
        
        # 统计信息
        self.stats = {
            'total_requests': 0,
            'cache_hits': 0,
            'batch_processed': 0,
            'average_response_time': 0.0,
            'total_processing_time': 0.0
        }
        
        self.lock = threading.RLock()
    
    def start_batch_processor(self):
        """启动批处理器"""
        if not self.batch_processor_running:
            self.batch_processor_running = True
            self.batch_thread = threading.Thread(target=self._batch_processor_worker, daemon=True)
            self.batch_thread.start()
    
    def stop_batch_processor(self):
        """停止批处理器"""
        self.batch_processor_running = False
        if self.batch_thread:
            self.batch_thread.join(timeout=5.0)
    
    def submit_inference_request(self, prompt: str, context: Dict[str, Any], 
                               priority: int = 0) -> Future[InferenceResult]:
        """提交推理请求
        
        Args:
            prompt: 提示词
            context: 上下文信息
            priority: 优先级
            
        Returns:
            Future对象，可以获取推理结果
        """
        request_id = self._generate_request_id(prompt, context)
        
        # 检查缓存
        cached_result = self._get_cached_result(request_id)
        if cached_result:
            future = Future()
            future.set_result(InferenceResult(
                request_id=request_id,
                result=cached_result,
                processing_time=0.0,
                cached=True
            ))
            
            with self.lock:
                self.stats['cache_hits'] += 1
                self.stats['total_requests'] += 1
            
            return future
        
        # 创建推理请求
        request = InferenceRequest(
            request_id=request_id,
            prompt=prompt,
            context=context,
            priority=priority
        )
        
        # 提交到线程池
        future = self.executor.submit(self._process_single_request, request)
        
        with self.lock:
            self.stats['total_requests'] += 1
        
        return future
    
    def _process_single_request(self, request: InferenceRequest) -> InferenceResult:
        """处理单个推理请求
        
        Args:
            request: 推理请求
            
        Returns:
            推理结果
        """
        start_time = time.time()
        
        try:
            # 模拟AI推理过程
            result = self._perform_inference(request.prompt, request.context)
            
            processing_time = time.time() - start_time
            
            # 缓存结果
            self._cache_result(request.request_id, result)
            
            # 更新统计信息
            with self.lock:
                self.stats['total_processing_time'] += processing_time
                self.stats['average_response_time'] = (
                    self.stats['total_processing_time'] / 
                    max(1, self.stats['total_requests'] - self.stats['cache_hits'])
                )
            
            return InferenceResult(
                request_id=request.request_id,
                result=result,
                processing_time=processing_time,
                cached=False
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            return InferenceResult(
                request_id=request.request_id,
                result=None,
                processing_time=processing_time,
                error=str(e)
            )
    
    def _batch_processor_worker(self):
        """批处理工作线程"""
        while self.batch_processor_running:
            batch = []
            batch_start_time = time.time()
            
            # 收集批处理请求
            while (len(batch) < self.batch_size and 
                   time.time() - batch_start_time < self.batch_timeout):
                try:
                    request = self.request_queue.get(timeout=0.01)
                    batch.append(request)
                except Empty:
                    continue
            
            if batch:
                self._process_batch(batch)
    
    def _process_batch(self, batch: List[InferenceRequest]):
        """处理批量请求
        
        Args:
            batch: 请求批次
        """
        start_time = time.time()
        
        try:
            # 批量推理（这里可以实现真正的批量处理逻辑）
            results = []
            for request in batch:
                result = self._perform_inference(request.prompt, request.context)
                results.append(result)
                
                # 缓存结果
                self._cache_result(request.request_id, result)
            
            processing_time = time.time() - start_time
            
            with self.lock:
                self.stats['batch_processed'] += 1
                self.stats['total_processing_time'] += processing_time
            
        except Exception as e:
            print(f"Batch processing error: {e}")
    
    def _perform_inference(self, prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行AI推理
        
        Args:
            prompt: 提示词
            context: 上下文
            
        Returns:
            推理结果
        """
        try:
            # 调用实际的AI模型
            from .ai_client import get_ai_client
            
            ai_client = get_ai_client()
            result = ai_client.generate_response(prompt, context)
            
            # 添加上下文信息到结果中
            result['context_used'] = context
            
            return result
            
        except Exception as e:
            # 如果AI调用失败，返回错误信息
            return {
                'response': f"抱歉，AI服务暂时不可用。错误信息：{str(e)}",
                'confidence': 0.0,
                'context_used': context,
                'generated_at': time.time(),
                'error': str(e)
            }
    
    def _generate_request_id(self, prompt: str, context: Dict[str, Any]) -> str:
        """生成请求ID
        
        Args:
            prompt: 提示词
            context: 上下文
            
        Returns:
            请求ID
        """
        content = {
            'prompt': prompt,
            'context': context
        }
        content_str = json.dumps(content, sort_keys=True, default=str)
        return hashlib.md5(content_str.encode('utf-8')).hexdigest()
    
    @cached(ttl=1800, key_prefix="ai_inference")
    def _get_cached_result(self, request_id: str) -> Optional[Any]:
        """获取缓存的推理结果
        
        Args:
            request_id: 请求ID
            
        Returns:
            缓存的结果，如果不存在则返回None
        """
        return cache_manager.get(f"ai_inference:{request_id}")
    
    def _cache_result(self, request_id: str, result: Any):
        """缓存推理结果
        
        Args:
            request_id: 请求ID
            result: 推理结果
        """
        cache_manager.set(f"ai_inference:{request_id}", result, 1800)  # 30分钟缓存
    
    def get_stats(self) -> Dict[str, Any]:
        """获取优化器统计信息
        
        Returns:
            统计信息字典
        """
        with self.lock:
            cache_hit_rate = (
                self.stats['cache_hits'] / max(1, self.stats['total_requests'])
            )
            
            return {
                **self.stats,
                'cache_hit_rate': cache_hit_rate,
                'active_workers': self.max_workers,
                'queue_size': self.request_queue.qsize()
            }
    
    def clear_cache(self):
        """清空推理缓存"""
        # 清空相关缓存
        keys_to_delete = []
        for key in cache_manager.cache.keys():
            if key.startswith('ai_inference:'):
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            cache_manager.delete(key)
    
    def shutdown(self):
        """关闭优化器"""
        self.stop_batch_processor()
        self.executor.shutdown(wait=True)


class PromptOptimizer:
    """提示词优化器"""
    
    def __init__(self):
        self.prompt_templates = self._load_prompt_templates()
        self.optimization_rules = self._load_optimization_rules()
    
    def optimize_prompt(self, base_prompt: str, context: Dict[str, Any]) -> str:
        """优化提示词
        
        Args:
            base_prompt: 基础提示词
            context: 上下文信息
            
        Returns:
            优化后的提示词
        """
        optimized_prompt = base_prompt
        
        # 应用优化规则
        for rule in self.optimization_rules:
            optimized_prompt = rule(optimized_prompt, context)
        
        return optimized_prompt
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """加载提示词模板"""
        return {
            'child_health_advice': """
基于以下儿童信息和问题，提供专业的健康建议：

儿童信息：
- 年龄段：{age_group}
- 发展阶段：{development_stage}
- 特殊情况：{special_conditions}

问题：{question}

请提供：
1. 针对性的建议
2. 具体的实施步骤
3. 注意事项
4. 何时寻求专业帮助

回答应该专业、实用、易于理解。
""",
            'emergency_response': """
紧急情况处理指导：

情况描述：{situation}
儿童年龄：{age}

请立即提供：
1. 紧急处理步骤
2. 何时拨打急救电话
3. 等待专业帮助时的注意事项

这是紧急情况，请优先考虑安全。
"""
        }
    
    def _load_optimization_rules(self) -> List[Callable]:
        """加载优化规则"""
        def add_context_info(prompt: str, context: Dict[str, Any]) -> str:
            """添加上下文信息"""
            if 'child_age_months' in context:
                age_months = context['child_age_months']
                age_info = f"\n注意：儿童当前{age_months}个月大。"
                prompt += age_info
            return prompt
        
        def add_safety_reminder(prompt: str, context: Dict[str, Any]) -> str:
            """添加安全提醒"""
            safety_reminder = "\n\n重要提醒：本建议仅供参考，如有疑虑请咨询专业医疗人员。"
            return prompt + safety_reminder
        
        def optimize_length(prompt: str, context: Dict[str, Any]) -> str:
            """优化提示词长度"""
            # 如果提示词过长，进行适当压缩
            if len(prompt) > 2000:
                # 简单的压缩逻辑
                lines = prompt.split('\n')
                important_lines = [line for line in lines if line.strip() and not line.startswith('#')]
                return '\n'.join(important_lines[:20])  # 保留前20行重要内容
            return prompt
        
        return [add_context_info, add_safety_reminder, optimize_length]


# 全局AI推理优化器实例
ai_optimizer = AIInferenceOptimizer()

# 全局提示词优化器实例
prompt_optimizer = PromptOptimizer()


def initialize_ai_optimizer():
    """初始化AI优化器"""
    ai_optimizer.start_batch_processor()


def shutdown_ai_optimizer():
    """关闭AI优化器"""
    ai_optimizer.shutdown()


@cached(ttl=3600, key_prefix="optimized_advice")
def get_optimized_advice(prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """获取优化的建议（带缓存）
    
    Args:
        prompt: 提示词
        context: 上下文
        
    Returns:
        优化的建议结果
    """
    # 优化提示词
    optimized_prompt = prompt_optimizer.optimize_prompt(prompt, context)
    
    # 提交推理请求
    future = ai_optimizer.submit_inference_request(optimized_prompt, context)
    result = future.result(timeout=30.0)  # 30秒超时
    
    if result.error:
        raise Exception(f"AI inference error: {result.error}")
    
    return result.result