"""
LangGraph 工作流编排
多智能体协作流程
"""
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langchain_community.chat_models import ChatTongyi
from config import settings
from agents import (
    IntentParseAgent,
    FlightQueryAgent,
    HotelQueryAgent,
    AttractionRecommendAgent,
    ItineraryPlanAgent,
    PriceCompareAgent,
    BookingAgent,
    CustomerServiceAgent
)
from models import IntentType
from loguru import logger
from utils.metrics import get_metrics, timed
from datetime import datetime, date
import asyncio
import json


def json_serializer(obj):
    """自定义JSON序列化器，处理date和datetime对象"""
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


# ==================== 状态定义 ====================

class AgentState(TypedDict):
    """智能体工作流状态"""
    # 输入
    query: str  # 用户查询
    user_id: str  # 用户ID
    session_id: str  # 会话ID
    
    # 意图解析结果
    intent: dict  # 解析的意图
    intent_type: str  # 意图类型
    
    # 各智能体的结果
    flight_result: dict  # 机票查询结果
    hotel_result: dict  # 酒店查询结果
    attraction_result: dict  # 景点推荐结果
    itinerary_result: dict  # 行程规划结果
    price_result: dict  # 价格对比结果
    booking_result: dict  # 预订结果
    service_result: dict  # 客服结果
    
    # 思考过程追踪
    thinking_process: list  # 思考过程步骤列表
    
    # 最终输出
    final_answer: str  # 最终答案
    recommendations: list  # 建议列表
    error: str  # 错误信息


# ==================== 节点函数 ====================

