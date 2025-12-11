# Docker 部署指南

本文档说明如何使用 Docker 方式在云服务器上部署 LangChain-agent 项目。

## 前置要求

1. 本地已安装 `sshpass`（用于自动SSH连接）
2. 服务器已安装 Docker 和 Docker Compose（脚本会自动安装）

## 快速部署

### 方式一：使用自动部署脚本（推荐）

```bash
# 在项目根目录执行
./deploy_docker.sh
```

脚本会自动完成以下操作：
1. 检查并安装必要的工具（sshpass）
2. 连接到云服务器
3. 检查端口占用情况，自动分配可用端口
4. 上传项目文件到服务器
5. 安装 Docker 和 Docker Compose（如果未安装）
6. 构建 Docker 镜像
7. 启动所有服务

### 方式二：手动部署

#### 1. SSH 连接到服务器

```bash
ssh ubuntu@43.139.18.128
# 密码: 123456FNfn@
```

#### 2. 上传项目文件

```bash
# 在本地执行
rsync -avz --progress \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='node_modules' \
    --exclude='target' \
    --exclude='*.log' \
    --exclude='*.db' \
    ./ ubuntu@43.139.18.128:/home/ubuntu/LangChain-agent/
```

#### 3. 在服务器上执行部署

```bash
cd /home/ubuntu/LangChain-agent

# 检查端口占用（可选）
netstat -tlnp | grep -E ':(8000|8123|3000)'

# 创建 .env 文件
cat > .env << EOF
DASHSCOPE_API_KEY=sk-5f6c762ff1fe4a5ea4d89a30dde51912
PYTHON_PORT=8000
SPRING_PORT=8123
VUE_PORT=3000
EOF

# 构建并启动服务
docker-compose up -d --build
```

## 服务管理

### 查看服务状态

```bash
docker-compose ps
```

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f python-backend
docker-compose logs -f spring-backend
docker-compose logs -f vue-frontend
```

### 停止服务

```bash
docker-compose down
```

### 重启服务

```bash
docker-compose restart

# 或重新构建后启动
docker-compose up -d --build
```

### 进入容器

```bash
# 进入Python后端容器
docker exec -it langchain-python-backend bash

# 进入Spring后端容器
docker exec -it langchain-spring-backend bash

# 进入前端容器
docker exec -it langchain-vue-frontend sh
```

## 端口配置

默认端口配置：
- Python后端: 8000
- Spring Boot后端: 8123
- Vue前端: 3000

如果端口冲突，脚本会自动分配备用端口（8001, 8124, 3001等）。

可以通过修改 `.env` 文件来手动指定端口：

```bash
PYTHON_PORT=8001
SPRING_PORT=8124
VUE_PORT=3001
```

## 访问地址

部署成功后，可以通过以下地址访问：

- **前端**: http://43.139.18.128:3000
- **Python API**: http://43.139.18.128:8000
- **Spring API**: http://43.139.18.128:8123/api
- **API文档**:
  - Python: http://43.139.18.128:8000/docs
  - Spring: http://43.139.18.128:8123/api/swagger-ui.html

## 故障排查

### 1. 端口被占用

如果端口被占用，脚本会自动分配备用端口。也可以手动修改 `.env` 文件中的端口配置。

### 2. 容器启动失败

```bash
# 查看详细日志
docker-compose logs python-backend
docker-compose logs spring-backend
docker-compose logs vue-frontend

# 检查容器状态
docker ps -a
```

### 3. 镜像构建失败

```bash
# 清理旧镜像和容器
docker-compose down
docker system prune -a

# 重新构建
docker-compose build --no-cache
docker-compose up -d
```

### 4. 网络连接问题

确保服务器防火墙已开放相应端口：

```bash
# Ubuntu/Debian
sudo ufw allow 8000/tcp
sudo ufw allow 8123/tcp
sudo ufw allow 3000/tcp
sudo ufw reload
```

### 5. 健康检查失败

健康检查失败不会影响服务运行，但可以通过以下方式检查：

```bash
# 检查Python后端
curl http://localhost:8000/health

# 检查Spring后端
curl http://localhost:8123/api/actuator/health

# 检查前端
curl http://localhost:3000
```

## 更新部署

### 更新代码

```bash
# 1. 在本地更新代码
git pull

# 2. 重新运行部署脚本
./deploy_docker.sh
```

### 仅更新特定服务

```bash
# 更新Python后端
docker-compose build python-backend
docker-compose up -d python-backend

# 更新Spring后端
docker-compose build spring-backend
docker-compose up -d spring-backend

# 更新前端
docker-compose build vue-frontend
docker-compose up -d vue-frontend
```

## 数据持久化

以下数据会持久化到宿主机：

- `./logs/` - 日志文件
- `./travel_agent.db` - SQLite数据库
- `./tmp/` - 临时文件

## 环境变量

可以通过 `.env` 文件或环境变量配置：

- `DASHSCOPE_API_KEY` - 通义千问API密钥
- `PYTHON_PORT` - Python后端端口
- `SPRING_PORT` - Spring Boot后端端口
- `VUE_PORT` - Vue前端端口
- `LOG_LEVEL` - 日志级别（默认: INFO）

## 注意事项

1. **端口冲突**: 脚本会自动检测端口冲突并分配备用端口，不会影响其他项目运行
2. **数据备份**: 定期备份 `travel_agent.db` 数据库文件
3. **资源限制**: 确保服务器有足够的资源（建议至少2GB内存）
4. **安全**: 生产环境建议修改默认密码和API密钥

## 支持

如有问题，请查看：
- 主 README.md
- DEPLOYMENT.md
- 项目 Issues

