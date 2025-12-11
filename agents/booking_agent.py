"""
预订执行智能体
职责：处理订单创建、确认、取消
"""
from typing import Dict, Any
from datetime import datetime
from langchain.prompts import ChatPromptTemplate
from langchain_core.language_models import BaseChatModel
from .base_agent import BaseAgent
from models import Order, OrderStatus
import random


class BookingAgent(BaseAgent):
    """预订执行智能体"""
    
    def __init__(self, llm: BaseChatModel):
        super().__init__(llm, "预订执行智能体")
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """创建提示词模板"""
        return ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的预订助手。根据用户的预订信息，生成确认信息和注意事项。

请提供：
1. 订单确认信息
2. 注意事项
3. 取消政策
4. 联系方式

语气友好专业。"""),
            ("user", """预订信息：
订单号: {order_id}
产品: {product_name}
类型: {product_type}
数量: {quantity}
总价: ¥{total_price}
状态: {status}

请生成确认信息和注意事项。""")
        ])
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理预订
        
        Args:
            input_data: 包含预订信息
                - action: 操作类型（必需，可选值：create/confirm/cancel）
                - 其他字段根据操作类型而定
            
        Returns:
            预订结果
        """
        # 验证输入
        is_valid, error_msg = self.validate_input(input_data, ["action"])
        if not is_valid:
            self.log_error(f"输入验证失败: {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
        
        action = input_data.get("action", "create").strip().lower()
        
        # 验证操作类型
        valid_actions = ["create", "confirm", "cancel"]
        if action not in valid_actions:
            return {
                "success": False,
                "error": f"不支持的操作: {action}，支持的操作: {', '.join(valid_actions)}"
            }
        
        try:
            if action == "create":
                return await self._create_order(input_data)
            elif action == "confirm":
                return await self._confirm_order(input_data)
            elif action == "cancel":
                return await self._cancel_order(input_data)
        except Exception as e:
            self.log_error(f"预订操作失败: {action}", e)
            return {
                "success": False,
                "error": f"预订操作失败: {str(e)}"
            }
    
    async def _create_order(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建订单"""
        # 验证必需字段
        required_fields = ["product_type", "product_name", "total_price"]
        is_valid, error_msg = self.validate_input(input_data, required_fields)
        if not is_valid:
            self.log_error(f"订单创建参数验证失败: {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
        
        user_id = input_data.get("user_id", "guest")
        product_type = input_data.get("product_type", "").strip()
        product_id = input_data.get("product_id", "").strip()
        product_name = input_data.get("product_name", "").strip()
        quantity = input_data.get("quantity", 1)
        total_price = input_data.get("total_price", 0.0)
        contact_info = input_data.get("contact_info", {})
        
        # 验证产品信息
        if not product_name:
            return {
                "success": False,
                "error": "产品名称不能为空"
            }
        
        if not product_type:
            return {
                "success": False,
                "error": "产品类型不能为空"
            }
        
        # 验证数量和价格
        try:
            quantity = int(quantity) if quantity else 1
            if quantity < 1 or quantity > 99:
                return {
                    "success": False,
                    "error": "数量必须在1-99之间"
                }
        except (ValueError, TypeError):
            quantity = 1
            self.log_info("数量格式错误，使用默认值1")
        
        try:
            total_price = float(total_price) if total_price else 0.0
            if total_price < 0:
                return {
                    "success": False,
                    "error": "总价不能为负数"
                }
            if total_price == 0:
                return {
                    "success": False,
                    "error": "总价不能为0"
                }
        except (ValueError, TypeError):
            return {
                "success": False,
                "error": "总价格式错误"
            }
        
        # 验证联系信息
        if not isinstance(contact_info, dict):
            contact_info = {}
            self.log_info("联系信息格式错误，使用空字典")
        
        self.log_info(f"创建订单: {product_name}, 数量: {quantity}, 总价: ¥{total_price}")
        
        try:
            # 生成订单ID
            order_id = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"
            
            # 生成订单
            order = Order(
                order_id=order_id,
                user_id=user_id,
                product_type=product_type,
                product_id=product_id or f"PRD{random.randint(10000, 99999)}",
                product_name=product_name,
                quantity=quantity,
                total_price=total_price,
                status=OrderStatus.PENDING,
                contact_info=contact_info
            )
            
            # 调用LLM生成确认信息
            try:
                confirmation = await self.invoke_llm(
                    order_id=order.order_id,
                    product_name=product_name,
                    product_type=product_type,
                    quantity=quantity,
                    total_price=total_price,
                    status="待确认"
                )
            except Exception as e:
                self.log_error("LLM确认信息生成失败，使用默认信息", e)
                confirmation = f"订单{order.order_id}已创建，产品：{product_name}，数量：{quantity}，总价：¥{total_price}，请尽快确认订单。"
            
            self.log_info(f"订单创建成功: {order.order_id}")
            
            return {
                "success": True,
                "data": order.model_dump(),
                "confirmation": confirmation,
                "message": f"订单创建成功，订单号: {order.order_id}"
            }
            
        except ValueError as e:
            self.log_error("参数验证失败", e)
            return {
                "success": False,
                "error": f"参数错误: {str(e)}"
            }
        except Exception as e:
            self.log_error("订单创建失败", e)
            return {
                "success": False,
                "error": f"订单创建失败: {str(e)}"
            }
    
    async def _confirm_order(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """确认订单"""
        order_id = input_data.get("order_id", "")
        
        self.log_info(f"确认订单: {order_id}")
        
        try:
            # 模拟订单确认（实际应从数据库查询）
            confirmation = await self.invoke_llm(
                order_id=order_id,
                product_name="已确认的产品",
                product_type="travel",
                quantity=1,
                total_price=1000,
                status="已确认"
            )
            
            self.log_info(f"订单确认成功: {order_id}")
            
            return {
                "success": True,
                "order_id": order_id,
                "status": OrderStatus.CONFIRMED,
                "confirmation": confirmation,
                "message": "订单确认成功"
            }
            
        except Exception as e:
            self.log_error("订单确认失败", e)
            return {
                "success": False,
                "error": f"订单确认失败: {str(e)}"
            }
    
    async def _cancel_order(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """取消订单"""
        order_id = input_data.get("order_id", "")
        reason = input_data.get("reason", "用户取消")
        
        self.log_info(f"取消订单: {order_id}, 原因: {reason}")
        
        try:
            # 模拟订单取消
            self.log_info(f"订单取消成功: {order_id}")
            
            return {
                "success": True,
                "order_id": order_id,
                "status": OrderStatus.CANCELLED,
                "message": f"订单已取消，原因: {reason}"
            }
            
        except Exception as e:
            self.log_error("订单取消失败", e)
            return {
                "success": False,
                "error": f"订单取消失败: {str(e)}"
            }

