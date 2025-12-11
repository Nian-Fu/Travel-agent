"""
行程规划智能体
职责：整合交通/住宿/景点生成行程
"""
from typing import Dict, Any, List
from datetime import date, timedelta
from langchain.prompts import ChatPromptTemplate
from langchain_core.language_models import BaseChatModel
from .base_agent import BaseAgent
from models import Itinerary, ItineraryDay
import random
import json


class ItineraryPlanAgent(BaseAgent):
    """行程规划智能体"""
    
    def __init__(self, llm: BaseChatModel):
        super().__init__(llm, "行程规划智能体")
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """创建提示词模板"""
        return ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的旅行行程规划师。根据用户的旅行信息，制定详细的每日行程计划。

请为每一天规划：
1. 上午安排：2-3个活动或景点
2. 下午安排：2-3个活动或景点
3. 晚上安排：1-2个活动
4. 住宿推荐
5. 交通建议
6. 预计花费

注意事项：
- 合理安排景点顺序，考虑地理位置
- 预留用餐和休息时间
- 避免行程过于紧凑
- 考虑景点开放时间

请以JSON格式返回每日行程，格式如下：
{{
  "days": [
    {{
      "day": 1,
      "morning": ["活动1", "活动2"],
      "afternoon": ["活动3", "活动4"],
      "evening": ["活动5"],
      "accommodation": "住宿建议",
      "transportation": "交通建议",
      "estimated_cost": 费用金额
    }}
  ],
  "summary": "行程总结"
}}"""),
            ("user", """行程规划参数：
目的地: {destination}
开始日期: {start_date}
结束日期: {end_date}
天数: {days}
预算: {budget}

可选航班信息：
{flight_info}

可选酒店信息：
{hotel_info}

推荐景点信息：
{attraction_info}

