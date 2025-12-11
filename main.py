"""
FastAPI 主应用
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from loguru import logger
import sys
import json

from config import settings
from database import init_database
from models import TravelRequest, FinalResponse
from workflow import get_workflow
from utils.metrics import get_metrics
from utils.cache import get_cache

# 配置日志
logger.remove()
logger.add(
    sys.stderr,
    level=settings.LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
)
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level=settings.LOG_LEVEL,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("启动应用...")
    logger.info("初始化数据库...")
    await init_database()
    logger.info("初始化工作流...")
    get_workflow()
    logger.info("应用启动完成！")
    
    yield
    
    # 关闭时执行
    logger.info("关闭应用...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="基于LangChain、LangGraph和通义千问的多智能体旅行平台",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== API 端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "description": "携程式多智能体旅行平台"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.post("/api/v1/travel/query")
async def travel_query(request: TravelRequest):
    """
    旅行查询接口（同步）
    
    支持的查询类型：
    - 机票查询
    - 酒店查询
    - 景点推荐
    - 行程规划
    - 价格对比
    - 预订
    - 客服咨询
    """
    try:
        logger.info(f"收到查询请求: {request.query}")
        
        # 获取工作流实例
        workflow = get_workflow()
        
        # 执行工作流
        result = await workflow.run(
            query=request.query,
            user_id=request.user_id or "guest",
            session_id=request.session_id
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "查询失败"))
        
        # 构建完整响应，包含所有智能体的结果
        response = {
            "success": True,
            "query": request.query,
            "intent": result.get("intent"),
            "intent_type": result.get("intent", {}).get("intent_type"),
            "final_answer": result.get("final_answer", ""),
            "recommendations": result.get("recommendations", []),
            "thinking_process": result.get("thinking_process", []),
            "results": result.get("results", {}),
            "metrics": result.get("metrics", {})
        }
        
        logger.info("查询处理完成")
        return response
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"查询处理失败: {str(e)}", exc_info=e)
        # 返回更友好的错误响应
        return {
            "success": False,
            "error": str(e),
            "query": request.query,
            "message": "查询处理失败，请稍后重试或联系客服",
            "thinking_process": [],
            "results": {}
        }


@app.post("/api/v1/travel/query/stream")
async def travel_query_stream(request: TravelRequest):
    """
    旅行查询接口（流式输出 - SSE）
    
    实时推送多智能体思考过程和最终答案
    """
    async def generate():
        try:
            logger.info(f"收到流式查询请求: {request.query}")
            
            # 获取工作流实例
            workflow = get_workflow()
            
            # 流式执行工作流
            async for chunk in workflow.run_stream(
                query=request.query,
                user_id=request.user_id or "guest",
                session_id=request.session_id
            ):
                yield f"data: {chunk}\n\n"
                
        except Exception as e:
            logger.error(f"流式查询处理失败: {str(e)}", exc_info=e)
            error_data = json.dumps({
                "type": "error",
                "success": False,
                "error": str(e),
                "query": request.query,
                "message": "查询处理失败，请稍后重试"
            }, ensure_ascii=False)
            yield f"data: {error_data}\n\n"
            yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "*"
        }
    )


@app.post("/api/v1/travel/flight")
async def query_flight(request: dict):
    """机票查询接口"""
    try:
        from agents import FlightQueryAgent
        from langchain_community.chat_models import ChatTongyi
        
        llm = ChatTongyi(
            model_name=settings.LLM_MODEL,
            dashscope_api_key=settings.DASHSCOPE_API_KEY
        )
        
        agent = FlightQueryAgent(llm)
        result = await agent.process(request)
        
        return result
        
    except Exception as e:
        logger.error(f"机票查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/travel/hotel")
async def query_hotel(request: dict):
    """酒店查询接口"""
    try:
        from agents import HotelQueryAgent
        from langchain_community.chat_models import ChatTongyi
        
        llm = ChatTongyi(
            model_name=settings.LLM_MODEL,
            dashscope_api_key=settings.DASHSCOPE_API_KEY
        )
        
        agent = HotelQueryAgent(llm)
        result = await agent.process(request)
        
        return result
        
    except Exception as e:
        logger.error(f"酒店查询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/travel/attraction")
async def recommend_attraction(request: dict):
    """景点推荐接口"""
    try:
        from agents import AttractionRecommendAgent
        from langchain_community.chat_models import ChatTongyi
        
        llm = ChatTongyi(
            model_name=settings.LLM_MODEL,
            dashscope_api_key=settings.DASHSCOPE_API_KEY
        )
        
        agent = AttractionRecommendAgent(llm)
        result = await agent.process(request)
        
        return result
        
    except Exception as e:
        logger.error(f"景点推荐失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/travel/booking")
async def handle_booking(request: dict):
    """预订处理接口"""
    try:
        from agents import BookingAgent
        from langchain_community.chat_models import ChatTongyi
        
        llm = ChatTongyi(
            model_name=settings.LLM_MODEL,
            dashscope_api_key=settings.DASHSCOPE_API_KEY
        )
        
        agent = BookingAgent(llm)
        result = await agent.process(request)
        
        return result
        
    except Exception as e:
        logger.error(f"预订处理失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/customer/service")
async def customer_service(request: dict):
    """客服咨询接口"""
    try:
        from agents import CustomerServiceAgent
        from langchain_community.chat_models import ChatTongyi
        
        llm = ChatTongyi(
            model_name=settings.LLM_MODEL,
            dashscope_api_key=settings.DASHSCOPE_API_KEY
        )
        
        agent = CustomerServiceAgent(llm)
        result = await agent.process(request)
        
        return result
        
    except Exception as e:
        logger.error(f"客服咨询失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/metrics")
async def get_metrics_endpoint():
    """获取性能指标"""
    try:
        metrics = get_metrics()
        cache = get_cache()
        
        return {
            "success": True,
            "metrics": metrics.get_all_stats(),
            "cache": cache.get_stats()
        }
    except Exception as e:
        logger.error(f"获取指标失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/metrics/reset")
async def reset_metrics():
    """重置性能指标"""
    try:
        metrics = get_metrics()
        cache = get_cache()
        
        metrics.reset()
        cache.clear()
        
        return {
            "success": True,
            "message": "指标已重置"
        }
    except Exception as e:
        logger.error(f"重置指标失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )

