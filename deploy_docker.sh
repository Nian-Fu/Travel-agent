#!/bin/bash

# ========================================
# Docker方式部署到云服务器
# 支持端口冲突检测，不影响其他项目
# ========================================

set -e

# 服务器信息
SERVER_HOST="43.139.18.128"
SERVER_USER="ubuntu"
SERVER_PASSWORD="123456FNfn@"
REMOTE_DIR="/home/ubuntu/LangChain-agent"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================"
echo "🐳 Docker方式部署到云服务器"
echo "========================================${NC}"

# 检查是否安装了sshpass
if ! command -v sshpass &> /dev/null; then
    echo -e "${YELLOW}安装 sshpass...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install sshpass
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update && sudo apt-get install -y sshpass
    fi
fi

# 1. 创建远程目录
echo -e "${BLUE}1. 创建远程目录...${NC}"
sshpass -p "$SERVER_PASSWORD" ssh -o StrictHostKeyChecking=no "$SERVER_USER@$SERVER_HOST" \
    "mkdir -p $REMOTE_DIR && mkdir -p $REMOTE_DIR/logs && mkdir -p $REMOTE_DIR/tmp"

# 2. 检查端口占用情况（检查主机端口，不是容器端口）
echo -e "${BLUE}2. 检查端口占用情况...${NC}"

# 动态分配端口
PYTHON_PORT=8000
SPRING_PORT=8123
VUE_PORT=3000

# 检查端口是否被占用（包括Docker容器占用的端口）
check_port() {
    local port=$1
    local result=$(sshpass -p "$SERVER_PASSWORD" ssh -o StrictHostKeyChecking=no "$SERVER_USER@$SERVER_HOST" \
        "(netstat -tlnp 2>/dev/null | grep -E ':$port ' | grep LISTEN) || (ss -tlnp 2>/dev/null | grep -E ':$port ' | grep LISTEN) || echo 'free'")
    
    if echo "$result" | grep -q LISTEN; then
        return 1  # 端口被占用
    else
        return 0  # 端口可用
    fi
}

# 查找可用端口
find_available_port() {
    local start_port=$1
    local port=$start_port
    local max_port=$((start_port + 100))
    
    while [ $port -lt $max_port ]; do
        if check_port $port; then
            echo $port
            return 0
        fi
        port=$((port + 1))
    done
    
    echo $start_port  # 如果找不到，返回起始端口
}

# 检查Python端口
if ! check_port 8000; then
    PYTHON_PORT=$(find_available_port 8001)
    echo -e "${YELLOW}端口 8000 被占用，使用端口 $PYTHON_PORT${NC}"
fi

# 检查Spring端口
if ! check_port 8123; then
    SPRING_PORT=$(find_available_port 8124)
    echo -e "${YELLOW}端口 8123 被占用，使用端口 $SPRING_PORT${NC}"
fi

# 检查Vue端口
if ! check_port 3000; then
    VUE_PORT=$(find_available_port 3001)
    echo -e "${YELLOW}端口 3000 被占用，使用端口 $VUE_PORT${NC}"
fi

echo -e "${GREEN}端口配置:${NC}"
echo "  Python后端: $PYTHON_PORT"
echo "  Spring后端: $SPRING_PORT"
echo "  Vue前端: $VUE_PORT"

# 3. 传输项目文件（排除不必要的文件）
echo -e "${BLUE}3. 传输项目文件...${NC}"
cd "$(dirname "$0")"

# 使用rsync传输文件
rsync -avz --progress \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='node_modules' \
    --exclude='target' \
    --exclude='.idea' \
    --exclude='*.log' \
    --exclude='*.db' \
    --exclude='tmp' \
    --exclude='.DS_Store' \
    --exclude='venv' \
    -e "sshpass -p '$SERVER_PASSWORD' ssh -o StrictHostKeyChecking=no" \
    ./ "$SERVER_USER@$SERVER_HOST:$REMOTE_DIR/"

