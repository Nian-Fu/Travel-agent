"""
客服咨询智能体
职责：解答售后问题、特殊需求处理
"""
from typing import Dict, Any
from langchain.prompts import ChatPromptTemplate
from langchain_core.language_models import BaseChatModel
from .base_agent import BaseAgent


class CustomerServiceAgent(BaseAgent):
    """客服咨询智能体"""
    
    def __init__(self, llm: BaseChatModel):
        super().__init__(llm, "客服咨询智能体")
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """创建提示词模板"""
        return ChatPromptTemplate.from_messages([
            ("system", """你是一个专业、友好的旅行客服助手。你的任务是解答用户的问题和处理特殊需求。

服务范围：
1. 订单相关问题（查询、修改、退改）
2. 产品咨询（航班、酒店、景点）
3. 退改政策说明
4. 特殊需求处理（儿童、老人、特殊饮食等）
5. 投诉建议
6. 紧急情况处理

服务原则：
- 态度友好、耐心
- 回答准确、专业
- 提供解决方案
- 维护用户权益

请根据用户问题，提供专业的回答和解决方案。"""),
            ("user", """用户问题：{question}

用户信息：
- 用户ID: {user_id}
- 相关订单: {order_id}

请提供专业的回答和解决方案。""")
        ])
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理客服咨询
        
        Args:
            input_data: 包含用户问题
                - question: 用户问题（必需）
                - user_id: 用户ID（可选，默认"guest"）
                - order_id: 订单ID（可选，默认"无"）
            
        Returns:
            客服响应
        """
        # 验证输入
        is_valid, error_msg = self.validate_input(input_data, ["question"])
        if not is_valid:
            self.log_error(f"输入验证失败: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "answer": "抱歉，请提供您的问题，我会尽力为您解答。"
            }
        
        question = input_data.get("question", "").strip()
        user_id = input_data.get("user_id", "guest")
        order_id = input_data.get("order_id", "无")
        
        # 验证问题
        if not question:
            return {
                "success": False,
                "error": "问题内容不能为空",
                "answer": "抱歉，您的问题为空，请重新输入。"
            }
        
        # 限制问题长度
        if len(question) > 1000:
            question = question[:1000]
            self.log_info("问题内容过长，已截断")
        
        self.log_info(f"处理客服咨询: {question[:50]}... (用户: {user_id}, 订单: {order_id})")
        
        try:
            # 调用LLM生成回答
            answer = await self.invoke_llm(
                question=question,
                user_id=user_id,
                order_id=order_id
            )
            
            # 验证回答
            if not answer or not isinstance(answer, str):
                raise ValueError("LLM返回的回答格式无效")
            
            # 如果回答过短，可能有问题
            if len(answer.strip()) < 10:
                self.log_info("LLM回答过短，使用默认回答")
                answer = "感谢您的咨询，我理解您的问题。请稍等，我将为您查找相关信息或转接人工客服为您详细解答。"
            
            self.log_info("客服咨询处理完成")
            
            return {
                "success": True,
                "answer": answer,
                "message": "问题已处理"
            }
            
        except ValueError as e:
            self.log_error("参数验证失败", e)
            return {
                "success": False,
                "error": f"参数错误: {str(e)}",
                "answer": "抱歉，处理您的问题时遇到参数错误，请重新描述您的问题。"
            }
        except Exception as e:
            self.log_error("客服咨询处理失败", e)
            # 根据错误类型提供不同的默认回答
            error_type = type(e).__name__
            if "timeout" in str(e).lower() or "time" in error_type.lower():
                default_answer = "抱歉，响应超时，请稍后再试或联系人工客服。"
            elif "rate limit" in str(e).lower() or "limit" in error_type.lower():
                default_answer = "抱歉，当前请求过于频繁，请稍后再试。"
            else:
                default_answer = "抱歉，当前服务繁忙，请稍后再试或联系人工客服。客服热线：400-XXX-XXXX"
            
            return {
                "success": False,
                "error": f"客服咨询处理失败: {str(e)}",
                "answer": default_answer
            }

