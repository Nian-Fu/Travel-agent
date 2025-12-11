#!/usr/bin/env python3
"""
多智能体功能测试脚本
"""
import asyncio
import aiohttp
import json
from typing import Dict, Any


async def test_travel_query(query: str, use_stream: bool = False) -> Dict[str, Any]:
    """测试旅行查询接口"""
    url = "http://localhost:8000/api/v1/travel/query"
    if use_stream:
        url = "http://localhost:8000/api/v1/travel/query/stream"
    
    payload = {
        "query": query,
        "user_id": "test_user",
        "session_id": "test_session"
    }
    
    async with aiohttp.ClientSession() as session:
        if use_stream:
            async with session.post(url, json=payload) as response:
                print(f"\n{'='*60}")
                print(f"查询: {query}")
                print(f"{'='*60}")
                async for line in response.content:
                    line_str = line.decode('utf-8').strip()
                    if line_str.startswith('data: '):
                        data_str = line_str[6:]  # 移除 'data: ' 前缀
                        try:
                            data = json.loads(data_str)
                            if data.get('type') == 'thinking':
                                thinking = data.get('thinking_process', [])
                                if thinking:
                                    step = thinking[0]
                                    print(f"[{step.get('agent', 'Unknown')}] {step.get('message', '')}")
                            elif data.get('type') == 'complete':
                                print(f"\n✅ 查询完成")
                                print(f"意图类型: {data.get('intent_type', 'N/A')}")
                                print(f"最终答案: {data.get('final_answer', '')[:200]}...")
                                return data
                            elif data.get('type') == 'error':
                                print(f"❌ 错误: {data.get('error', 'Unknown error')}")
                                return data
                        except json.JSONDecodeError:
                            pass
        else:
            async with session.post(url, json=payload) as response:
                result = await response.json()
                print(f"\n{'='*60}")
                print(f"查询: {query}")
                print(f"{'='*60}")
                print(f"成功: {result.get('success', False)}")
                print(f"意图类型: {result.get('intent_type', 'N/A')}")
                if result.get('thinking_process'):
                    print(f"\n思考过程:")
                    for step in result['thinking_process']:
                        print(f"  - [{step.get('agent', 'Unknown')}] {step.get('message', '')}")
                print(f"\n最终答案: {result.get('final_answer', '')[:200]}...")
                return result
    
    return {}


async def main():
    """主测试函数"""
    print("🚀 开始测试多智能体功能...\n")
    
    # 测试用例
    test_cases = [
        ("北京必去的景点有哪些？", "景点推荐"),
        ("查询北京到上海的机票，12月25日出发", "机票查询"),
        ("推荐上海的五星级酒店", "酒店查询"),
        ("帮我规划一个从北京到上海3天的行程，12月25日出发", "行程规划"),
    ]
    
    for query, expected_type in test_cases:
        try:
            result = await test_travel_query(query, use_stream=True)
            await asyncio.sleep(1)  # 避免请求过快
        except Exception as e:
            print(f"❌ 测试失败: {str(e)}")
        
        print("\n")
    
    print("✅ 所有测试完成！")


if __name__ == "__main__":
    asyncio.run(main())

