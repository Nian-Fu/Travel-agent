<template>
  <div class="home-container">
    <!-- 背景装饰 -->
    <div class="bg-decoration">
      <div class="gradient-orb orb-1"></div>
      <div class="gradient-orb orb-2"></div>
      <div class="gradient-orb orb-3"></div>
      <div class="grid-pattern"></div>
      <div class="floating-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
      </div>
    </div>

    <!-- 顶部导航 -->
    <nav class="navbar">
      <div class="nav-brand">
        <div class="brand-icon">
          <svg viewBox="0 0 24 24" width="28" height="28" fill="currentColor">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
        </div>
        <span class="brand-text">AI智能体</span>
      </div>
      
      <!-- 导航入口 -->
      <div class="nav-links">
        <a class="nav-link travel-link" @click="navigateTo('/travel-assistant')">
          <span class="link-icon">🌍</span>
          <span>基于LangGraph的旅行多智能体协作</span>
        </a>
        <a class="nav-link master-link" @click="navigateTo('/love-master')">
          <span class="link-icon">📚</span>
          <span>基于Spring AI的RAG的旅游大师平台</span>
        </a>
        <a class="nav-link super-link" @click="navigateTo('/super-agent')">
          <span class="link-icon">🤖</span>
          <span>基于Spring AI的Tools工具调用智能体</span>
        </a>
      </div>
      
      <div class="nav-status">
        <div class="status-item" :class="{ active: springStatus === 'healthy' }">
          <span class="status-dot"></span>
          <span>Spring AI</span>
        </div>
        <div class="status-item" :class="{ active: pythonStatus === 'healthy' }">
          <span class="status-dot"></span>
          <span>Python</span>
        </div>
      </div>
    </nav>

    <!-- 主标题区 -->
    <header class="hero-section">
      <div class="hero-badge">
        <span class="badge-icon">🚀</span>
        <span>多智能体协作平台</span>
        <span class="badge-pulse"></span>
      </div>
      <h1 class="hero-title">
        <span class="title-line">AI 智能旅行</span>
        <span class="title-line gradient-text">超级助手</span>
      </h1>
      <p class="hero-subtitle">
        融合 <strong>Spring AI Alibaba</strong> 与 <strong>LangChain</strong> 双引擎<br/>
        为您提供智能旅行规划、机票酒店查询、景点推荐等全方位服务
      </p>
      <div class="hero-stats">
        <div class="stat-item">
          <span class="stat-value">3</span>
          <span class="stat-label">智能体</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <span class="stat-value">2</span>
          <span class="stat-label">后端引擎</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <span class="stat-value">10+</span>
          <span class="stat-label">工具能力</span>
        </div>
      </div>
      
      <!-- 快速入口按钮 -->
      <div class="quick-entry">
        <button class="entry-btn travel-btn" @click="navigateTo('/travel-assistant')">
          <span class="btn-icon">🌍</span>
          <span class="btn-text">基于LangGraph的旅行助手多智能体协作平台</span>
          <span class="btn-badge">LangChain</span>
        </button>
        <button class="entry-btn master-btn" @click="navigateTo('/love-master')">
          <span class="btn-icon">📚</span>
          <span class="btn-text">基于Spring AI的RAG知识增强的旅游大师平台</span>
          <span class="btn-badge">RAG</span>
        </button>
        <button class="entry-btn super-btn" @click="navigateTo('/super-agent')">
          <span class="btn-icon">🤖</span>
          <span class="btn-text">基于Spring AI的Tools工具调用的智能体平台</span>
          <span class="btn-badge">Tools</span>
        </button>
      </div>
    </header>

    <!-- 功能卡片区 -->
    <section class="cards-section">
      <div class="cards-grid">
        <!-- 携程式旅行助手 -->
        <div class="feature-card travel-card" @click="navigateTo('/travel-assistant')">
          <div class="card-glow"></div>
          <div class="card-header">
            <div class="card-icon">
              <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
              </svg>
            </div>
            <div class="card-badge">LangChain</div>
          </div>
          <div class="card-content">
            <h2 class="card-title">基于LangGraph的旅行助手多智能体协作平台</h2>
            <p class="card-desc">基于多智能体协作的智能旅行平台，支持机票、酒店、景点、行程规划等全方位服务</p>
            <ul class="card-features">
              <li><span class="feature-icon">✈️</span>机票查询</li>
              <li><span class="feature-icon">🏨</span>酒店预订</li>
              <li><span class="feature-icon">🎢</span>景点推荐</li>
              <li><span class="feature-icon">📋</span>行程规划</li>
            </ul>
          </div>
          <div class="card-action">
            <span>立即体验</span>
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
            </svg>
          </div>
        </div>

        <!-- AI 旅游大师 -->
        <div class="feature-card master-card" @click="navigateTo('/love-master')">
          <div class="card-glow"></div>
          <div class="card-header">
            <div class="card-icon">
              <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                <path d="M21 3H3c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h5l4 4 4-4h5c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-8 12.01h-2V14h2v1.01zM13 12h-2c0-3.11 3-2.75 3-5 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 2.5-3 2.75-3 5z"/>
              </svg>
            </div>
            <div class="card-badge spring">Spring AI</div>
          </div>
          <div class="card-content">
            <h2 class="card-title">基于Spring AI的RAG知识增强的旅游大师</h2>
            <p class="card-desc">基于 RAG 知识增强的专业旅游顾问，内置丰富的旅游知识库，提供专业旅游建议</p>
            <ul class="card-features">
              <li><span class="feature-icon">📚</span>知识增强</li>
              <li><span class="feature-icon">🎯</span>精准问答</li>
              <li><span class="feature-icon">💬</span>流式对话</li>
              <li><span class="feature-icon">🔍</span>智能检索</li>
            </ul>
          </div>
          <div class="card-action">
            <span>立即体验</span>
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
            </svg>
          </div>
        </div>

        <!-- AI 超级智能体 -->
        <div class="feature-card super-card" @click="navigateTo('/super-agent')">
          <div class="card-glow"></div>
          <div class="card-header">
            <div class="card-icon">
              <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                <path d="M20.5 11H19V7c0-1.1-.9-2-2-2h-4V3.5C13 2.12 11.88 1 10.5 1S8 2.12 8 3.5V5H4c-1.1 0-1.99.9-1.99 2v3.8H3.5c1.49 0 2.7 1.21 2.7 2.7s-1.21 2.7-2.7 2.7H2V20c0 1.1.9 2 2 2h3.8v-1.5c0-1.49 1.21-2.7 2.7-2.7 1.49 0 2.7 1.21 2.7 2.7V22H17c1.1 0 2-.9 2-2v-4h1.5c1.38 0 2.5-1.12 2.5-2.5S21.88 11 20.5 11z"/>
              </svg>
            </div>
            <div class="card-badge spring">Spring AI</div>
          </div>
          <div class="card-content">
            <h2 class="card-title">基于Spring AI的Tools工具调用的智能体</h2>
            <p class="card-desc">FuManus 全能智能体，支持网页搜索、文件操作、PDF生成等多种工具调用能力</p>
            <ul class="card-features">
              <li><span class="feature-icon">🔧</span>工具调用</li>
              <li><span class="feature-icon">🌐</span>网页搜索</li>
              <li><span class="feature-icon">📄</span>PDF生成</li>
              <li><span class="feature-icon">⚡</span>任务执行</li>
            </ul>
          </div>
          <div class="card-action">
            <span>立即体验</span>
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
            </svg>
          </div>
        </div>
      </div>
    </section>

    <!-- 技术架构展示 -->
    <section class="architecture-section">
      <div class="section-header">
        <h3 class="section-title">🏗️ 技术架构</h3>
        <p class="section-desc">融合 Java 与 Python 双后端的现代化 AI 应用架构</p>
      </div>
      
      <div class="arch-diagram">
        <!-- 用户层 -->
        <div class="arch-layer user-layer">
          <div class="layer-title">👤 用户层</div>
          <div class="arch-box user-box">
            <div class="box-icon">🖥️</div>
            <div class="box-content">
              <div class="box-title">Vue 3 Frontend</div>
              <div class="box-desc">Vite + Vue Router + Axios</div>
              <div class="box-tags">
                <span class="tag">响应式UI</span>
                <span class="tag">SSE流式</span>
                <span class="tag">热更新</span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 连接线 -->
        <div class="arch-connector">
          <div class="connector-line"></div>
          <div class="connector-label">HTTP / SSE</div>
          <div class="connector-line"></div>
        </div>
        
        <!-- 网关层 -->
        <div class="arch-layer gateway-layer">
          <div class="layer-title">🌐 API 网关层</div>
          <div class="gateway-boxes">
            <div class="arch-box api-box python-api">
              <div class="box-header">
                <span class="tech-badge python">Python</span>
                <span class="port">:8000</span>
              </div>
              <div class="box-title">FastAPI Server</div>
              <div class="box-endpoints">
                <div class="endpoint">/api/v1/travel/*</div>
                <div class="endpoint">/api/v1/health</div>
              </div>
            </div>
            <div class="arch-box api-box java-api">
              <div class="box-header">
                <span class="tech-badge java">Java</span>
                <span class="port">:8123</span>
              </div>
              <div class="box-title">Spring Boot Server</div>
              <div class="box-endpoints">
                <div class="endpoint">/ai/rag/*</div>
                <div class="endpoint">/ai/agent/*</div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 连接线 -->
        <div class="arch-connector">
          <div class="connector-line"></div>
          <div class="connector-label">Service Call</div>
          <div class="connector-line"></div>
        </div>
        
        <!-- 智能体层 -->
        <div class="arch-layer agent-layer">
          <div class="layer-title">🤖 智能体层</div>
          <div class="agent-boxes">
            <!-- Python 智能体 -->
            <div class="agent-group python-agents">
              <div class="group-title">LangChain Agents</div>
              <div class="agent-grid">
                <div class="agent-item">
                  <span class="agent-icon">🎯</span>
                  <span>Intent Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">✈️</span>
                  <span>Flight Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">🏨</span>
                  <span>Hotel Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">🎢</span>
                  <span>Attraction Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">📋</span>
                  <span>Itinerary Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">💰</span>
                  <span>Price Agent</span>
                </div>
              </div>
            </div>
            
            <!-- Java 智能体 -->
            <div class="agent-group java-agents">
              <div class="group-title">Spring AI Agents</div>
              <div class="agent-grid">
                <div class="agent-item">
                  <span class="agent-icon">📚</span>
                  <span>RAG Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">🔧</span>
                  <span>Tool Agent</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">🌐</span>
                  <span>Web Search</span>
                </div>
                <div class="agent-item">
                  <span class="agent-icon">📄</span>
                  <span>PDF Generator</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 连接线 -->
        <div class="arch-connector">
          <div class="connector-line"></div>
          <div class="connector-label">LLM API</div>
          <div class="connector-line"></div>
        </div>
        
        <!-- AI 模型层 -->
        <div class="arch-layer model-layer">
          <div class="layer-title">🧠 AI 模型层</div>
          <div class="model-boxes">
            <div class="arch-box model-box">
              <div class="model-logo">
                <span class="qwen-icon">🌟</span>
              </div>
              <div class="box-content">
                <div class="box-title">通义千问 Qwen</div>
                <div class="box-desc">阿里云大语言模型</div>
                <div class="model-features">
                  <div class="model-feature">
                    <span class="feature-name">qwen-turbo</span>
                    <span class="feature-desc">快速响应</span>
                  </div>
                  <div class="model-feature">
                    <span class="feature-name">qwen-plus</span>
                    <span class="feature-desc">深度理解</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 数据层 -->
        <div class="arch-layer data-layer">
          <div class="layer-title">💾 数据存储层</div>
          <div class="data-boxes">
            <div class="arch-box data-box">
              <div class="box-icon">📁</div>
              <div class="box-title">向量存储</div>
              <div class="box-desc">SimpleVectorStore</div>
            </div>
            <div class="arch-box data-box">
              <div class="box-icon">📝</div>
              <div class="box-title">文档库</div>
              <div class="box-desc">旅游知识 MD</div>
            </div>
            <div class="arch-box data-box">
              <div class="box-icon">🗂️</div>
              <div class="box-title">会话存储</div>
              <div class="box-desc">Kryo 序列化</div>
            </div>
            <div class="arch-box data-box">
              <div class="box-icon">📊</div>
              <div class="box-title">SQLite</div>
              <div class="box-desc">业务数据</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 技术栈详情 -->
    <section class="tech-stack-section">
      <div class="section-header">
        <h3 class="section-title">⚡ 技术栈</h3>
      </div>
      
      <div class="tech-stack-grid">
        <div class="tech-category">
          <div class="category-header python">
            <span class="category-icon">🐍</span>
            <span class="category-title">Python 后端</span>
          </div>
          <div class="tech-list">
            <div class="tech-item">
              <span class="tech-name">LangChain</span>
              <span class="tech-version">v0.1+</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">LangGraph</span>
              <span class="tech-version">工作流引擎</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">FastAPI</span>
              <span class="tech-version">异步框架</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Uvicorn</span>
              <span class="tech-version">ASGI 服务器</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">SQLAlchemy</span>
              <span class="tech-version">ORM</span>
            </div>
          </div>
        </div>
        
        <div class="tech-category">
          <div class="category-header java">
            <span class="category-icon">☕</span>
            <span class="category-title">Java 后端</span>
          </div>
          <div class="tech-list">
            <div class="tech-item">
              <span class="tech-name">Spring AI Alibaba</span>
              <span class="tech-version">v1.0+</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Spring Boot</span>
              <span class="tech-version">v3.x</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">RAG (检索增强)</span>
              <span class="tech-version">知识增强</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Tool Calling</span>
              <span class="tech-version">工具调用</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Knife4j</span>
              <span class="tech-version">API 文档</span>
            </div>
          </div>
        </div>
        
        <div class="tech-category">
          <div class="category-header vue">
            <span class="category-icon">💚</span>
            <span class="category-title">前端技术</span>
          </div>
          <div class="tech-list">
            <div class="tech-item">
              <span class="tech-name">Vue 3</span>
              <span class="tech-version">Composition API</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Vite</span>
              <span class="tech-version">构建工具</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Vue Router</span>
              <span class="tech-version">路由管理</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Axios</span>
              <span class="tech-version">HTTP 客户端</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">SSE</span>
              <span class="tech-version">流式传输</span>
            </div>
          </div>
        </div>
        
        <div class="tech-category">
          <div class="category-header ai">
            <span class="category-icon">🤖</span>
            <span class="category-title">AI 能力</span>
          </div>
          <div class="tech-list">
            <div class="tech-item">
              <span class="tech-name">通义千问 Qwen</span>
              <span class="tech-version">大语言模型</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">DashScope</span>
              <span class="tech-version">模型服务</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Embedding</span>
              <span class="tech-version">向量化</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Multi-Agent</span>
              <span class="tech-version">多智能体协作</span>
            </div>
            <div class="tech-item">
              <span class="tech-name">Intent Detection</span>
              <span class="tech-version">意图识别</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="footer">
      <div class="footer-content">
        <div class="footer-brand">
          <span class="footer-logo">🚀</span>
          <span>AI 智能体平台</span>
        </div>
        <p>基于 Spring AI Alibaba & LangChain 构建的多智能体协作系统</p>
        <div class="footer-links">
          <a href="http://localhost:8123/api/swagger-ui.html" target="_blank">
            <span class="link-icon">📖</span>
            Spring API 文档
          </a>
          <span class="divider">|</span>
          <a href="http://localhost:8000/docs" target="_blank">
            <span class="link-icon">📖</span>
            Python API 文档
          </a>
        </div>
        <div class="footer-copyright">© 2025 AI 智能体平台</div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { checkPythonHealth, checkSpringHealth } from '../api'

const router = useRouter()
const springStatus = ref('checking')
const pythonStatus = ref('checking')

const navigateTo = (path) => {
  router.push(path)
}

// 检查后端服务状态
const checkHealth = async () => {
  try {
    const spring = await checkSpringHealth()
    springStatus.value = spring.status === 'UP' || spring.status === 'healthy' ? 'healthy' : 'error'
  } catch {
    springStatus.value = 'error'
  }

  try {
    const python = await checkPythonHealth()
    pythonStatus.value = python.status === 'healthy' ? 'healthy' : 'error'
  } catch {
    pythonStatus.value = 'error'
  }
}

onMounted(() => {
  checkHealth()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;600;700&display=swap');

.home-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 50%, #161b22 100%);
  color: white;
  font-family: 'Inter', 'Noto Sans SC', sans-serif;
  position: relative;
  overflow-x: hidden;
}

/* 背景装饰 */
.bg-decoration {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.4;
}

