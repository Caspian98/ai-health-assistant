"""
缓存管理器

提供内存缓存功能以提高系统性能
"""

import time
import threading
from typing import Any, Dict, Optional, Callable
from functools import wraps
import json
import hashlib


class CacheManager:
    """内存缓存管理器"""
    
    def __init__(self, default_ttl: int = 3600):
        """初始化缓存管理器
        
        Args:
            default_ttl: 默认缓存时间（秒）
        """
        self.cache = {}
        self.default_ttl = default_ttl
        self.lock = threading.RLock()
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值，如果不存在或已过期则返回None
        """
        with self.lock:
            if key in self.cache:
                value, expiry = self.cache[key]
                if expiry > time.time():
                    self.stats['hits'] += 1
                    return value
                else:
                    # 缓存已过期，删除
                    del self.cache[key]
            
            self.stats['misses'] += 1
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 生存时间（秒），如果为None则使用默认值
        """
        if ttl is None:
            ttl = self.default_ttl
        
        expiry = time.time() + ttl
        
        with self.lock:
            self.cache[key] = (value, expiry)
            self.stats['sets'] += 1
    
    def delete(self, key: str) -> bool:
        """删除缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            是否成功删除
        """
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                self.stats['deletes'] += 1
                return True
            return False
    
    def clear(self) -> None:
        """清空所有缓存"""
        with self.lock:
            self.cache.clear()
            self.stats = {
                'hits': 0,
                'misses': 0,
                'sets': 0,
                'deletes': 0
            }
    
    def cleanup_expired(self) -> int:
        """清理过期缓存
        
        Returns:
            清理的缓存项数量
        """
        current_time = time.time()
        expired_keys = []
        
        with self.lock:
            for key, (value, expiry) in self.cache.items():
                if expiry <= current_time:
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self.cache[key]
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息
        
        Returns:
            统计信息字典
        """
        with self.lock:
            total_requests = self.stats['hits'] + self.stats['misses']
            hit_rate = self.stats['hits'] / total_requests if total_requests > 0 else 0
            
            return {
                'cache_size': len(self.cache),
                'hit_rate': hit_rate,
                'total_requests': total_requests,
                **self.stats
            }
    
    def get_memory_usage(self) -> Dict[str, int]:
        """获取内存使用情况（估算）
        
        Returns:
            内存使用信息
        """
        with self.lock:
            # 简单估算内存使用
            total_size = 0
            for key, (value, expiry) in self.cache.items():
                # 估算键和值的大小
                key_size = len(str(key).encode('utf-8'))
                try:
                    value_size = len(json.dumps(value, default=str).encode('utf-8'))
                except:
                    value_size = len(str(value).encode('utf-8'))
                total_size += key_size + value_size + 16  # 额外开销
            
            return {
                'total_bytes': total_size,
                'total_mb': total_size / (1024 * 1024),
                'item_count': len(self.cache)
            }


# 全局缓存实例
cache_manager = CacheManager(default_ttl=3600)  # 1小时默认TTL


def cached(ttl: Optional[int] = None, key_prefix: str = ""):
    """缓存装饰器
    
    Args:
        ttl: 缓存时间（秒）
        key_prefix: 缓存键前缀
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = _generate_cache_key(func.__name__, args, kwargs, key_prefix)
            
            # 尝试从缓存获取
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator


def _generate_cache_key(func_name: str, args: tuple, kwargs: dict, prefix: str = "") -> str:
    """生成缓存键
    
    Args:
        func_name: 函数名
        args: 位置参数
        kwargs: 关键字参数
        prefix: 前缀
        
    Returns:
        缓存键字符串
    """
    # 创建参数的哈希值
    key_data = {
        'func': func_name,
        'args': args,
        'kwargs': sorted(kwargs.items())
    }
    
    key_str = json.dumps(key_data, sort_keys=True, default=str)
    key_hash = hashlib.md5(key_str.encode('utf-8')).hexdigest()
    
    if prefix:
        return f"{prefix}:{key_hash}"
    else:
        return key_hash


class KnowledgeBaseCache:
    """知识库专用缓存"""
    
    def __init__(self):
        self.cache_manager = CacheManager(default_ttl=7200)  # 2小时TTL
    
    @cached(ttl=7200, key_prefix="kb")
    def get_age_specific_guidance(self, age_group: str, topic: str) -> Optional[Dict[str, Any]]:
        """缓存版本的年龄段特定指导获取"""
        # 这个方法会被知识库类调用
        return None
    
    @cached(ttl=7200, key_prefix="kb")
    def get_development_milestones(self, age_group: str) -> Optional[Dict[str, Any]]:
        """缓存版本的发展里程碑获取"""
        return None
    
    @cached(ttl=7200, key_prefix="kb")
    def get_common_concerns(self, age_group: str) -> list:
        """缓存版本的常见关注点获取"""
        return []
    
    @cached(ttl=3600, key_prefix="kb_search")
    def search_knowledge(self, age_group: str, keywords: list) -> list:
        """缓存版本的知识搜索"""
        return []
    
    def invalidate_age_group_cache(self, age_group: str) -> None:
        """使特定年龄段的缓存失效"""
        # 这里可以实现更精细的缓存失效逻辑
        # 目前简单地清空所有缓存
        self.cache_manager.clear()
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取知识库缓存统计"""
        return self.cache_manager.get_stats()


# 全局知识库缓存实例
knowledge_cache = KnowledgeBaseCache()


def warm_up_cache():
    """预热缓存 - 预加载常用数据"""
    from .age_group_knowledge_base import AgeGroupKnowledgeBase
    
    kb = AgeGroupKnowledgeBase()
    age_groups = ['0-6', '6-12', '12-18']
    
    # 预加载所有年龄段的基础知识
    for age_group in age_groups:
        # 预加载发展里程碑
        milestones = kb.get_development_milestones(age_group)
        if milestones:
            cache_manager.set(f"kb:milestones:{age_group}", milestones, 7200)
        
        # 预加载常见关注点
        concerns = kb.get_common_concerns(age_group)
        cache_manager.set(f"kb:concerns:{age_group}", concerns, 7200)
        
        # 预加载所有主题
        topics = kb.get_all_topics(age_group)
        for topic in topics:
            guidance = kb.get_age_specific_guidance(age_group, topic)
            if guidance:
                cache_manager.set(f"kb:guidance:{age_group}:{topic}", guidance, 7200)


def schedule_cache_cleanup():
    """定期清理过期缓存"""
    import threading
    import time
    
    def cleanup_worker():
        while True:
            time.sleep(300)  # 每5分钟清理一次
            expired_count = cache_manager.cleanup_expired()
            if expired_count > 0:
                print(f"Cleaned up {expired_count} expired cache entries")
    
    cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
    cleanup_thread.start()