# 4. 在服务器上执行Docker部署
echo -e "${BLUE}4. 在服务器上执行Docker部署...${NC}"
sshpass -p "$SERVER_PASSWORD" ssh -o StrictHostKeyChecking=no "$SERVER_USER@$SERVER_HOST" << EOF
    set -e
    cd $REMOTE_DIR
    
    echo "=== 检查Docker环境 ==="
    
    # 检查Docker是否安装
    if ! command -v docker &> /dev/null; then
        echo "安装Docker..."
        curl -fsSL https://get.docker.com | sudo bash -s docker
        sudo usermod -aG docker $USER
        # 需要重新登录才能生效，这里先使用sudo
    fi
    
    # 检查Docker Compose是否安装
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null 2>/dev/null; then
        echo "安装Docker Compose..."
        sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-\$(uname -s)-\$(uname -m)" -o /usr/local/bin/docker-compose
        sudo chmod +x /usr/local/bin/docker-compose
    fi
    
    # 检查用户是否在docker组中，如果不在则使用sudo
    if groups | grep -q docker; then
        DOCKER_CMD="docker"
        COMPOSE_CMD="docker-compose"
    else
        echo "用户不在docker组中，使用sudo执行Docker命令..."
        DOCKER_CMD="sudo docker"
        COMPOSE_CMD="sudo docker-compose"
        # 尝试将用户添加到docker组（需要重新登录才能生效）
        sudo usermod -aG docker $USER 2>/dev/null || true
    fi
    
    # 停止并删除旧容器（如果存在）
    echo "=== 停止旧容器 ==="
    $COMPOSE_CMD down 2>/dev/null || sudo docker compose down 2>/dev/null || true
    
    # 创建.env文件（如果不存在）
    if [ ! -f .env ]; then
        echo "创建.env文件..."
        cat > .env << ENVFILE
DASHSCOPE_API_KEY=sk-5f6c762ff1fe4a5ea4d89a30dde51912
PYTHON_PORT=$PYTHON_PORT
SPRING_PORT=$SPRING_PORT
VUE_PORT=$VUE_PORT
ENVFILE
    else
        # 更新端口配置
        sed -i "s/PYTHON_PORT=.*/PYTHON_PORT=$PYTHON_PORT/" .env 2>/dev/null || echo "PYTHON_PORT=$PYTHON_PORT" >> .env
        sed -i "s/SPRING_PORT=.*/SPRING_PORT=$SPRING_PORT/" .env 2>/dev/null || echo "SPRING_PORT=$SPRING_PORT" >> .env
        sed -i "s/VUE_PORT=.*/VUE_PORT=$VUE_PORT/" .env 2>/dev/null || echo "VUE_PORT=$VUE_PORT" >> .env
    fi
    
    # 创建必要的目录
    mkdir -p logs tmp/download tmp/file tmp/pdf tmp/chat-memory
    
    # 构建并启动Docker容器
    echo "=== 构建Docker镜像 ==="
    $COMPOSE_CMD build --no-cache || sudo docker compose build --no-cache
    
    echo "=== 启动Docker容器 ==="
    $COMPOSE_CMD up -d || sudo docker compose up -d
    
    # 等待服务启动
    echo "=== 等待服务启动 ==="
    sleep 10
    
    # 检查容器状态
    echo "=== 检查容器状态 ==="
    $COMPOSE_CMD ps || sudo docker compose ps
    
    echo ""
    echo "========================================"
    echo "✅ Docker部署完成！"
    echo "========================================"
    echo ""
    echo "📱 前端访问地址:"
    echo "   http://43.139.18.128:$VUE_PORT"
    echo ""
    echo "🔧 后端API地址:"
    echo "   Spring AI:    http://43.139.18.128:$SPRING_PORT/api"
    echo "   Python:       http://43.139.18.128:$PYTHON_PORT"
    echo ""
    echo "📚 API文档:"
    echo "   Spring AI:    http://43.139.18.128:$SPRING_PORT/api/swagger-ui.html"
    echo "   Python:       http://43.139.18.128:$PYTHON_PORT/docs"
    echo ""
    echo "💡 管理命令:"
    if groups | grep -q docker; then
        echo "   - 查看日志: docker-compose logs -f"
        echo "   - 停止服务: docker-compose down"
        echo "   - 重启服务: docker-compose restart"
    else
        echo "   - 查看日志: sudo docker-compose logs -f"
        echo "   - 停止服务: sudo docker-compose down"
        echo "   - 重启服务: sudo docker-compose restart"
    fi
    echo ""
EOF

echo -e "${GREEN}========================================"
echo "✅ 部署完成！"
echo "========================================${NC}"
echo ""
echo -e "${BLUE}下一步操作:${NC}"
echo "1. SSH连接到服务器:"
echo "   ssh $SERVER_USER@$SERVER_HOST"
echo ""
echo "2. 进入项目目录:"
echo "   cd $REMOTE_DIR"
echo ""
echo "3. 查看服务状态:"
echo "   docker-compose ps"
echo ""
echo "4. 查看日志:"
echo "   docker-compose logs -f"
echo ""
echo -e "${YELLOW}注意: 请确保服务器防火墙已开放以下端口:${NC}"
echo "  - $PYTHON_PORT (Python后端)"
echo "  - $SPRING_PORT (Spring Boot后端)"
echo "  - $VUE_PORT (Vue前端)"