class TravelAgentWorkflow:
    """旅行智能体工作流"""
    
    def __init__(self):
        """初始化工作流"""
        # 验证配置
        if not settings.DASHSCOPE_API_KEY:
            raise ValueError("DASHSCOPE_API_KEY未配置，请在config.py或.env文件中设置")
        
        # 初始化LLM
        try:
            self.llm = ChatTongyi(
                model_name=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                dashscope_api_key=settings.DASHSCOPE_API_KEY
            )
            logger.info(f"LLM初始化成功: {settings.LLM_MODEL}")
        except Exception as e:
            logger.error(f"LLM初始化失败: {str(e)}")
            raise
        
        # 初始化智能体
        try:
            self.intent_agent = IntentParseAgent(self.llm)
            self.flight_agent = FlightQueryAgent(self.llm)
            self.hotel_agent = HotelQueryAgent(self.llm)
            self.attraction_agent = AttractionRecommendAgent(self.llm)
            self.itinerary_agent = ItineraryPlanAgent(self.llm)
            self.price_agent = PriceCompareAgent(self.llm)
            self.booking_agent = BookingAgent(self.llm)
            self.service_agent = CustomerServiceAgent(self.llm)
            logger.info("所有智能体初始化成功")
        except Exception as e:
            logger.error(f"智能体初始化失败: {str(e)}")
            raise
        
        # 性能监控
        self.metrics = get_metrics()
        
        # 构建工作流图
        try:
            self.graph = self._build_graph()
            logger.info("工作流图构建成功")
        except Exception as e:
            logger.error(f"工作流图构建失败: {str(e)}")
            raise
    
    def _build_graph(self) -> StateGraph:
        """构建工作流图"""
        workflow = StateGraph(AgentState)
        
        # 添加节点
        workflow.add_node("parse_intent", self.parse_intent_node)
        workflow.add_node("query_flight", self.query_flight_node)
        workflow.add_node("query_hotel", self.query_hotel_node)
        workflow.add_node("recommend_attraction", self.recommend_attraction_node)
        workflow.add_node("plan_itinerary", self.plan_itinerary_node)
        workflow.add_node("compare_price", self.compare_price_node)
        workflow.add_node("handle_booking", self.handle_booking_node)
        workflow.add_node("customer_service", self.customer_service_node)
        workflow.add_node("generate_answer", self.generate_answer_node)
        
        # 设置入口点
        workflow.set_entry_point("parse_intent")
        
        # 添加条件边：根据意图类型路由
        workflow.add_conditional_edges(
            "parse_intent",
            self.route_by_intent,
            {
                "query_flight": "query_flight",
                "query_hotel": "query_hotel",
                "recommend_attraction": "recommend_attraction",
                "itinerary": "query_flight",  # 行程规划需要先查询交通和酒店
                "compare_price": "compare_price",
                "handle_booking": "handle_booking",
                "customer_service": "customer_service",
                "generate_answer": "generate_answer",  # 参数不足时直接生成友好提示
                "end": "generate_answer"
            }
        )
        
        # 机票查询后的路由
        workflow.add_conditional_edges(
            "query_flight",
            self.route_after_flight,
            {
                "itinerary": "query_hotel",  # 继续查询酒店
                "price_compare": "compare_price",
                "end": "generate_answer"
            }
        )
        
        # 酒店查询后的路由
        workflow.add_conditional_edges(
            "query_hotel",
            self.route_after_hotel,
            {
                "itinerary": "recommend_attraction",  # 继续推荐景点
                "price_compare": "compare_price",
                "end": "generate_answer"
            }
        )
        
        # 景点推荐后的路由
        workflow.add_conditional_edges(
            "recommend_attraction",
            self.route_after_attraction,
            {
                "itinerary": "plan_itinerary",
                "end": "generate_answer"
            }
        )
        
        # 其他节点直接到生成答案
        workflow.add_edge("plan_itinerary", "generate_answer")
        workflow.add_edge("compare_price", "generate_answer")
        workflow.add_edge("handle_booking", "generate_answer")
        workflow.add_edge("customer_service", "generate_answer")
        
        # 生成答案后结束
        workflow.add_edge("generate_answer", END)
        
        return workflow.compile()
    
    # ==================== 节点处理函数 ====================
    
    @timed(metric_name="workflow.parse_intent")
    async def parse_intent_node(self, state: AgentState) -> AgentState:
        """意图解析节点"""
        logger.info("执行意图解析节点")
        self.metrics.start_timer("workflow.parse_intent")
        
        # 初始化思考过程列表
        if "thinking_process" not in state:
            state["thinking_process"] = []
        
        # 添加思考步骤
        thinking_step = {
            "agent": "意图解析智能体",
            "step": "parse_intent",
            "status": "processing",
            "message": f"正在分析用户查询: {state['query']}",
            "timestamp": datetime.now().isoformat()
        }
        state["thinking_process"].append(thinking_step)
        
        try:
            result = await self.intent_agent.process({"query": state["query"]})
            
            if result["success"]:
                state["intent"] = result["intent"]
                state["intent_type"] = result["intent"]["intent_type"]
                thinking_step["status"] = "success"
                thinking_step["message"] = f"识别到意图类型: {state['intent_type']}"
                thinking_step["details"] = {
                    "intent_type": state["intent_type"],
                    "departure": state["intent"].get("departure"),
                    "destination": state["intent"].get("destination"),
                    "departure_date": str(state["intent"].get("departure_date", ""))
                }
                self.metrics.increment_counter("workflow.intent_parse_success")
            else:
                error_msg = result.get("error", "意图解析失败")
                state["error"] = error_msg
                state["intent_type"] = "customer_service"  # 失败时转到客服
                thinking_step["status"] = "failed"
                # 简化错误信息，去除冗余的"意图解析失败"前缀
                if error_msg.startswith("意图解析失败:"):
                    display_msg = error_msg
                else:
                    display_msg = f"意图解析失败: {error_msg}"
                thinking_step["message"] = display_msg
                # 添加错误详情
                thinking_step["details"] = {
                    "error": error_msg,
                    "query": state.get("query", "")[:50] + "..." if len(state.get("query", "")) > 50 else state.get("query", "")
                }
                self.metrics.increment_counter("workflow.intent_parse_failure")
        except Exception as e:
            error_msg = str(e)
            logger.error(f"意图解析节点执行失败: {error_msg}")
            state["error"] = f"意图解析失败: {error_msg}"
            state["intent_type"] = "customer_service"
            thinking_step["status"] = "error"
            thinking_step["message"] = f"执行异常: {error_msg}"
            # 添加错误详情
            thinking_step["details"] = {
                "error": error_msg,
                "exception_type": type(e).__name__
            }
            self.metrics.increment_counter("workflow.intent_parse_error")
        finally:
            self.metrics.stop_timer("workflow.parse_intent")
            thinking_step["duration"] = self.metrics.get_stats("workflow.parse_intent").get("avg", 0)
        
        return state
    
    @timed(metric_name="workflow.query_flight")
    async def query_flight_node(self, state: AgentState) -> AgentState:
        """机票查询节点"""
        logger.info("执行机票查询节点")
        
        thinking_step = {
            "agent": "机票查询智能体",
            "step": "query_flight",
            "status": "processing",
            "message": f"正在查询航班信息...",
            "timestamp": datetime.now().isoformat()
        }
        state.setdefault("thinking_process", []).append(thinking_step)
        
        try:
            intent = state.get("intent", {})
            
            # 处理缺失的日期：如果departure_date为None或空，使用默认日期（7天后）
            departure_date = intent.get("departure_date")
            if not departure_date:
                from datetime import timedelta
                default_date = (date.today() + timedelta(days=7)).isoformat()
                intent["departure_date"] = default_date
                thinking_step["message"] = f"未指定出发日期，使用默认日期（7天后）查询航班信息..."
                logger.info(f"使用默认出发日期: {default_date}")
            else:
                # 确保日期是字符串格式
                if isinstance(departure_date, date):
                    intent["departure_date"] = departure_date.isoformat()
                elif isinstance(departure_date, datetime):
                    intent["departure_date"] = departure_date.date().isoformat()
                elif not isinstance(departure_date, str):
                    intent["departure_date"] = str(departure_date)
            
            # 确保passengers有默认值
            if not intent.get("passengers"):
                intent["passengers"] = 1
            
            result = await self.flight_agent.process(intent)
            state["flight_result"] = result
            if result.get("success"):
                thinking_step["status"] = "success"
                thinking_step["message"] = f"找到 {result.get('data', {}).get('total_count', 0)} 个航班选项"
                thinking_step["details"] = {
                    "departure": intent.get("departure", ""),
                    "destination": intent.get("destination", ""),
                    "departure_date": intent.get("departure_date", ""),
                    "count": result.get('data', {}).get('total_count', 0)
                }
                self.metrics.increment_counter("workflow.flight_query_success")
            else:
                thinking_step["status"] = "failed"
                thinking_step["message"] = f"查询失败: {result.get('error', '未知错误')}"
                self.metrics.increment_counter("workflow.flight_query_failure")
        except Exception as e:
            logger.error(f"机票查询节点执行失败: {str(e)}")
            state["flight_result"] = {"success": False, "error": str(e)}
            thinking_step["status"] = "error"
            thinking_step["message"] = f"执行异常: {str(e)}"
            self.metrics.increment_counter("workflow.flight_query_error")
        finally:
            thinking_step["duration"] = self.metrics.get_stats("workflow.query_flight").get("avg", 0)
        return state
    
    @timed(metric_name="workflow.query_hotel")
    async def query_hotel_node(self, state: AgentState) -> AgentState:
        """酒店查询节点"""
        logger.info("执行酒店查询节点")
        
        thinking_step = {
            "agent": "酒店查询智能体",
            "step": "query_hotel",
            "status": "processing",
            "message": f"正在查询酒店信息...",
            "timestamp": datetime.now().isoformat()
        }
        state.setdefault("thinking_process", []).append(thinking_step)
        
        try:
            intent = state.get("intent", {})
            result = await self.hotel_agent.process(intent)
            state["hotel_result"] = result
            if result.get("success"):
                thinking_step["status"] = "success"
                thinking_step["message"] = f"找到 {result.get('data', {}).get('total_count', 0)} 个酒店选项"
                thinking_step["details"] = {
                    "destination": intent.get("destination", ""),
                    "check_in": intent.get("check_in_date", ""),
                    "check_out": intent.get("check_out_date", ""),
                    "count": result.get('data', {}).get('total_count', 0)
                }
                self.metrics.increment_counter("workflow.hotel_query_success")
            else:
                thinking_step["status"] = "failed"
                thinking_step["message"] = f"查询失败: {result.get('error', '未知错误')}"
                self.metrics.increment_counter("workflow.hotel_query_failure")
        except Exception as e:
            logger.error(f"酒店查询节点执行失败: {str(e)}")
            state["hotel_result"] = {"success": False, "error": str(e)}
            thinking_step["status"] = "error"
            thinking_step["message"] = f"执行异常: {str(e)}"
            self.metrics.increment_counter("workflow.hotel_query_error")
        finally:
            thinking_step["duration"] = self.metrics.get_stats("workflow.query_hotel").get("avg", 0)
        return state
    
    @timed(metric_name="workflow.recommend_attraction")
    async def recommend_attraction_node(self, state: AgentState) -> AgentState:
        """景点推荐节点"""
        logger.info("执行景点推荐节点")
        
        thinking_step = {
            "agent": "景点推荐智能体",
            "step": "recommend_attraction",
            "status": "processing",
            "message": f"正在推荐景点信息...",
            "timestamp": datetime.now().isoformat()
        }
        state.setdefault("thinking_process", []).append(thinking_step)
        
        try:
            intent = state.get("intent", {})
            result = await self.attraction_agent.process(intent)
            state["attraction_result"] = result
            if result.get("success"):
                thinking_step["status"] = "success"
                attractions = result.get('data', {}).get('attractions', [])
                thinking_step["message"] = f"推荐了 {len(attractions)} 个景点"
                thinking_step["details"] = {
                    "destination": intent.get("destination", ""),
                    "count": len(attractions)
                }
                self.metrics.increment_counter("workflow.attraction_recommend_success")
            else:
                thinking_step["status"] = "failed"
                thinking_step["message"] = f"推荐失败: {result.get('error', '未知错误')}"
                self.metrics.increment_counter("workflow.attraction_recommend_failure")
        except Exception as e:
            logger.error(f"景点推荐节点执行失败: {str(e)}")
            state["attraction_result"] = {"success": False, "error": str(e)}
            thinking_step["status"] = "error"
            thinking_step["message"] = f"执行异常: {str(e)}"
            self.metrics.increment_counter("workflow.attraction_recommend_error")
        finally:
            thinking_step["duration"] = self.metrics.get_stats("workflow.recommend_attraction").get("avg", 0)
        return state
    
    @timed(metric_name="workflow.plan_itinerary")
    async def plan_itinerary_node(self, state: AgentState) -> AgentState:
        """行程规划节点"""
        logger.info("执行行程规划节点")
        
        thinking_step = {
            "agent": "行程规划智能体",
            "step": "plan_itinerary",
            "status": "processing",
            "message": f"正在规划行程...",
            "timestamp": datetime.now().isoformat()
        }
        state.setdefault("thinking_process", []).append(thinking_step)
        
        try:
            intent = state.get("intent", {})
            
            # 整合之前的结果
            input_data = intent.copy()
            if state.get("flight_result"):
                input_data["flight_data"] = state["flight_result"].get("data", {})
            if state.get("hotel_result"):
                input_data["hotel_data"] = state["hotel_result"].get("data", {})
            if state.get("attraction_result"):
                input_data["attraction_data"] = state["attraction_result"].get("data", {})
            
            # 如果缺少必要数据，并发查询
            if not input_data.get("flight_data") or not input_data.get("hotel_data") or not input_data.get("attraction_data"):
                thinking_step["message"] = "正在收集必要的交通和住宿信息..."
                await self._concurrent_query_missing_data(state, input_data)
            
            result = await self.itinerary_agent.process(input_data)
            state["itinerary_result"] = result
            if result.get("success"):
                thinking_step["status"] = "success"
                itinerary = result.get('data', {}).get('itinerary', {})
                days = itinerary.get('days', [])
                thinking_step["message"] = f"已生成 {len(days)} 天行程规划"
                thinking_step["details"] = {
                    "destination": intent.get("destination", ""),
                    "days": len(days)
                }
                self.metrics.increment_counter("workflow.itinerary_plan_success")
            else:
                thinking_step["status"] = "failed"
                thinking_step["message"] = f"规划失败: {result.get('error', '未知错误')}"
                self.metrics.increment_counter("workflow.itinerary_plan_failure")
        except Exception as e:
            logger.error(f"行程规划节点执行失败: {str(e)}")
            state["itinerary_result"] = {"success": False, "error": str(e)}
            thinking_step["status"] = "error"
            thinking_step["message"] = f"执行异常: {str(e)}"
            self.metrics.increment_counter("workflow.itinerary_plan_error")
        finally:
            thinking_step["duration"] = self.metrics.get_stats("workflow.plan_itinerary").get("avg", 0)
        return state
    
    async def _concurrent_query_missing_data(self, state: AgentState, input_data: dict):
        """并发查询缺失的数据"""
        tasks = []
        task_types = []  # 记录每个任务的类型
        intent = state.get("intent", {})
        
        if not input_data.get("flight_data") and intent.get("departure") and intent.get("destination"):
            tasks.append(self.flight_agent.process(intent))
            task_types.append("flight")
        
        if not input_data.get("hotel_data") and intent.get("destination"):
            tasks.append(self.hotel_agent.process(intent))
            task_types.append("hotel")
        
        if not input_data.get("attraction_data") and intent.get("destination"):
            tasks.append(self.attraction_agent.process(intent))
            task_types.append("attraction")
        
        if tasks:
            logger.info(f"并发查询缺失数据，任务数: {len(tasks)}")
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"并发查询失败: {str(result)}")
                    continue
                
                task_type = task_types[i]
                if task_type == "flight":
                    input_data["flight_data"] = result.get("data", {}) if result.get("success") else {}
                elif task_type == "hotel":
                    input_data["hotel_data"] = result.get("data", {}) if result.get("success") else {}
                elif task_type == "attraction":
                    input_data["attraction_data"] = result.get("data", {}) if result.get("success") else {}
    
    @timed(metric_name="workflow.compare_price")
    async def compare_price_node(self, state: AgentState) -> AgentState:
        """价格对比节点"""
        logger.info("执行价格对比节点")
        try:
            # 从已有结果中获取产品信息
            product_info = {}
            if state.get("flight_result") and state["flight_result"].get("data"):
                flights = state["flight_result"]["data"].get("flights", [])
                if flights:
                    flight = flights[0]
                    product_info = {
                        "product_id": flight["flight_id"],
                        "product_name": f"{flight['airline']} {flight['flight_number']}",
                        "product_type": "flight",
                        "base_price": flight["price"]
                    }
            elif state.get("hotel_result") and state["hotel_result"].get("data"):
                hotels = state["hotel_result"]["data"].get("hotels", [])
                if hotels:
                    hotel = hotels[0]
                    product_info = {
                        "product_id": hotel["hotel_id"],
                        "product_name": hotel["name"],
                        "product_type": "hotel",
                        "base_price": hotel["price_per_night"]
                    }
            
            if product_info:
                result = await self.price_agent.process(product_info)
                state["price_result"] = result
                if result.get("success"):
                    self.metrics.increment_counter("workflow.price_compare_success")
                else:
                    self.metrics.increment_counter("workflow.price_compare_failure")
            else:
                state["price_result"] = {"success": False, "error": "未找到可对比的产品信息"}
                self.metrics.increment_counter("workflow.price_compare_failure")
        except Exception as e:
            logger.error(f"价格对比节点执行失败: {str(e)}")
            state["price_result"] = {"success": False, "error": str(e)}
            self.metrics.increment_counter("workflow.price_compare_error")
        return state
    
    @timed(metric_name="workflow.handle_booking")
    async def handle_booking_node(self, state: AgentState) -> AgentState:
        """预订处理节点"""
        logger.info("执行预订处理节点")
        try:
            intent = state.get("intent", {})
            
            # 从意图中提取预订信息
            booking_data = {
                "action": "create",
                "user_id": state.get("user_id", "guest"),
                "product_type": "travel",
                "product_id": intent.get("extra_info", {}).get("product_id", "UNKNOWN"),
                "product_name": intent.get("extra_info", {}).get("product_name", "旅行产品"),
                "quantity": intent.get("passengers", 1),
                "total_price": intent.get("extra_info", {}).get("price", 1000.0),
                "contact_info": intent.get("extra_info", {}).get("contact_info", {})
            }
            
            result = await self.booking_agent.process(booking_data)
            state["booking_result"] = result
            if result.get("success"):
                self.metrics.increment_counter("workflow.booking_success")
            else:
                self.metrics.increment_counter("workflow.booking_failure")
        except Exception as e:
            logger.error(f"预订处理节点执行失败: {str(e)}")
            state["booking_result"] = {"success": False, "error": str(e)}
            self.metrics.increment_counter("workflow.booking_error")
        return state
    
    @timed(metric_name="workflow.customer_service")
    async def customer_service_node(self, state: AgentState) -> AgentState:
        """客服咨询节点"""
        logger.info("执行客服咨询节点")
        try:
            service_data = {
                "question": state["query"],
                "user_id": state.get("user_id", "guest"),
                "order_id": state.get("intent", {}).get("extra_info", {}).get("order_id", "无")
            }
            
            result = await self.service_agent.process(service_data)
            state["service_result"] = result
            if result.get("success"):
                self.metrics.increment_counter("workflow.customer_service_success")
            else:
                self.metrics.increment_counter("workflow.customer_service_failure")
        except Exception as e:
            logger.error(f"客服咨询节点执行失败: {str(e)}")
            state["service_result"] = {"success": False, "error": str(e)}
            self.metrics.increment_counter("workflow.customer_service_error")
        return state
    
    async def generate_answer_node(self, state: AgentState) -> AgentState:
        """生成最终答案节点"""
        logger.info("执行生成答案节点")
        
        # 收集所有结果
        answer_parts = []
        recommendations = []
        
        intent_type = state.get("intent_type", "")
        
        # 根据意图类型组织答案（注意：intent_type是字符串，需要使用.value或直接比较字符串）
        if intent_type == IntentType.FLIGHT.value:
            # 检查是否有查询结果
            if state.get("flight_result"):
                result = state["flight_result"]
                if result.get("success"):
                    data = result["data"]
                    search_params = data.get("search_params", {})
                    departure_date = search_params.get("departure_date", "")
                    
                    # 检查是否使用了默认日期
                    intent = state.get("intent", {})
                    original_date = intent.get("departure_date")
                    if not original_date or original_date == "" or original_date is None:
                        answer_parts.append("💡 提示：您未指定出发日期，我已为您查询7天后的航班。")
                        answer_parts.append(f"\n如需查询其他日期，请告诉我具体日期，例如：'查询{search_params.get('departure', '')}到{search_params.get('destination', '')}的{departure_date}的机票'")
                        answer_parts.append("\n")
                    
                    answer_parts.append(f"为您找到了 {data['total_count']} 个航班选项。")
                    answer_parts.append(f"\n建议：{result.get('suggestion', '')}")
                    recommendations.append("点击查看详细航班信息")
                else:
                    # 查询失败时提供友好提示
                    error_msg = result.get("error", "未知错误")
                    intent = state.get("intent", {})
                    
                    # 检查是否是参数缺失导致的失败
                    missing_params = []
                    if not intent.get("departure") or intent.get("departure") == "N/A":
                        missing_params.append("出发地")
                    if not intent.get("destination") or intent.get("destination") == "N/A":
                        missing_params.append("目的地")
                    if not intent.get("departure_date"):
                        missing_params.append("出发日期")
                    
                    if missing_params:
                        answer_parts.append("⚠️ 查询航班需要以下信息：")
                        answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                        answer_parts.append("\n💡 请补充完整信息，例如：")
                        answer_parts.append("\n- '查询北京到上海的机票，12月25日出发'")
                        answer_parts.append("\n- '帮我查一下明天从上海到北京的航班'")
                    elif "日期" in error_msg or "departure_date" in error_msg.lower():
                        answer_parts.append("抱歉，查询航班需要指定出发日期。")
                        answer_parts.append("\n请告诉我您的出发日期，例如：")
                        answer_parts.append("\n- '查询北京到上海12月25日的机票'")
                        answer_parts.append("\n- '帮我查一下明天北京到上海的航班'")
                    else:
                        answer_parts.append(f"查询失败：{error_msg}")
                        answer_parts.append("\n请检查您的查询条件或稍后重试。")
            else:
                # 没有查询结果，可能是参数不足或其他原因
                intent = state.get("intent", {})
                missing_params = []
                if not intent.get("departure") or intent.get("departure") == "N/A":
                    missing_params.append("出发地")
                if not intent.get("destination") or intent.get("destination") == "N/A":
                    missing_params.append("目的地")
                
                if missing_params:
                    answer_parts.append("⚠️ 查询航班需要以下信息：")
                    answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                    answer_parts.append("\n💡 请补充完整信息，例如：")
                    answer_parts.append("\n- '查询北京到上海的机票，12月25日出发'")
                    answer_parts.append("\n- '帮我查一下明天从上海到北京的航班'")
                else:
                    answer_parts.append("抱歉，暂时无法查询航班信息。")
                    answer_parts.append("\n请确保提供了出发地、目的地和出发日期，例如：")
                    answer_parts.append("\n- '查询北京到上海的机票，12月25日出发'")
                    answer_parts.append("\n- '帮我查一下明天从上海到北京的航班'")
        
        elif intent_type == IntentType.HOTEL.value:
            # 检查是否有查询结果
            if state.get("hotel_result"):
                result = state["hotel_result"]
                if result.get("success"):
                    data = result["data"]
                    answer_parts.append(f"为您找到了 {data['total_count']} 家酒店。")
                    answer_parts.append(f"\n建议：{result.get('suggestion', '')}")
                    recommendations.append("点击查看详细酒店信息")
                else:
                    # 查询失败时提供友好提示
                    error_msg = result.get("error", "未知错误")
                    intent = state.get("intent", {})
                    
                    # 检查是否是参数缺失导致的失败
                    missing_params = []
                    if not intent.get("destination") or intent.get("destination") == "N/A":
                        missing_params.append("目的地")
                    
                    if missing_params:
                        answer_parts.append("⚠️ 查询酒店需要以下信息：")
                        answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                        answer_parts.append("\n💡 请补充完整信息，例如：")
                        answer_parts.append("\n- '推荐上海的五星级酒店'")
                        answer_parts.append("\n- '查询北京天安门附近的酒店，12月25日入住'")
                    else:
                        answer_parts.append(f"酒店查询遇到问题：{error_msg}")
                        answer_parts.append("\n请检查您的查询条件或稍后重试。")
            else:
                # 没有查询结果，可能是参数不足或其他原因
                intent = state.get("intent", {})
                missing_params = []
                if not intent.get("destination") or intent.get("destination") == "N/A":
                    missing_params.append("目的地")
                
                if missing_params:
                    answer_parts.append("⚠️ 查询酒店需要以下信息：")
                    answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                    answer_parts.append("\n💡 请补充完整信息，例如：")
                    answer_parts.append("\n- '推荐上海的五星级酒店'")
                    answer_parts.append("\n- '查询北京天安门附近的酒店，12月25日入住'")
                else:
                    answer_parts.append("抱歉，暂时无法查询酒店信息。")
                    answer_parts.append("\n请确保提供了目的地，例如：")
                    answer_parts.append("\n- '推荐上海的五星级酒店'")
                    answer_parts.append("\n- '查询北京天安门附近的酒店'")
        
        elif intent_type == IntentType.ATTRACTION.value:
            # 检查是否有查询结果
            if state.get("attraction_result"):
                result = state["attraction_result"]
                if result.get("success"):
                    data = result["data"]
                    attractions = data.get('attractions', [])
                    answer_parts.append(f"为您推荐了 {data.get('total_count', len(attractions))} 个景点：\n\n")
                    
                    # 添加景点列表
                    for i, attraction in enumerate(attractions[:5], 1):  # 最多显示5个
                        answer_parts.append(f"{i}. {attraction.get('name', '未知景点')}")
                        answer_parts.append(f"   - 类别：{attraction.get('category', 'N/A')}")
                        answer_parts.append(f"   - 门票：¥{attraction.get('ticket_price', 0)}")
                        answer_parts.append(f"   - 评分：{attraction.get('rating', 0)}/5.0")
                        answer_parts.append(f"   - 游玩时长：{attraction.get('visit_duration', 'N/A')}")
                        answer_parts.append(f"   - 开放时间：{attraction.get('opening_hours', 'N/A')}\n")
                    
                    # 添加推荐理由
                    if data.get('recommendation_reason'):
                        answer_parts.append(f"\n推荐理由：{data['recommendation_reason']}")
                    
                    recommendations.append("点击查看景点详情")
                else:
                    # 查询失败时提供友好提示
                    error_msg = result.get("error", "未知错误")
                    intent = state.get("intent", {})
                    
                    # 检查是否是参数缺失导致的失败
                    missing_params = []
                    if not intent.get("destination") or intent.get("destination") == "N/A":
                        missing_params.append("目的地")
                    
                    if missing_params:
                        answer_parts.append("⚠️ 推荐景点需要以下信息：")
                        answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                        answer_parts.append("\n💡 请补充完整信息，例如：")
                        answer_parts.append("\n- '推荐上海有哪些好玩的景点'")
                        answer_parts.append("\n- '北京有哪些必去的旅游景点'")
                    else:
                        answer_parts.append(f"景点推荐遇到问题：{error_msg}")
                        answer_parts.append("\n请检查您的查询条件或稍后重试。")
            else:
                # 没有查询结果，可能是参数不足或其他原因
                intent = state.get("intent", {})
                missing_params = []
                if not intent.get("destination") or intent.get("destination") == "N/A":
                    missing_params.append("目的地")
                
                if missing_params:
                    answer_parts.append("⚠️ 推荐景点需要以下信息：")
                    answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                    answer_parts.append("\n💡 请补充完整信息，例如：")
                    answer_parts.append("\n- '推荐上海有哪些好玩的景点'")
                    answer_parts.append("\n- '北京有哪些必去的旅游景点'")
                    answer_parts.append("\n- '推荐杭州的著名景点'")
                else:
                    answer_parts.append("抱歉，暂时无法推荐景点信息。")
                    answer_parts.append("\n请确保提供了目的地，例如：")
                    answer_parts.append("\n- '推荐上海有哪些好玩的景点'")
                    answer_parts.append("\n- '北京有哪些必去的旅游景点'")
        
        elif intent_type == IntentType.ITINERARY.value:
            result = state.get("itinerary_result")
            if result and result.get("success"):
                data = result["data"]
                answer_parts.append(f"✅ 已为您规划 {data.get('title', '行程')}。")
                answer_parts.append(f"\n总费用约：¥{data.get('total_cost', 0)}")
                if data.get('summary'):
                    answer_parts.append(f"\n行程总结：{data['summary']}")
                recommendations.append("点击查看完整行程")
            else:
                # 行程规划失败，提供友好的提示
                intent = state.get("intent", {})
                missing_info = []
                
                if not intent.get("departure") or intent.get("departure") == "N/A":
                    missing_info.append("出发地")
                if not intent.get("departure_date"):
                    missing_info.append("出发日期")
                if not intent.get("destination") or intent.get("destination") == "N/A":
                    missing_info.append("目的地")
                
                if missing_info:
                    answer_parts.append("⚠️ 为了为您规划完整的行程，还需要以下信息：")
                    answer_parts.append(f"\n缺少：{', '.join(missing_info)}")
                    answer_parts.append("\n请补充完整信息，例如：")
                    answer_parts.append("\n- '帮我规划一个从北京到上海3天的行程，12月25日出发'")
                    answer_parts.append("\n- '规划上海5日游，明天开始'")
                else:
                    error_msg = result.get("error", "未知错误") if result else "行程规划失败"
                    answer_parts.append(f"抱歉，行程规划遇到问题：{error_msg}")
                    answer_parts.append("\n请尝试提供更详细的信息，或稍后重试。")
        
        elif intent_type == IntentType.PRICE_COMPARE.value and state.get("price_result"):
            result = state["price_result"]
            if result.get("success"):
                data = result["data"]
                answer_parts.append(f"已完成价格对比。")
                answer_parts.append(f"\n最低价：¥{data['lowest_price']} ({data['lowest_platform']})")
                answer_parts.append(f"\n价格差：¥{data['price_difference']}")
                answer_parts.append(f"\n建议：{result.get('suggestion', '')}")
        
        elif intent_type == IntentType.BOOKING.value and state.get("booking_result"):
            result = state["booking_result"]
            if result.get("success"):
                data = result["data"]
                answer_parts.append(f"订单已创建成功！")
                answer_parts.append(f"\n订单号：{data['order_id']}")
                answer_parts.append(f"\n{result.get('confirmation', '')}")
                recommendations.append("查看订单详情")
        
        elif intent_type == IntentType.CUSTOMER_SERVICE.value and state.get("service_result"):
            result = state["service_result"]
            answer_parts.append(result.get("answer", ""))
        
        else:
            # 检查是否是参数不足的情况
            if state.get("insufficient_params"):
                missing_params = state.get("missing_params", [])
                intent_type_label = {
                    IntentType.FLIGHT.value: "机票查询",
                    IntentType.HOTEL.value: "酒店查询",
                    IntentType.ATTRACTION.value: "景点推荐",
                    IntentType.ITINERARY.value: "行程规划",
                    IntentType.PRICE_COMPARE.value: "价格对比",
                    IntentType.BOOKING.value: "预订服务"
                }.get(intent_type, intent_type)
                
                answer_parts.append(f"⚠️ 为了完成{intent_type_label}，还需要以下信息：")
                answer_parts.append(f"\n缺少：{', '.join(missing_params)}")
                answer_parts.append("\n💡 请补充完整信息，例如：")
                
                if intent_type == IntentType.FLIGHT.value:
                    answer_parts.append("\n- '查询北京到上海的机票，12月25日出发'")
                    answer_parts.append("\n- '帮我查一下明天从上海到北京的航班'")
                elif intent_type == IntentType.HOTEL.value:
                    answer_parts.append("\n- '推荐上海的五星级酒店'")
                    answer_parts.append("\n- '查询北京天安门附近的酒店，12月25日入住'")
                elif intent_type == IntentType.ATTRACTION.value:
                    answer_parts.append("\n- '推荐上海有哪些好玩的景点'")
                    answer_parts.append("\n- '北京有哪些必去的旅游景点'")
                elif intent_type == IntentType.ITINERARY.value:
                    answer_parts.append("\n- '帮我规划一个从北京到上海3天的行程，12月25日出发'")
                    answer_parts.append("\n- '规划上海5日游，明天开始'")
                    answer_parts.append("\n- '为我制定一个杭州的旅游计划，包含景点、酒店和交通'")
                
                answer_parts.append("\n\n如果您不确定如何描述，也可以告诉我：")
                answer_parts.append("\n- 目的地是哪里？")
                answer_parts.append("\n- 计划什么时候出发？")
                answer_parts.append("\n- 需要规划几天的行程？")
            else:
                # 提供更详细的错误信息
                logger.warning(f"无法生成答案: intent_type={intent_type}, 可用结果: {list(state.keys())}")
                if not answer_parts:
                    answer_parts.append("抱歉，暂时无法处理您的请求。")
                    if intent_type:
                        # 将意图类型转换为更友好的显示
                        intent_type_label = {
                            IntentType.FLIGHT.value: "机票查询",
                            IntentType.HOTEL.value: "酒店查询",
                            IntentType.ATTRACTION.value: "景点推荐",
                            IntentType.ITINERARY.value: "行程规划",
                            IntentType.PRICE_COMPARE.value: "价格对比",
                            IntentType.BOOKING.value: "预订服务",
                            IntentType.CUSTOMER_SERVICE.value: "客服咨询"
                        }.get(intent_type, intent_type)
                        answer_parts.append(f"\n识别到的意图类型：{intent_type_label}")
                    if state.get("error"):
                        answer_parts.append(f"\n错误信息：{state['error']}")
                    
                    # 根据意图类型提供具体的建议
                    if intent_type == IntentType.FLIGHT.value:
                        answer_parts.append("\n\n💡 查询航班需要提供：出发地、目的地和出发日期")
                        answer_parts.append("\n例如：'查询北京到上海的机票，12月25日出发'")
                    elif intent_type == IntentType.HOTEL.value:
                        answer_parts.append("\n\n💡 查询酒店需要提供：目的地")
                        answer_parts.append("\n例如：'推荐上海的五星级酒店'")
                    elif intent_type == IntentType.ATTRACTION.value:
                        answer_parts.append("\n\n💡 推荐景点需要提供：目的地")
                        answer_parts.append("\n例如：'推荐上海有哪些好玩的景点'")
                    elif intent_type == IntentType.ITINERARY.value:
                        answer_parts.append("\n\n💡 规划行程需要提供：目的地、出发日期（可选出发地）")
                        answer_parts.append("\n例如：'帮我规划一个从北京到上海3天的行程，12月25日出发'")
                    else:
                        answer_parts.append("\n请尝试换个方式描述您的需求。")
        
        state["final_answer"] = "".join(answer_parts)
        state["recommendations"] = recommendations
        
        return state
    
    # ==================== 路由函数 ====================
    
    def route_by_intent(self, state: AgentState) -> str:
        """根据意图类型路由（优化版）"""
        intent_type = state.get("intent_type", "")
        error = state.get("error", "")
        intent = state.get("intent", {})
        
        logger.info(f"根据意图路由: {intent_type}")
        
        # 如果有错误，转到客服或生成答案
        if error and not intent_type:
            logger.warning(f"意图解析失败，转到客服: {error}")
            return "customer_service"
        
        # 验证意图类型是否有效（intent_type是字符串，需要与枚举的value比较）
        # 注意：路由名称需要与节点名称匹配
        valid_intent_types = {
            IntentType.FLIGHT.value: "query_flight",
            IntentType.HOTEL.value: "query_hotel",
            IntentType.ATTRACTION.value: "recommend_attraction",
            IntentType.ITINERARY.value: "itinerary",
            IntentType.PRICE_COMPARE.value: "compare_price",
            IntentType.BOOKING.value: "handle_booking",
            IntentType.CUSTOMER_SERVICE.value: "customer_service"
        }
        
        if intent_type in valid_intent_types:
            route = valid_intent_types[intent_type]
            
            # 特殊检查：行程规划需要至少目的地参数
            if intent_type == IntentType.ITINERARY.value:
                destination = intent.get("destination", "")
                departure = intent.get("departure", "")
                departure_date = intent.get("departure_date")
                
                # 如果所有关键参数都缺失，直接转到生成答案（会给出友好提示）
                if (not destination or destination == "N/A" or destination is None) and \
                   (not departure or departure == "N/A" or departure is None) and \
                   (not departure_date or departure_date is None):
                    logger.warning("行程规划缺少所有关键参数，将生成友好提示")
                    # 设置标记，表示参数不足
                    state["insufficient_params"] = True
                    state["missing_params"] = ["出发地", "目的地", "出发日期"]
                    return "generate_answer"
            
            # 特殊检查：航班查询需要基本参数
            if intent_type == IntentType.FLIGHT.value:
                departure = intent.get("departure", "")
                destination = intent.get("destination", "")
                if (not departure or departure == "N/A" or departure is None) or \
                   (not destination or destination == "N/A" or destination is None):
                    logger.warning("航班查询缺少出发地或目的地，将生成友好提示")
                    state["insufficient_params"] = True
                    missing = []
                    if not departure or departure == "N/A" or departure is None:
                        missing.append("出发地")
                    if not destination or destination == "N/A" or destination is None:
                        missing.append("目的地")
                    state["missing_params"] = missing
                    return "generate_answer"
            
            # 特殊检查：酒店查询需要目的地
            elif intent_type == IntentType.HOTEL.value:
                destination = intent.get("destination", "")
                if not destination or destination == "N/A" or destination is None:
                    logger.warning(f"{intent_type}查询缺少目的地，将生成友好提示")
                    state["insufficient_params"] = True
                    state["missing_params"] = ["目的地"]
                    return "generate_answer"
            
            # 特殊检查：景点查询需要目的地
            elif intent_type == IntentType.ATTRACTION.value:
                destination = intent.get("destination", "")
                if not destination or destination == "N/A" or destination is None:
                    logger.warning(f"{intent_type}查询缺少目的地，将生成友好提示")
                    state["insufficient_params"] = True
                    state["missing_params"] = ["目的地"]
                    return "generate_answer"
            
            logger.info(f"路由到: {route}")
            self.metrics.increment_counter("workflow.route", tags={"intent": intent_type, "route": route})
            return route
        else:
            logger.warning(f"未知意图类型: {intent_type}，转到客服")
            self.metrics.increment_counter("workflow.route", tags={"intent": "unknown", "route": "customer_service"})
            return "customer_service"
    
    def route_after_flight(self, state: AgentState) -> str:
        """机票查询后的路由（优化版）"""
        intent_type = state.get("intent_type", "")
        flight_result = state.get("flight_result", {})
        
        # 检查查询是否成功
        if not flight_result.get("success"):
            logger.warning("机票查询失败，直接生成答案")
            return "end"
        
        # 根据意图类型继续路由（intent_type是字符串，需要使用.value比较）
        if intent_type == IntentType.ITINERARY.value:
            # 行程规划需要继续查询酒店和景点
            return "query_hotel"  # 返回节点名称，而不是"itinerary"
        elif intent_type == IntentType.PRICE_COMPARE.value:
            return "compare_price"  # 返回节点名称
        
        return "end"
    
    def route_after_hotel(self, state: AgentState) -> str:
        """酒店查询后的路由（优化版）"""
        intent_type = state.get("intent_type", "")
        hotel_result = state.get("hotel_result", {})
        
        # 检查查询是否成功
        if not hotel_result.get("success"):
            logger.warning("酒店查询失败，直接生成答案")
            return "end"
        
        # 根据意图类型继续路由（intent_type是字符串，需要使用.value比较）
        if intent_type == IntentType.ITINERARY.value:
            # 行程规划需要继续推荐景点
            return "recommend_attraction"  # 返回节点名称
        elif intent_type == IntentType.PRICE_COMPARE.value:
            return "compare_price"  # 返回节点名称
        
        return "end"
    
    def route_after_attraction(self, state: AgentState) -> str:
        """景点推荐后的路由（优化版）"""
        intent_type = state.get("intent_type", "")
        attraction_result = state.get("attraction_result", {})
        
        # 检查查询是否成功
        if not attraction_result.get("success"):
            logger.warning("景点推荐失败，直接生成答案")
            return "end"
        
        # 根据意图类型继续路由（intent_type是字符串，需要使用.value比较）
        if intent_type == IntentType.ITINERARY.value:
            # 行程规划需要整合所有信息
            return "plan_itinerary"  # 返回节点名称
        
        return "end"
    
    # ==================== 执行工作流 ====================
    
    async def run_stream(self, query: str, user_id: str = "guest", 
                        session_id: str = None):
        """
        流式运行工作流 - 实时推送思考过程和结果
        
        Args:
            query: 用户查询
            user_id: 用户ID
            session_id: 会话ID
            
        Yields:
            工作流执行过程中的实时更新（JSON格式字符串）
        """
        import json
        logger.info(f"开始流式执行工作流，查询: {query}")
        self.metrics.start_timer("workflow.total")
        self.metrics.increment_counter("workflow.requests_total")
        
        # 初始化状态
        initial_state = AgentState(
            query=query,
            user_id=user_id,
            session_id=session_id or f"session_{user_id}",
            intent={},
            intent_type="",
            flight_result={},
            hotel_result={},
            attraction_result={},
            itinerary_result={},
            price_result={},
            booking_result={},
            service_result={},
            thinking_process=[],
            final_answer="",
            recommendations=[],
            error=""
        )
        
        try:
            # 发送开始信号
            yield json.dumps({
                "type": "start",
                "message": "开始处理您的查询..."
            }, ensure_ascii=False) + "\n"
            
            # 创建流式状态追踪
            stream_state = initial_state.copy()
            
            # 监听状态变化并流式推送
            async def execute_and_stream(node_name: str, node_func):
                """执行节点并流式推送更新"""
                try:
                    # 执行节点
                    result_state = await node_func(stream_state)
                    stream_state.update(result_state)
                    
                    # 推送思考过程更新
                    thinking_process = result_state.get("thinking_process", [])
                    if thinking_process:
                        last_step = thinking_process[-1]
                        return {
                            "type": "thinking",
                            "thinking_process": [last_step]
                        }
                    
                    return None
                except Exception as e:
                    logger.error(f"节点 {node_name} 执行失败: {str(e)}")
                    return {
                        "type": "error",
                        "node": node_name,
                        "message": f"执行失败: {str(e)}"
                    }
            
            # 手动执行工作流节点（以便流式推送）
            # 1. 意图解析
            update = await execute_and_stream("parse_intent", self.parse_intent_node)
            if update:
                yield json.dumps(update, ensure_ascii=False) + "\n"
            
            # 2. 根据意图路由执行相应节点
            intent_type = stream_state.get("intent_type", "")
            route = self.route_by_intent(stream_state)
            
            # 如果参数不足，直接生成答案
            if route == "generate_answer":
                update = await execute_and_stream("generate_answer", self.generate_answer_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "query_flight":
                update = await execute_and_stream("query_flight", self.query_flight_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
                route_after = self.route_after_flight(stream_state)
                if route_after == "query_hotel":
                    update = await execute_and_stream("query_hotel", self.query_hotel_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
                elif route_after == "compare_price":
                    update = await execute_and_stream("compare_price", self.compare_price_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "query_hotel":
                update = await execute_and_stream("query_hotel", self.query_hotel_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
                route_after = self.route_after_hotel(stream_state)
                if route_after == "recommend_attraction":
                    update = await execute_and_stream("recommend_attraction", self.recommend_attraction_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
                elif route_after == "compare_price":
                    update = await execute_and_stream("compare_price", self.compare_price_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "recommend_attraction":
                update = await execute_and_stream("recommend_attraction", self.recommend_attraction_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "itinerary":  # 行程规划需要多步骤
                # 检查必要参数并智能处理
                intent = stream_state.get("intent", {})
                destination = intent.get("destination", "")
                departure_date = intent.get("departure_date")
                departure = intent.get("departure", "")
                
                # 发送参数检查提示
                missing_params = []
                if not departure or departure == "N/A":
                    missing_params.append("出发地")
                if not departure_date:
                    missing_params.append("出发日期")
                
                if missing_params:
                    yield json.dumps({
                        "type": "thinking",
                        "thinking_process": [{
                            "agent": "行程规划智能体",
                            "step": "parameter_check",
                            "status": "warning",
                            "message": f"检测到缺少参数：{', '.join(missing_params)}，将使用可用信息进行规划。",
                            "timestamp": datetime.now().isoformat()
                        }]
                    }, ensure_ascii=False) + "\n"
                    
                    # 设置默认值
                    if not departure_date:
                        from datetime import timedelta
                        departure_date = (date.today() + timedelta(days=7)).isoformat()
                        intent["departure_date"] = departure_date
                    if not departure or departure == "N/A":
                        departure = ""
                        intent["departure"] = departure
                    
                    stream_state["intent"] = intent
                
                # 如果缺少出发地，跳过航班查询，直接查询酒店和景点
                if departure and departure != "N/A":
                    update = await execute_and_stream("query_flight", self.query_flight_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
                
                # 查询酒店和景点（只要有目的地）
                if destination and destination != "N/A":
                    update = await execute_and_stream("query_hotel", self.query_hotel_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
                    
                    update = await execute_and_stream("recommend_attraction", self.recommend_attraction_node)
                    if update:
                        yield json.dumps(update, ensure_ascii=False) + "\n"
                
                # 规划行程
                update = await execute_and_stream("plan_itinerary", self.plan_itinerary_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "compare_price":
                update = await execute_and_stream("compare_price", self.compare_price_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "handle_booking":
                update = await execute_and_stream("handle_booking", self.handle_booking_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            elif route == "customer_service":
                update = await execute_and_stream("customer_service", self.customer_service_node)
                if update:
                    yield json.dumps(update, ensure_ascii=False) + "\n"
            
            # 3. 生成最终答案
            update = await execute_and_stream("generate_answer", self.generate_answer_node)
            if update:
                yield json.dumps(update, ensure_ascii=False) + "\n"
            
            # 发送最终结果
            total_duration = self.metrics.stop_timer("workflow.total")
            self.metrics.increment_counter("workflow.requests_success")
            
            # 准备最终响应，确保所有日期对象都被序列化
            intent = stream_state.get("intent", {})
            if intent and isinstance(intent, dict):
                # 序列化intent中的日期字段
                for key, value in intent.items():
                    if isinstance(value, (date, datetime)):
                        intent[key] = value.isoformat() if isinstance(value, date) else value.date().isoformat()
            
            final_response = {
                "type": "complete",
                "success": True,
                "query": query,
                "intent": intent,
                "intent_type": stream_state.get("intent_type"),
                "final_answer": stream_state.get("final_answer", ""),
                "recommendations": stream_state.get("recommendations", []),
                "thinking_process": stream_state.get("thinking_process", []),
                "results": {
                    "flight": stream_state.get("flight_result"),
                    "hotel": stream_state.get("hotel_result"),
                    "attraction": stream_state.get("attraction_result"),
                    "itinerary": stream_state.get("itinerary_result"),
                    "price": stream_state.get("price_result"),
                    "booking": stream_state.get("booking_result"),
                    "service": stream_state.get("service_result")
                },
                "metrics": {
                    "duration": round(total_duration, 2) if total_duration else None
                }
            }
            
            # 流式发送最终答案（分块发送以便前端实时显示）
            final_answer = stream_state.get("final_answer", "")
            if final_answer:
                # 按句子分割，逐句发送
                import re
                sentences = re.split(r'([。！？\n])', final_answer)
                buffer = ""
                for i, part in enumerate(sentences):
                    buffer += part
                    if part in ['。', '！', '？', '\n'] or i == len(sentences) - 1:
                        if buffer.strip():
                            yield json.dumps({
                                "type": "answer_chunk",
                                "chunk": buffer
                            }, ensure_ascii=False, default=json_serializer) + "\n"
                        buffer = ""
            
            # 发送完成信号
            yield json.dumps(final_response, ensure_ascii=False, default=json_serializer) + "\n"
            yield json.dumps({"type": "done"}, default=json_serializer) + "\n"
            
        except Exception as e:
            self.metrics.stop_timer("workflow.total")
            logger.error(f"工作流执行失败: {str(e)}", exc_info=e)
            self.metrics.increment_counter("workflow.requests_error")
            yield json.dumps({
                "type": "error",
                "success": False,
                "error": f"工作流执行失败: {str(e)}",
                "query": query,
                "message": "系统处理您的请求时遇到问题，请稍后重试"
            }, ensure_ascii=False, default=json_serializer) + "\n"
            yield json.dumps({"type": "done"}, default=json_serializer) + "\n"
    
    @timed(metric_name="workflow.run")
    async def run(self, query: str, user_id: str = "guest", 
                  session_id: str = None) -> dict:
        """
        运行工作流
        
        Args:
            query: 用户查询
            user_id: 用户ID
            session_id: 会话ID
            
        Returns:
            工作流执行结果
        """
        logger.info(f"开始执行工作流，查询: {query}")
        self.metrics.start_timer("workflow.total")
        self.metrics.increment_counter("workflow.requests_total")
        
        # 初始化状态
        initial_state = AgentState(
            query=query,
            user_id=user_id,
            session_id=session_id or f"session_{user_id}",
            intent={},
            intent_type="",
            flight_result={},
            hotel_result={},
            attraction_result={},
            itinerary_result={},
            price_result={},
            booking_result={},
            service_result={},
            thinking_process=[],
            final_answer="",
            recommendations=[],
            error=""
        )
        
        try:
            # 执行工作流
            final_state = await self.graph.ainvoke(initial_state)
            
            total_duration = self.metrics.stop_timer("workflow.total")
            logger.info(f"工作流执行完成，耗时: {total_duration:.2f}秒")
            self.metrics.increment_counter("workflow.requests_success")
            
            return {
                "success": True,
                "query": query,
                "intent": final_state.get("intent"),
                "final_answer": final_state.get("final_answer"),
                "recommendations": final_state.get("recommendations", []),
                "thinking_process": final_state.get("thinking_process", []),
                "results": {
                    "flight": final_state.get("flight_result"),
                    "hotel": final_state.get("hotel_result"),
                    "attraction": final_state.get("attraction_result"),
                    "itinerary": final_state.get("itinerary_result"),
                    "price": final_state.get("price_result"),
                    "booking": final_state.get("booking_result"),
                    "service": final_state.get("service_result")
                },
                "metrics": {
                    "duration": round(total_duration, 2) if total_duration else None
                }
            }
        
        except Exception as e:
            self.metrics.stop_timer("workflow.total")
            logger.error(f"工作流执行失败: {str(e)}", exc_info=e)
            self.metrics.increment_counter("workflow.requests_error")
            return {
                "success": False,
                "error": f"工作流执行失败: {str(e)}",
                "query": query,
                "message": "系统处理您的请求时遇到问题，请稍后重试",
                "thinking_process": [],
                "results": {}
            }


# ==================== 全局工作流实例 ====================

_workflow_instance = None


def get_workflow() -> TravelAgentWorkflow:
    """获取工作流实例（单例模式）"""
    global _workflow_instance
    if _workflow_instance is None:
        _workflow_instance = TravelAgentWorkflow()
    return _workflow_instance