请制定详细的行程计划。""")
        ])
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        规划行程
        
        Args:
            input_data: 包含行程规划参数和其他智能体的结果
            
        Returns:
            行程规划结果
        """
        destination = input_data.get("destination", "")
        start_date_str = input_data.get("departure_date", "")
        return_date_str = input_data.get("return_date", "")
        budget = input_data.get("budget", 0)
        
        # 验证必要参数
        if not destination or destination == "N/A" or destination is None:
            return {
                "success": False,
                "error": "行程规划需要指定目的地，请提供目的地信息"
            }
        
        # 获取其他智能体的结果
        flight_data = input_data.get("flight_data", {})
        hotel_data = input_data.get("hotel_data", {})
        attraction_data = input_data.get("attraction_data", {})
        
        # 如果没有日期，使用默认值
        if not start_date_str:
            start_date_str = (date.today() + timedelta(days=7)).isoformat()
            self.log_info(f"使用默认出发日期: {start_date_str}")
        
        self.log_info(f"规划行程: {destination}, {start_date_str} 至 {return_date_str}")
        
        try:
            # 计算天数
            if start_date_str and return_date_str:
                start_date = date.fromisoformat(start_date_str)
                end_date = date.fromisoformat(return_date_str)
                days = (end_date - start_date).days + 1
            else:
                days = 3
                start_date = date.today()
                end_date = start_date + timedelta(days=days-1)
            
            # 格式化其他智能体的数据
            flight_info = self._format_flight_info(flight_data)
            hotel_info = self._format_hotel_info(hotel_data)
            attraction_info = self._format_attraction_info(attraction_data)
            
            # 调用LLM生成行程
            response = await self.invoke_llm(
                destination=destination,
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat(),
                days=days,
                budget=f"¥{budget}" if budget else "不限",
                flight_info=flight_info,
                hotel_info=hotel_info,
                attraction_info=attraction_info
            )
            
            # 解析响应（增强容错）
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
            
            try:
                itinerary_data = json.loads(response)
            except json.JSONDecodeError as e:
                self.log_error(f"JSON解析失败: {str(e)}, 原始响应: {response[:200]}")
                # 尝试修复常见的JSON问题
                try:
                    # 替换单引号为双引号
                    response = response.replace("'", '"')
                    itinerary_data = json.loads(response)
                except:
                    raise ValueError(f"无法解析行程规划JSON: {str(e)}")
            
            # 验证数据结构
            if not isinstance(itinerary_data, dict):
                raise ValueError("行程规划数据格式错误，应为字典类型")
            
            if "days" not in itinerary_data:
                raise ValueError("行程规划数据缺少'days'字段")
            
            # 构建行程对象（增强容错）
            itinerary_days = []
            days_list = itinerary_data.get("days", [])
            if not isinstance(days_list, list):
                raise ValueError("'days'字段应为列表类型")
            
            for i, day_data in enumerate(days_list, 1):
                if not isinstance(day_data, dict):
                    self.log_error(f"第{i}天数据格式错误，跳过")
                    continue
                
                try:
                    day_num = day_data.get("day", i)
                    if not isinstance(day_num, int):
                        day_num = i
                    
                    # 验证日期范围
                    if day_num < 1 or day_num > days:
                        day_num = i
                        self.log_info(f"日期编号超出范围，使用索引: {i}")
                    
                    # 验证费用
                    estimated_cost = day_data.get("estimated_cost", 0.0)
                    try:
                        estimated_cost = float(estimated_cost) if estimated_cost else 0.0
                        if estimated_cost < 0:
                            estimated_cost = 0.0
                    except (ValueError, TypeError):
                        estimated_cost = 0.0
                    
                    itinerary_day = ItineraryDay(
                        day=day_num,
                        travel_date=start_date + timedelta(days=day_num-1),
                        morning=day_data.get("morning", []) if isinstance(day_data.get("morning"), list) else [],
                        afternoon=day_data.get("afternoon", []) if isinstance(day_data.get("afternoon"), list) else [],
                        evening=day_data.get("evening", []) if isinstance(day_data.get("evening"), list) else [],
                        accommodation=str(day_data.get("accommodation", "")) if day_data.get("accommodation") else "",
                        transportation=str(day_data.get("transportation", "")) if day_data.get("transportation") else "",
                        estimated_cost=estimated_cost
                    )
                    itinerary_days.append(itinerary_day)
                except Exception as e:
                    self.log_error(f"构建第{i}天行程失败: {str(e)}，跳过该天")
                    continue
            
            # 如果没有任何有效的行程天数，使用默认值
            if not itinerary_days:
                self.log_error("无法解析任何有效的行程天数，使用默认行程")
                for i in range(1, days + 1):
                    itinerary_days.append(ItineraryDay(
                        day=i,
                        travel_date=start_date + timedelta(days=i-1),
                        morning=["待安排"],
                        afternoon=["待安排"],
                        evening=["待安排"],
                        accommodation="待推荐",
                        transportation="待安排",
                        estimated_cost=0.0
                    ))
            
            total_cost = sum(day.estimated_cost for day in itinerary_days)
            
            itinerary = Itinerary(
                itinerary_id=f"IT{random.randint(10000, 99999)}",
                title=f"{destination}{days}日游",
                destination=destination,
                start_date=start_date,
                end_date=end_date,
                days=itinerary_days,
                total_cost=total_cost,
                summary=itinerary_data.get("summary", "")
            )
            
            self.log_info(f"行程规划完成: {days}天")
            
            return {
                "success": True,
                "data": itinerary.model_dump(),
                "message": f"{days}天行程规划完成"
            }
            
        except Exception as e:
            self.log_error("行程规划失败", e)
            return {
                "success": False,
                "error": f"行程规划失败: {str(e)}"
            }
    
    def _format_flight_info(self, flight_data: Dict[str, Any]) -> str:
        """格式化航班信息"""
        if not flight_data or not flight_data.get("flights"):
            return "暂无航班信息"
        
        flights = flight_data.get("flights", [])[:3]  # 只取前3个
        lines = []
        for f in flights:
            lines.append(f"{f.get('airline', '')} {f.get('flight_number', '')} - ¥{f.get('price', 0)}")
        return "\n".join(lines)
    
    def _format_hotel_info(self, hotel_data: Dict[str, Any]) -> str:
        """格式化酒店信息"""
        if not hotel_data or not hotel_data.get("hotels"):
            return "暂无酒店信息"
        
        hotels = hotel_data.get("hotels", [])[:3]  # 只取前3个
        lines = []
        for h in hotels:
            lines.append(f"{h.get('name', '')} - ¥{h.get('price_per_night', 0)}/晚")
        return "\n".join(lines)
    
    def _format_attraction_info(self, attraction_data: Dict[str, Any]) -> str:
        """格式化景点信息"""
        if not attraction_data or not attraction_data.get("attractions"):
            return "暂无景点信息"
        
        attractions = attraction_data.get("attractions", [])
        lines = []
        for a in attractions:
            lines.append(f"{a.get('name', '')} - {a.get('category', '')} - 门票¥{a.get('ticket_price', 0)}")
        return "\n".join(lines)

