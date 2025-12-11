#!/bin/bash

# ========================================
# 完整平台启动脚本
# 同时启动 Spring AI + Python LangChain + Vue 前端
# ========================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo -e "${BLUE}========================================"
echo "🚀 多智能体旅行平台 - 完整启动"
echo "========================================${NC}"
echo ""
echo "项目组成："
echo "  1. Spring AI Alibaba 后端 (Java) - 端口 8123"
echo "  2. Python LangChain 后端        - 端口 8000"  
echo "  3. Vue 前端                     - 端口 3000"
echo ""

# 创建日志目录
mkdir -p "$SCRIPT_DIR/logs"

# 清理函数
cleanup() {
    echo ""
    echo -e "${YELLOW}========================================"
    echo "正在关闭所有服务..."
    echo "========================================${NC}"
    
    if [ ! -z "$SPRING_PID" ]; then
        echo "关闭 Spring AI 后端 (PID: $SPRING_PID)"
        kill $SPRING_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$PYTHON_PID" ]; then
        echo "关闭 Python LangChain 后端 (PID: $PYTHON_PID)"
        kill $PYTHON_PID 2>/dev/null || true
    fi
    
    if [ ! -z "$VUE_PID" ]; then
        echo "关闭 Vue 前端 (PID: $VUE_PID)"
        kill $VUE_PID 2>/dev/null || true
    fi
    
    echo -e "${GREEN}所有服务已关闭${NC}"
    exit 0
}

# 注册清理函数
trap cleanup SIGINT SIGTERM EXIT

# ========================================
# 1. 启动 Spring AI Alibaba 后端
# ========================================
echo -e "${BLUE}========================================"
echo "1️⃣  启动 Spring AI Alibaba 后端..."
echo "========================================${NC}"

cd "$SCRIPT_DIR/Agent"

# 检查是否有已构建的 jar
if [ -f "target/Agent-0.0.1-SNAPSHOT.jar" ]; then
    echo "使用已构建的 JAR 文件启动..."
    java -jar target/Agent-0.0.1-SNAPSHOT.jar > "$SCRIPT_DIR/logs/spring-ai.log" 2>&1 &
    SPRING_PID=$!
else
    echo "使用 Maven 启动..."
    ./mvnw spring-boot:run > "$SCRIPT_DIR/logs/spring-ai.log" 2>&1 &
    SPRING_PID=$!
fi

echo -e "${GREEN}Spring AI 后端已启动 (PID: $SPRING_PID)${NC}"
echo "日志文件: logs/spring-ai.log"

# ========================================
# 2. 启动 Python LangChain 后端
# ========================================
echo ""
echo -e "${BLUE}========================================"
echo "2️⃣  启动 Python LangChain 后端..."
echo "========================================${NC}"

cd "$SCRIPT_DIR"

# 激活 conda 环境并启动
source $(conda info --base)/etc/profile.d/conda.sh
conda activate travel-agent

python main.py > "$SCRIPT_DIR/logs/python-langchain.log" 2>&1 &
PYTHON_PID=$!

echo -e "${GREEN}Python LangChain 后端已启动 (PID: $PYTHON_PID)${NC}"
echo "日志文件: logs/python-langchain.log"

# ========================================
# 3. 启动 Vue 前端
# ========================================
echo ""
echo -e "${BLUE}========================================"
echo "3️⃣  启动 Vue 前端..."
echo "========================================${NC}"

cd "$SCRIPT_DIR/Agent/agent-frontend"

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

npm run dev > "$SCRIPT_DIR/logs/vue-frontend.log" 2>&1 &
VUE_PID=$!

echo -e "${GREEN}Vue 前端已启动 (PID: $VUE_PID)${NC}"
echo "日志文件: logs/vue-frontend.log"

# ========================================
# 等待服务启动
# ========================================
echo ""
echo "等待所有服务启动..."
sleep 8

# ========================================
# 显示服务状态
# ========================================
echo ""
echo -e "${GREEN}========================================"
echo "✅ 所有服务启动完成！"
echo "========================================${NC}"
echo ""
echo -e "${BLUE}📱 前端访问地址:${NC}"
echo "   Vue 前端:     http://localhost:3000"
echo "   简易前端:     http://localhost:8080 (可选)"
echo ""
echo -e "${BLUE}🔧 后端 API 地址:${NC}"
echo "   Spring AI:    http://localhost:8123/api"
echo "   Python:       http://localhost:8000"
echo ""
echo -e "${BLUE}📚 API 文档:${NC}"
echo "   Spring AI:    http://localhost:8123/api/swagger-ui.html"
echo "   Python:       http://localhost:8000/docs"
echo ""
echo -e "${BLUE}🎯 主要功能入口:${NC}"
echo "   AI 旅游大师:  http://localhost:8123/api/ai/travel_app/chat/sync?message=你好&chatId=test"
echo "   超级智能体:   http://localhost:8123/api/ai/manus/chat?message=你好"
echo "   携程式查询:   POST http://localhost:8000/api/v1/travel/query"
echo ""
echo -e "${YELLOW}💡 提示:${NC}"
echo "   - 在浏览器中打开 http://localhost:3000 开始使用"
echo "   - 按 Ctrl+C 关闭所有服务"
echo "   - 查看日志: tail -f logs/*.log"
echo ""
echo -e "${GREEN}========================================"
echo "服务运行中，按 Ctrl+C 停止..."
echo "========================================${NC}"

# 保持脚本运行
wait

