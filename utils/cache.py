"""
缓存管理模块
用于缓存LLM响应，减少重复调用
"""
from typing import Any, Optional
from functools import wraps
import hashlib
import json
from datetime import datetime, timedelta
from loguru import logger


class CacheManager:
    """缓存管理器"""
    
    def __init__(self, ttl_seconds: int = 3600, max_size: int = 1000):
        """
        初始化缓存管理器
        
        Args:
            ttl_seconds: 缓存过期时间（秒），默认1小时
            max_size: 最大缓存条目数，默认1000
        """
        self.cache: dict[str, dict[str, Any]] = {}
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self.hits = 0
        self.misses = 0
    
    def _generate_key(self, *args, **kwargs) -> str:
        """生成缓存键"""
        # 将参数序列化为字符串
        key_data = {
            "args": args,
            "kwargs": kwargs
        }
        key_str = json.dumps(key_data, sort_keys=True, default=str)
        # 使用MD5生成固定长度的键
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值，如果不存在或已过期则返回None
        """
        if key not in self.cache:
            self.misses += 1
            return None
        
        entry = self.cache[key]
        expire_time = entry["expire_time"]
        
        if datetime.now() > expire_time:
            # 缓存已过期，删除
            del self.cache[key]
            self.misses += 1
            return None
        
        self.hits += 1
        return entry["value"]
    
    def set(self, key: str, value: Any) -> None:
        """
        设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
        """
        # 如果缓存已满，删除最旧的条目
        if len(self.cache) >= self.max_size:
            # 删除最旧的条目（简单策略：删除第一个）
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
        
        expire_time = datetime.now() + timedelta(seconds=self.ttl_seconds)
        self.cache[key] = {
            "value": value,
            "expire_time": expire_time,
            "created_at": datetime.now()
        }
    
    def clear(self) -> None:
        """清空缓存"""
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> dict:
        """获取缓存统计信息"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        
        return {
            "size": len(self.cache),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(hit_rate, 2),
            "max_size": self.max_size,
            "ttl_seconds": self.ttl_seconds
        }


# 全局缓存实例
_global_cache: Optional[CacheManager] = None


def get_cache() -> CacheManager:
    """获取全局缓存实例"""
    global _global_cache
    if _global_cache is None:
        _global_cache = CacheManager()
    return _global_cache


def cached(ttl_seconds: int = 3600):
    """
    缓存装饰器
    
    Args:
        ttl_seconds: 缓存过期时间（秒）
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            cache = get_cache()
            # 生成缓存键（排除self参数）
            cache_key = cache._generate_key(*args[1:], **kwargs)
            
            # 尝试从缓存获取
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                logger.debug(f"缓存命中: {func.__name__}")
                return cached_value
            
            # 执行函数
            result = await func(*args, **kwargs)
            
            # 存入缓存
            cache.set(cache_key, result)
            logger.debug(f"缓存已更新: {func.__name__}")
            
            return result
        
        return async_wrapper
    return decorator