.orb-1 {
  width: 700px;
  height: 700px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  top: -300px;
  right: -200px;
  animation: float 25s ease-in-out infinite;
}

.orb-2 {
  width: 600px;
  height: 600px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  bottom: -200px;
  left: -200px;
  animation: float 30s ease-in-out infinite reverse;
}

.orb-3 {
  width: 400px;
  height: 400px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  top: 40%;
  left: 25%;
  animation: float 20s ease-in-out infinite;
}

.floating-shapes .shape {
  position: absolute;
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 50%;
}

.shape-1 {
  width: 100px;
  height: 100px;
  top: 20%;
  right: 15%;
  animation: float 15s ease-in-out infinite;
}

.shape-2 {
  width: 60px;
  height: 60px;
  bottom: 30%;
  left: 10%;
  animation: float 18s ease-in-out infinite reverse;
}

.shape-3 {
  width: 80px;
  height: 80px;
  top: 60%;
  right: 25%;
  animation: float 12s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(30px, -30px) rotate(5deg); }
  50% { transform: translate(-20px, 20px) rotate(-5deg); }
  75% { transform: translate(20px, 30px) rotate(3deg); }
}

.grid-pattern {
  position: absolute;
  inset: 0;
  background-image: 
    linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
  background-size: 50px 50px;
}

