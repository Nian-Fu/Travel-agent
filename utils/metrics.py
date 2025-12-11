"""
性能指标收集模块
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict
from loguru import logger
import time
from functools import wraps


class MetricsCollector:
    """性能指标收集器"""
    
    def __init__(self):
        """初始化指标收集器"""
        self.metrics: Dict[str, list] = defaultdict(list)
        self.counters: Dict[str, int] = defaultdict(int)
        self.start_times: Dict[str, float] = {}
    
    def record_timing(self, metric_name: str, duration: float, tags: Optional[Dict[str, str]] = None):
        """
        记录耗时指标
        
        Args:
            metric_name: 指标名称
            duration: 耗时（秒）
            tags: 标签
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "duration": duration,
            "tags": tags or {}
        }
        self.metrics[metric_name].append(entry)
        
        # 只保留最近1000条记录
        if len(self.metrics[metric_name]) > 1000:
            self.metrics[metric_name] = self.metrics[metric_name][-1000:]
    
    def increment_counter(self, counter_name: str, value: int = 1, tags: Optional[Dict[str, str]] = None):
        """
        增加计数器
        
        Args:
            counter_name: 计数器名称
            value: 增加值
            tags: 标签
        """
        self.counters[counter_name] += value
    
    def start_timer(self, timer_name: str) -> None:
        """
        开始计时
        
        Args:
            timer_name: 计时器名称
        """
        self.start_times[timer_name] = time.time()
    
    def stop_timer(self, timer_name: str, tags: Optional[Dict[str, str]] = None) -> Optional[float]:
        """
        停止计时并记录
        
        Args:
            timer_name: 计时器名称
            tags: 标签
            
        Returns:
            耗时（秒），如果计时器不存在则返回None
        """
        if timer_name not in self.start_times:
            logger.warning(f"计时器不存在: {timer_name}")
            return None
        
        start_time = self.start_times.pop(timer_name)
        duration = time.time() - start_time
        
        self.record_timing(timer_name, duration, tags)
        return duration
    
    def get_stats(self, metric_name: str) -> Dict[str, Any]:
        """
        获取指标统计信息
        
        Args:
            metric_name: 指标名称
            
        Returns:
            统计信息
        """
        if metric_name not in self.metrics or not self.metrics[metric_name]:
            return {
                "count": 0,
                "avg": 0,
                "min": 0,
                "max": 0,
                "p50": 0,
                "p95": 0,
                "p99": 0
            }
        
        durations = [entry["duration"] for entry in self.metrics[metric_name]]
        durations.sort()
        
        count = len(durations)
        avg = sum(durations) / count if count > 0 else 0
        min_duration = durations[0] if durations else 0
        max_duration = durations[-1] if durations else 0
        
        p50_idx = int(count * 0.5)
        p95_idx = int(count * 0.95)
        p99_idx = int(count * 0.99)
        
        return {
            "count": count,
            "avg": round(avg, 4),
            "min": round(min_duration, 4),
            "max": round(max_duration, 4),
            "p50": round(durations[p50_idx] if p50_idx < count else 0, 4),
            "p95": round(durations[p95_idx] if p95_idx < count else 0, 4),
            "p99": round(durations[p99_idx] if p99_idx < count else 0, 4)
        }
    
    def get_all_stats(self) -> Dict[str, Any]:
        """获取所有指标统计信息"""
        stats = {
            "timings": {},
            "counters": dict(self.counters)
        }
        
        for metric_name in self.metrics:
            stats["timings"][metric_name] = self.get_stats(metric_name)
        
        return stats
    
    def reset(self) -> None:
        """重置所有指标"""
        self.metrics.clear()
        self.counters.clear()
        self.start_times.clear()


# 全局指标收集器实例
_global_metrics: Optional[MetricsCollector] = None


def get_metrics() -> MetricsCollector:
    """获取全局指标收集器实例"""
    global _global_metrics
    if _global_metrics is None:
        _global_metrics = MetricsCollector()
    return _global_metrics


def timed(metric_name: Optional[str] = None):
    """
    计时装饰器
    
    Args:
        metric_name: 指标名称，如果为None则使用函数名
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            metrics = get_metrics()
            name = metric_name or f"{func.__module__}.{func.__name__}"
            
            metrics.start_timer(name)
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                tags = {}
                # 尝试从kwargs中提取标签
                if "agent_name" in kwargs:
                    tags["agent"] = kwargs["agent_name"]
                metrics.stop_timer(name, tags)
        
        return async_wrapper
    return decorator

