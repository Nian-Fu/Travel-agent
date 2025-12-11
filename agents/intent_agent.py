"""
意图解析智能体
职责：识别用户旅行需求类型（机票/酒店/行程等）
"""
import json
from typing import Dict, Any
from langchain.prompts import ChatPromptTemplate
from langchain_core.language_models import BaseChatModel
from .base_agent import BaseAgent
from models import ParsedIntent, IntentType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from langchain_core.language_models import BaseChatModel


class IntentParseAgent(BaseAgent):
    """意图解析智能体"""
    
    def __init__(self, llm: BaseChatModel):
        super().__init__(llm, "意图解析智能体")
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """创建提示词模板"""
        return ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的旅行意图识别助手。你的任务是从用户的自然语言查询中准确提取关键信息。

## 意图类型定义：
1. **flight** - 机票查询：用户询问航班信息、机票价格、航班时刻等
2. **hotel** - 酒店查询：用户询问酒店信息、住宿价格、酒店位置等
3. **attraction** - 景点推荐：用户询问旅游景点、景点介绍、游玩建议等
4. **itinerary** - 行程规划：用户需要完整的旅行计划、多日行程安排等
5. **price_compare** - 价格对比：用户想要比较不同平台或产品的价格
6. **booking** - 预订：用户明确表示要预订、下单、购买等
7. **customer_service** - 客服咨询：用户询问订单状态、退改政策、投诉建议等

## 提取规则：
- **intent_type**: 必须准确识别意图类型，选择最匹配的一个
- **departure**: 出发地（城市名称，如"北京"、"上海"）
- **destination**: 目的地（城市名称）
- **departure_date**: 出发日期，格式必须为 YYYY-MM-DD（如：2024-12-25）
- **return_date**: 返程日期，格式必须为 YYYY-MM-DD
- **passengers**: 乘客数量（整数，默认为1）
- **budget**: 预算金额（数字，单位：元）
- **preferences**: 偏好标签列表（如：["经济实惠", "市中心", "自然风光"]）
- **extra_info**: 其他额外信息（如：订单号、产品ID、联系方式等）

## 注意事项：
1. 如果用户查询中包含多个意图，选择最主要的意图
2. 日期格式必须严格遵循 YYYY-MM-DD 格式
3. 如果信息不明确，使用 null 或空值，不要猜测
4. 确保JSON格式正确，可以被直接解析

请以JSON格式返回结果，不要包含任何其他文字说明。JSON格式示例：
{{
  "intent_type": "flight",
  "departure": "北京",
  "destination": "上海",
  "departure_date": "2024-12-25",
  "return_date": null,
  "passengers": 1,
  "budget": null,
  "preferences": [],
  "extra_info": {{}}
}}"""),
            ("user", "用户查询：{query}")
        ])
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析用户意图
        
        Args:
            input_data: 包含 'query' 字段的字典
            
        Returns:
            解析后的意图信息
        """
        # 验证输入
        is_valid, error_msg = self.validate_input(input_data, ["query"])
        if not is_valid:
            return {
                "success": False,
                "error": error_msg
            }
        
        query = input_data.get("query", "").strip()
        if not query:
            return {
                "success": False,
                "error": "查询内容不能为空"
            }
        
        self.log_info(f"开始解析用户意图: {query}")
        
        try:
            # 调用LLM解析意图
            response = await self.invoke_llm(query=query)
            
            # 解析JSON响应
            # 清理可能的markdown代码块标记
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # 尝试提取JSON（处理可能的额外文本）
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                response = response[json_start:json_end]
            
            intent_data = json.loads(response)
            
            # 规范化数据：确保passengers字段有效
            if intent_data.get("passengers") is None:
                intent_data["passengers"] = 1
            elif not isinstance(intent_data.get("passengers"), int):
                try:
                    intent_data["passengers"] = int(intent_data["passengers"])
                except (ValueError, TypeError):
                    intent_data["passengers"] = 1
            
            # 验证并规范化数据
            parsed_intent = ParsedIntent(**intent_data)
            
            # 验证意图类型是否有效
            if parsed_intent.intent_type not in [it.value for it in IntentType]:
                self.log_error(f"无效的意图类型: {parsed_intent.intent_type}")
                return {
                    "success": False,
                    "error": f"无效的意图类型: {parsed_intent.intent_type}"
                }
            
            self.log_info(f"意图解析成功: {parsed_intent.intent_type}")
            
            return {
                "success": True,
                "intent": parsed_intent.model_dump(),
                "message": "意图解析成功"
            }
            
        except json.JSONDecodeError as e:
            self.log_error("JSON解析失败", e)
            error_msg = f"JSON格式错误: {str(e)}"
            if 'response' in locals() and response:
                error_msg += f"\n原始响应: {response[:200]}"
            return {
                "success": False,
                "error": f"意图解析失败: {error_msg}",
                "raw_response": response[:200] if 'response' in locals() else ""
            }
        except Exception as e:
            error_msg = str(e)
            # 如果是Pydantic验证错误，提取更友好的错误信息
            if "validation error" in error_msg.lower():
                # 尝试提取具体的字段错误
                if "passengers" in error_msg:
                    # 如果是passengers字段错误，使用默认值重试
                    try:
                        if 'intent_data' in locals():
                            intent_data["passengers"] = 1
                            parsed_intent = ParsedIntent(**intent_data)
                            self.log_info(f"意图解析成功（使用默认passengers值）: {parsed_intent.intent_type}")
                            return {
                                "success": True,
                                "intent": parsed_intent.model_dump(),
                                "message": "意图解析成功"
                            }
                    except Exception:
                        pass  # 如果重试也失败，继续使用原始错误
                error_msg = f"数据验证失败: {error_msg.split('For further information')[0].strip()}"
            
            self.log_error("意图解析失败", e)
            return {
                "success": False,
                "error": f"意图解析失败: {error_msg}"
            }

