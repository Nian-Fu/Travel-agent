"""
重试机制模块
"""
import asyncio
from typing import Callable, TypeVar, Any
from functools import wraps
from loguru import logger
import random

T = TypeVar('T')


async def retry_with_backoff(
    func: Callable[..., T],
    max_retries: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    exceptions: tuple = (Exception,),
    *args,
    **kwargs
) -> T:
    """
    带指数退避的重试机制
    
    Args:
        func: 要重试的函数
        max_retries: 最大重试次数
        initial_delay: 初始延迟（秒）
        max_delay: 最大延迟（秒）
        exponential_base: 指数基数
        jitter: 是否添加随机抖动
        exceptions: 要捕获的异常类型
        *args: 函数位置参数
        **kwargs: 函数关键字参数
        
    Returns:
        函数执行结果
        
    Raises:
        最后一次尝试的异常
    """
    delay = initial_delay
    
    for attempt in range(max_retries + 1):
        try:
            if asyncio.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            else:
                return func(*args, **kwargs)
        except exceptions as e:
            if attempt == max_retries:
                logger.error(f"重试{max_retries}次后仍然失败: {str(e)}")
                raise
            
            # 计算延迟时间
            if jitter:
                # 添加随机抖动，避免雷群效应
                delay_with_jitter = delay * (0.5 + random.random() * 0.5)
            else:
                delay_with_jitter = delay
            
            # 限制最大延迟
            delay_with_jitter = min(delay_with_jitter, max_delay)
            
            logger.warning(
                f"执行失败，{delay_with_jitter:.2f}秒后重试 "
                f"(尝试 {attempt + 1}/{max_retries + 1}): {str(e)}"
            )
            
            await asyncio.sleep(delay_with_jitter)
            
            # 指数退避
            delay *= exponential_base
    
    # 理论上不会到达这里
    raise RuntimeError("重试逻辑异常")


def retryable(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    exceptions: tuple = (Exception,)
):
    """
    重试装饰器
    
    Args:
        max_retries: 最大重试次数
        initial_delay: 初始延迟（秒）
        max_delay: 最大延迟（秒）
        exponential_base: 指数基数
        jitter: 是否添加随机抖动
        exceptions: 要捕获的异常类型
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> T:
            return await retry_with_backoff(
                func,
                max_retries=max_retries,
                initial_delay=initial_delay,
                max_delay=max_delay,
                exponential_base=exponential_base,
                jitter=jitter,
                exceptions=exceptions,
                *args,
                **kwargs
            )
        
        return async_wrapper
    return decorator