/* 导航栏 */
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 48px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(10, 10, 15, 0.85);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255,255,255,0.06);
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.brand-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
}

.brand-text {
  font-size: 22px;
  font-weight: 700;
  background: linear-gradient(135deg, #fff, #b0b0b0);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.nav-status {
  display: flex;
  gap: 12px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 24px;
  font-size: 13px;
  font-weight: 500;
  color: rgba(255,255,255,0.5);
  transition: all 0.3s;
}

.status-item.active {
  color: #4ade80;
  border-color: rgba(74, 222, 128, 0.3);
  background: rgba(74, 222, 128, 0.1);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #f87171;
  transition: all 0.3s;
}

.status-item.active .status-dot {
  background: #4ade80;
  box-shadow: 0 0 12px #4ade80;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 导航链接 */
.nav-links {
  display: flex;
  gap: 8px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  color: rgba(255,255,255,0.8);
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid transparent;
}

.nav-link:hover {
  transform: translateY(-2px);
}

.travel-link:hover {
  background: rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
  color: #a5b4fc;
}

.master-link:hover {
  background: rgba(245, 87, 108, 0.15);
  border-color: rgba(245, 87, 108, 0.3);
  color: #f5a5b8;
}

.super-link:hover {
  background: rgba(79, 172, 254, 0.15);
  border-color: rgba(79, 172, 254, 0.3);
  color: #7fc5fe;
}

.link-icon {
  font-size: 16px;
}

/* 主标题区 */
.hero-section {
  text-align: center;
  padding: 120px 48px 40px;
  position: relative;
  z-index: 5;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 10px 24px;
  background: rgba(102, 126, 234, 0.15);
  border: 1px solid rgba(102, 126, 234, 0.3);
  border-radius: 30px;
  font-size: 14px;
  font-weight: 500;
  color: #a5b4fc;
  margin-bottom: 28px;
  position: relative;
}

.badge-icon {
  font-size: 18px;
}

.badge-pulse {
  position: absolute;
  right: 16px;
  width: 8px;
  height: 8px;
  background: #4ade80;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.hero-title {
  font-size: 60px;
  font-weight: 800;
  line-height: 1.15;
  margin-bottom: 28px;
  letter-spacing: -1px;
}

.title-line {
  display: block;
}

.gradient-text {
  background: linear-gradient(135deg, #667eea 0%, #f093fb 50%, #f5576c 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-size: 200% 200%;
  animation: gradient-shift 6s ease infinite;
}

@keyframes gradient-shift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.hero-subtitle {
  font-size: 18px;
  color: rgba(255,255,255,0.65);
  line-height: 1.8;
  max-width: 650px;
  margin: 0 auto 32px;
}

.hero-subtitle strong {
  color: #a5b4fc;
  font-weight: 600;
}

.hero-stats {
  display: inline-flex;
  align-items: center;
  gap: 32px;
  padding: 20px 40px;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 20px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-value {
  font-size: 32px;
  font-weight: 800;
  background: linear-gradient(135deg, #667eea, #f5576c);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.stat-label {
  font-size: 13px;
  color: rgba(255,255,255,0.5);
  font-weight: 500;
}

.stat-divider {
  width: 1px;
  height: 40px;
  background: rgba(255,255,255,0.1);
}

/* 快速入口按钮 */
.quick-entry {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 40px;
  margin-bottom: 220px;
  flex-wrap: wrap;
  position: relative;
  z-index: 3;
}

.entry-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 28px;
  border: none;
  border-radius: 16px;
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  color: white;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.entry-btn::before {
  content: '';
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s;
}

.entry-btn:hover::before {
  opacity: 1;
}

.entry-btn:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(0,0,0,0.3);
}

.travel-btn {
  background: linear-gradient(135deg, #667eea, #764ba2);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.35);
}

.travel-btn::before {
  background: linear-gradient(135deg, #7c8ff0, #8b5fb8);
}

.master-btn {
  background: linear-gradient(135deg, #f093fb, #f5576c);
  box-shadow: 0 8px 25px rgba(245, 87, 108, 0.35);
}

.master-btn::before {
  background: linear-gradient(135deg, #f5a5fc, #f7707f);
}

.super-btn {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.35);
}

.super-btn::before {
  background: linear-gradient(135deg, #6db9fe, #33f5fe);
}

.btn-icon {
  font-size: 22px;
}

.btn-text {
  position: relative;
  z-index: 1;
}

.btn-badge {
  font-size: 10px;
  font-weight: 700;
  padding: 4px 8px;
  background: rgba(255,255,255,0.2);
  border-radius: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* 功能卡片区 */
.cards-section {
  padding: 40px 48px;
  position: relative;
  z-index: 10;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
  max-width: 1400px;
  margin: 0 auto;
}

.feature-card {
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 24px;
  padding: 28px;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.card-glow {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.4s;
}

.travel-card .card-glow {
  background: radial-gradient(circle at 50% 0%, rgba(102, 126, 234, 0.2), transparent 60%);
}

.master-card .card-glow {
  background: radial-gradient(circle at 50% 0%, rgba(240, 147, 251, 0.2), transparent 60%);
}

.super-card .card-glow {
  background: radial-gradient(circle at 50% 0%, rgba(79, 172, 254, 0.2), transparent 60%);
}

.feature-card:hover {
  transform: translateY(-10px);
  border-color: rgba(255,255,255,0.15);
  box-shadow: 0 25px 60px rgba(0,0,0,0.4);
}

.feature-card:hover .card-glow {
  opacity: 1;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.travel-card .card-icon {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.master-card .card-icon {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.super-card .card-icon {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.card-content {
  position: relative;
  z-index: 2;
}

.card-badge {
  display: inline-block;
  padding: 5px 12px;
  background: rgba(102, 126, 234, 0.2);
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
  color: #a5b4fc;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.card-badge.spring {
  background: rgba(240, 147, 251, 0.2);
  color: #f5a5fc;
}

.card-title {
  font-size: 22px;
  font-weight: 700;
  margin-bottom: 10px;
}

.card-desc {
  font-size: 14px;
  color: rgba(255,255,255,0.55);
  line-height: 1.7;
  margin-bottom: 20px;
}

.card-features {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.card-features li {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: rgba(255,255,255,0.65);
}

.feature-icon {
  font-size: 15px;
}

.card-action {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid rgba(255,255,255,0.08);
  font-weight: 600;
  font-size: 14px;
  color: #a5b4fc;
  transition: all 0.3s;
}

.feature-card:hover .card-action {
  gap: 14px;
  color: white;
}

/* 技术架构区 */
.architecture-section {
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  padding: 280px 48px 60px;
  position: relative;
  z-index: 30 !important;
  margin-top: 250px !important;
  min-height: 200px;
}

.section-header {
  text-align: center;
  margin-bottom: 48px;
  margin-top: 40px;
  padding-top: 40px;
  position: relative;
  z-index: 15;
}

.architecture-section .section-header {
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  margin-top: 120px !important;
  margin-bottom: 60px !important;
  padding: 50px 24px 40px 24px !important;
  background: rgba(0, 0, 0, 0.4) !important;
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 16px;
  border: 2px solid rgba(102, 126, 234, 0.3) !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4), 0 0 40px rgba(102, 126, 234, 0.1);
  position: relative;
  z-index: 25;
  min-height: 120px;
}

.section-title {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #fff 0%, #e0e0e0 50%, #a0a0a0 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  position: relative;
  z-index: 20;
  text-shadow: 0 2px 10px rgba(255, 255, 255, 0.1);
}

.architecture-section .section-title {
  display: block !important;
  visibility: visible !important;
  font-size: 40px !important;
  margin-bottom: 20px !important;
  opacity: 1 !important;
  z-index: 30 !important;
}

.section-desc {
  font-size: 18px;
  color: rgba(255,255,255,0.9);
  position: relative;
  z-index: 20;
  line-height: 1.6;
}

.architecture-section .section-desc {
  display: block !important;
  visibility: visible !important;
  font-size: 18px !important;
  color: rgba(255,255,255,0.95) !important;
  font-weight: 500 !important;
  opacity: 1 !important;
  z-index: 30 !important;
}

.arch-diagram {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.arch-layer {
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 20px;
  padding: 24px;
}

.layer-title {
  font-size: 14px;
  font-weight: 600;
  color: rgba(255,255,255,0.7);
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.arch-connector {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 8px 0;
}

.connector-line {
  flex: 1;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.3), transparent);
}

.connector-label {
  font-size: 12px;
  font-weight: 500;
  color: rgba(255,255,255,0.4);
  padding: 6px 16px;
  background: rgba(102, 126, 234, 0.1);
  border-radius: 20px;
  font-family: 'JetBrains Mono', monospace;
}

/* 用户层 */
.user-layer {
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  position: relative;
  z-index: 15;
  margin-top: 40px;
  margin-bottom: 20px;
  padding-top: 20px;
}

.arch-box.user-box {
  display: flex !important;
  align-items: center;
  gap: 20px;
  background: rgba(255,255,255,0.05) !important;
  border: 1px solid rgba(102, 126, 234, 0.3) !important;
  border-radius: 16px;
  padding: 20px 24px;
  max-width: 500px;
  margin: 0 auto;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
  transition: all 0.3s ease;
}

.arch-box.user-box:hover {
  background: rgba(255,255,255,0.08) !important;
  border-color: rgba(102, 126, 234, 0.5) !important;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.25);
}

/* 兼容旧的.user-box选择器 */
.user-box {
  display: flex !important;
}

.box-icon {
  font-size: 36px;
}

.box-content {
  flex: 1;
}

.box-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 4px;
}

.box-desc {
  font-size: 13px;
  color: rgba(255,255,255,0.5);
  font-family: 'JetBrains Mono', monospace;
}

.box-tags {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}

.tag {
  font-size: 11px;
  padding: 4px 10px;
  background: rgba(102, 126, 234, 0.15);
  border-radius: 8px;
  color: #a5b4fc;
}

/* 网关层 */
.gateway-boxes {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.api-box {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
  padding: 20px;
}

.python-api {
  border-color: rgba(255, 217, 102, 0.3);
}

.java-api {
  border-color: rgba(246, 133, 17, 0.3);
}

.box-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.tech-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 6px;
  text-transform: uppercase;
}

.tech-badge.python {
  background: rgba(255, 217, 102, 0.2);
  color: #ffd966;
}

.tech-badge.java {
  background: rgba(246, 133, 17, 0.2);
  color: #f68511;
}

.port {
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  color: rgba(255,255,255,0.4);
}

.box-endpoints {
  margin-top: 12px;
}

.endpoint {
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  color: rgba(255,255,255,0.5);
  padding: 6px 10px;
  background: rgba(0,0,0,0.2);
  border-radius: 6px;
  margin-top: 6px;
}

/* 智能体层 */
.agent-boxes {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.agent-group {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
  padding: 20px;
}

.python-agents {
  border-color: rgba(102, 126, 234, 0.3);
}

.java-agents {
  border-color: rgba(240, 147, 251, 0.3);
}

.group-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 16px;
  color: rgba(255,255,255,0.8);
}

.agent-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.agent-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: rgba(255,255,255,0.65);
  padding: 8px 12px;
  background: rgba(255,255,255,0.03);
  border-radius: 10px;
}

.agent-icon {
  font-size: 16px;
}

/* 模型层 */
.model-boxes {
  display: flex;
  justify-content: center;
}

.model-box {
  display: flex;
  align-items: center;
  gap: 24px;
  background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 20px;
  padding: 24px 32px;
  max-width: 500px;
}

.model-logo {
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea, #f093fb);
  border-radius: 16px;
}

.qwen-icon {
  font-size: 32px;
}

.model-features {
  display: flex;
  gap: 16px;
  margin-top: 12px;
}

.model-feature {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.feature-name {
  font-size: 12px;
  font-family: 'JetBrains Mono', monospace;
  color: #a5b4fc;
}

.feature-desc {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
}

/* 数据层 */
.data-boxes {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.data-box {
  text-align: center;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px;
  padding: 20px 16px;
}

.data-box .box-icon {
  font-size: 28px;
  margin-bottom: 10px;
}

.data-box .box-title {
  font-size: 14px;
  margin-bottom: 4px;
}

.data-box .box-desc {
  font-size: 12px;
}

/* 技术栈详情 */
.tech-stack-section {
  padding: 60px 48px;
  position: relative;
  z-index: 10;
}

.tech-stack-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.tech-category {
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 20px;
  overflow: hidden;
}

.category-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 18px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.category-header.python {
  background: linear-gradient(135deg, rgba(255, 217, 102, 0.1), transparent);
}

.category-header.java {
  background: linear-gradient(135deg, rgba(246, 133, 17, 0.1), transparent);
}

.category-header.vue {
  background: linear-gradient(135deg, rgba(74, 222, 128, 0.1), transparent);
}

.category-header.ai {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), transparent);
}

.category-icon {
  font-size: 24px;
}

.category-title {
  font-size: 15px;
  font-weight: 600;
}

.tech-list {
  padding: 16px;
}

.tech-list .tech-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 14px;
  border-radius: 10px;
  transition: background 0.2s;
}

.tech-list .tech-item:hover {
  background: rgba(255,255,255,0.03);
}

.tech-name {
  font-size: 13px;
  font-weight: 500;
}

.tech-version {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
  font-family: 'JetBrains Mono', monospace;
}

/* 页脚 */
.footer {
  padding: 50px 48px;
  text-align: center;
  position: relative;
  z-index: 10;
  border-top: 1px solid rgba(255,255,255,0.05);
  background: rgba(0,0,0,0.2);
}

.footer-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 12px;
}

.footer-logo {
  font-size: 24px;
}

.footer-content p {
  color: rgba(255,255,255,0.45);
  font-size: 14px;
  margin-bottom: 20px;
}

.footer-links {
  display: flex;
  justify-content: center;
  gap: 20px;
  font-size: 13px;
  margin-bottom: 20px;
}

.footer-links a {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #a5b4fc;
  text-decoration: none;
  padding: 8px 16px;
  background: rgba(102, 126, 234, 0.1);
  border-radius: 20px;
  transition: all 0.3s;
}

.footer-links a:hover {
  color: white;
  background: rgba(102, 126, 234, 0.2);
}

.link-icon {
  font-size: 14px;
}

.divider {
  color: rgba(255,255,255,0.2);
  display: none;
}

.footer-copyright {
  font-size: 12px;
  color: rgba(255,255,255,0.3);
}

/* 响应式 */
@media (max-width: 1200px) {
  .cards-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .tech-stack-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .data-boxes {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 1100px) {
  .nav-link span:not(.link-icon) {
    display: none;
  }
  
  .nav-link {
    padding: 10px 12px;
  }
}

@media (max-width: 900px) {
  .gateway-boxes,
  .agent-boxes {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .navbar {
    padding: 12px 16px;
  }

  .nav-links {
    display: none;
  }

  .nav-status {
    display: none;
  }

  .hero-section {
    padding: 100px 24px 30px;
  }

  .hero-title {
    font-size: 38px;
  }

  .hero-subtitle {
    font-size: 15px;
  }

  .hero-stats {
    flex-direction: column;
    gap: 16px;
    padding: 24px 32px;
  }

  .stat-divider {
    width: 60px;
    height: 1px;
  }

  .quick-entry {
    flex-direction: column;
    align-items: center;
    gap: 14px;
    margin-top: 32px;
  }

  .entry-btn {
    width: 100%;
    max-width: 300px;
    justify-content: center;
    padding: 14px 24px;
  }

  .cards-section,
  .tech-stack-section {
    padding: 30px 24px;
  }

  .architecture-section {
    padding: 120px 24px 40px !important;
    margin-top: 80px !important;
    display: block !important;
    visibility: visible !important;
  }

  .architecture-section .section-header {
    margin-top: 40px !important;
    padding-top: 40px !important;
    display: block !important;
    visibility: visible !important;
  }

  .cards-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .tech-stack-grid {
    grid-template-columns: 1fr;
  }

  .data-boxes {
    grid-template-columns: 1fr 1fr;
  }

  .footer {
    padding: 40px 24px;
  }

  .footer-links {
    flex-direction: column;
    gap: 12px;
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: 30px;
  }

  .card-features {
    grid-template-columns: 1fr;
  }

  .agent-grid {
    grid-template-columns: 1fr;
  }

  .data-boxes {
    grid-template-columns: 1fr;
  }

  .model-box {
    flex-direction: column;
    text-align: center;
  }

  .model-features {
    justify-content: center;
  }
}
</style>
