"""
智能体基类
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple
from langchain_core.language_models import BaseChatModel
from langchain.prompts import ChatPromptTemplate
from loguru import logger
from utils.cache import get_cache
from utils.retry import retry_with_backoff
from utils.metrics import get_metrics, timed


class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, llm: BaseChatModel, agent_name: str, enable_cache: bool = True, enable_retry: bool = True):
        """
        初始化智能体
        
        Args:
            llm: 语言模型
            agent_name: 智能体名称
            enable_cache: 是否启用缓存
            enable_retry: 是否启用重试
        """
        self.llm = llm
        self.agent_name = agent_name
        self.enable_cache = enable_cache
        self.enable_retry = enable_retry
        self.prompt_template = self._create_prompt_template()
        self.cache = get_cache() if enable_cache else None
        self.metrics = get_metrics()
        
    @abstractmethod
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """创建提示词模板"""
        pass
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理输入数据
        
        Args:
            input_data: 输入数据
            
        Returns:
            处理结果
        """
        pass
    
    def log_info(self, message: str):
        """记录信息日志"""
        logger.info(f"[{self.agent_name}] {message}")
    
    def log_error(self, message: str, error: Exception = None):
        """记录错误日志"""
        if error:
            logger.error(f"[{self.agent_name}] {message}: {str(error)}", exc_info=error)
            self.metrics.increment_counter("agent.errors", tags={
                "agent": self.agent_name,
                "error_type": type(error).__name__
            })
        else:
            logger.error(f"[{self.agent_name}] {message}")
            self.metrics.increment_counter("agent.errors", tags={
                "agent": self.agent_name,
                "error_type": "Unknown"
            })
    
    @timed(metric_name="agent.llm_invoke")
    async def invoke_llm(self, **kwargs) -> str:
        """
        调用LLM（带缓存和重试）
        
        Args:
            **kwargs: 提示词模板参数
            
        Returns:
            LLM响应
            
        Raises:
            ValueError: 如果参数验证失败
            RuntimeError: 如果LLM调用失败
        """
        try:
            # 验证必需参数
            if not self.prompt_template:
                raise ValueError("提示词模板未初始化")
            
            # 生成缓存键
            cache_key = None
            if self.enable_cache and self.cache:
                try:
                    cache_key = self.cache._generate_key(
                        agent_name=self.agent_name,
                        prompt_template=str(self.prompt_template),
                        **kwargs
                    )
                    
                    # 尝试从缓存获取
                    cached_response = self.cache.get(cache_key)
                    if cached_response is not None:
                        self.log_info("使用缓存响应")
                        self.metrics.increment_counter("agent.llm_cache_hits", tags={"agent": self.agent_name})
                        return cached_response
                except Exception as e:
                    self.log_error(f"缓存操作失败，继续调用LLM: {str(e)}")
            
            # 调用LLM（带重试）
            async def _invoke():
                try:
                    prompt = self.prompt_template.format_messages(**kwargs)
                    if not prompt:
                        raise ValueError("提示词格式化结果为空")
                    
                    # 记录调用信息
                    self.log_info(f"调用LLM，参数: {list(kwargs.keys())}")
                    
                    # 确保LLM实例存在
                    if not self.llm:
                        raise ValueError("LLM实例未初始化")
                    
                    response = await self.llm.ainvoke(prompt)
                    
                    if not response:
                        raise ValueError("LLM响应为空")
                    
                    # 处理不同类型的响应
                    if hasattr(response, 'content'):
                        content = response.content
                    elif isinstance(response, str):
                        content = response
                    elif hasattr(response, 'text'):
                        content = response.text
                    else:
                        raise ValueError(f"LLM响应格式异常: {type(response)}")
                    
                    if not content or (isinstance(content, str) and not content.strip()):
                        raise ValueError("LLM响应内容为空")
                    
                    self.log_info(f"LLM调用成功，响应长度: {len(content) if isinstance(content, str) else 'N/A'}")
                    return content if isinstance(content, str) else str(content)
                    
                except Exception as e:
                    error_msg = f"LLM调用失败: {str(e)}"
                    self.log_error(error_msg, e)
                    self.metrics.increment_counter("agent.llm_errors", tags={"agent": self.agent_name, "error_type": type(e).__name__})
                    raise RuntimeError(error_msg) from e
        
            if self.enable_retry:
                response = await retry_with_backoff(
                    _invoke,
                    max_retries=3,
                    initial_delay=1.0,
                    exceptions=(Exception,)
                )
            else:
                response = await _invoke()
            
            # 验证响应
            if not response or not isinstance(response, str):
                raise ValueError(f"LLM响应格式无效: {type(response)}")
            
            # 存入缓存
            if self.enable_cache and self.cache and cache_key and response:
                try:
                    self.cache.set(cache_key, response)
                    self.metrics.increment_counter("agent.llm_cache_sets", tags={"agent": self.agent_name})
                except Exception as e:
                    self.log_error(f"缓存存储失败: {str(e)}")
            
            return response
            
        except Exception as e:
            self.log_error(f"invoke_llm执行失败: {str(e)}")
            raise
    
    def validate_input(self, input_data: Dict[str, Any], required_fields: list) -> Tuple[bool, Optional[str]]:
        """
        验证输入数据
        
        Args:
            input_data: 输入数据
            required_fields: 必需字段列表
            
        Returns:
            (是否有效, 错误信息)
        """
        if not isinstance(input_data, dict):
            return False, "输入数据必须是字典类型"
        
        if not isinstance(required_fields, list):
            return False, "必需字段列表必须是列表类型"
        
        missing_fields = []
        for field in required_fields:
            if field not in input_data:
                missing_fields.append(field)
            elif input_data[field] is None:
                missing_fields.append(f"{field}(值为None)")
            elif isinstance(input_data[field], str) and not input_data[field].strip():
                missing_fields.append(f"{field}(值为空字符串)")
        
        if missing_fields:
            return False, f"缺少必需字段: {', '.join(missing_fields)}"
        return True, None

