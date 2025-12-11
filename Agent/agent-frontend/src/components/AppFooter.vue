<template>
  <footer class="app-footer">
    <div class="footer-content">
      <div class="footer-section">
        <div class="footer-logo">
          <div class="logo-icon">🤖</div>
          <h3>付念AI超级智能体开发资料</h3>
          <p class="logo-desc">基于 LangChain & Spring AI 的多智能体平台</p>
        </div>
        <div class="footer-links">
          <a href="https://rdsnext.console.aliyun.com/detail/rm-cn-6gt4byjj5000ex/basicInfo?region=cn-hangzhou" target="_blank">
            <span class="link-icon">☁️</span>
            <span>阿里云RDS</span>
          </a>
          <a href="https://help.aliyun.com/zh/model-studio/what-is-model-studio?spm=a2c4g.11174283.0.i1" target="_blank">
            <span class="link-icon">🔧</span>
            <span>阿里云MCP</span>
          </a>
        </div>
      </div>

      <div class="footer-section">
        <h4>技术栈</h4>
        <div class="footer-links">
          <a href="https://cloud.weixin.qq.com/cloudrun/service" target="_blank">
            <span class="link-icon">🚀</span>
            <span>微信云托管</span>
          </a>
          <a href="https://docs.spring.io/spring-ai/reference/api/chat/comparison.html" target="_blank">
            <span class="link-icon">☕</span>
            <span>Spring AI</span>
          </a>
          <a href="https://python.langchain.com/" target="_blank">
            <span class="link-icon">🐍</span>
            <span>LangChain</span>
          </a>
          <a href="https://js.langchain.com/docs/langgraph" target="_blank">
            <span class="link-icon">🔄</span>
            <span>LangGraph</span>
          </a>
        </div>
      </div>

      <div class="footer-section">
        <h4>服务状态</h4>
        <div class="status-list">
          <div class="status-item">
            <span class="status-dot" :class="pythonStatus"></span>
            <span class="status-label">Python 后端</span>
            <span class="status-text">{{ pythonStatusText }}</span>
          </div>
          <div class="status-item">
            <span class="status-dot" :class="springStatus"></span>
            <span class="status-label">Spring AI</span>
            <span class="status-text">{{ springStatusText }}</span>
          </div>
        </div>
        <div class="footer-links" style="margin-top: 12px;">
          <a href="http://localhost:8000/docs" target="_blank" class="api-link">
            <span class="link-icon">📚</span>
            <span>API 文档</span>
          </a>
          <a href="http://localhost:8000/api/v1/metrics" target="_blank" class="api-link">
            <span class="link-icon">📊</span>
            <span>性能指标</span>
          </a>
        </div>
      </div>

      <div class="footer-section">
        <h4>联系我们</h4>
        <div class="footer-links">
          <a href="https://blog.csdn.net/weixin_44262492?type=blog" target="_blank">
            <span class="link-icon">📝</span>
            <span>技术博客</span>
          </a>
          <a href="https://blog.csdn.net/weixin_44262492?type=blog" target="_blank">
            <span class="link-icon">👤</span>
            <span>站长：付念</span>
          </a>
        </div>
      </div>
    </div>

    <div class="footer-bottom">
      <p>© {{ currentYear }} 付念AI超级智能体应用平台 - 让AI为你服务</p>
      <div class="footer-badges">
        <span class="badge">LangChain</span>
        <span class="badge">Spring AI</span>
        <span class="badge">Vue 3</span>
        <span class="badge">FastAPI</span>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { checkPythonHealth, checkSpringHealth } from '../api'

// 计算当前年份
const currentYear = computed(() => new Date().getFullYear())

// 服务状态
const pythonStatus = ref('checking')
const springStatus = ref('checking')
const pythonStatusText = ref('检查中...')
const springStatusText = ref('检查中...')

// 检查服务状态
const checkServices = async () => {
  // 检查Python后端
  try {
    const pythonHealth = await checkPythonHealth()
    if (pythonHealth.status === 'healthy') {
      pythonStatus.value = 'online'
      pythonStatusText.value = '运行中'
    } else {
      pythonStatus.value = 'offline'
      pythonStatusText.value = '异常'
    }
  } catch {
    pythonStatus.value = 'offline'
    pythonStatusText.value = '未连接'
  }

  // 检查Spring AI后端
  try {
    const springHealth = await checkSpringHealth()
    if (springHealth.status === 'UP' || springHealth.status === 'healthy') {
      springStatus.value = 'online'
      springStatusText.value = '运行中'
    } else {
      springStatus.value = 'offline'
      springStatusText.value = '异常'
    }
  } catch {
    springStatus.value = 'offline'
    springStatusText.value = '未连接'
  }
}

onMounted(() => {
  checkServices()
  // 每30秒检查一次
  setInterval(checkServices, 30000)
})
</script>

<style scoped>
.app-footer {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 50px 0 20px;
  color: rgba(255, 255, 255, 0.9);
  width: 100%;
  margin-top: auto;
  position: relative;
  z-index: 2;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 30px;
  padding: 0 20px;
}

.footer-section {
  margin-bottom: 30px;
}

.footer-logo {
  margin-bottom: 20px;
}

.logo-icon {
  font-size: 2.5rem;
  margin-bottom: 10px;
  display: inline-block;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.footer-logo h3 {
  font-size: 1.3rem;
  margin-bottom: 8px;
  color: white;
  font-weight: 600;
}

.logo-desc {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.8);
  margin: 0;
}

.footer-section h4 {
  font-size: 1.1rem;
  margin-bottom: 16px;
  color: white;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}

.footer-section h4::before {
  content: '';
  width: 4px;
  height: 16px;
  background: white;
  border-radius: 2px;
}

.footer-links {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.footer-links a {
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
  transition: all 0.3s ease;
  padding: 6px 0;
  font-size: 0.95rem;
}

.footer-links a:hover {
  color: white;
  transform: translateX(5px);
}

.link-icon {
  font-size: 1.1rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
}

/* 服务状态 */
.status-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 12px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  backdrop-filter: blur(10px);
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
  animation: pulse 2s infinite;
}

.status-dot.online {
  background: #10b981;
  box-shadow: 0 0 8px rgba(16, 185, 129, 0.5);
}

.status-dot.offline {
  background: #ef4444;
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.5);
}

.status-dot.checking {
  background: #fbbf24;
  box-shadow: 0 0 8px rgba(251, 191, 36, 0.5);
}

.status-label {
  flex: 1;
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.9);
  font-weight: 500;
}

.status-text {
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.7);
}

.api-link {
  background: rgba(255, 255, 255, 0.1);
  padding: 8px 12px;
  border-radius: 6px;
  backdrop-filter: blur(10px);
}

.api-link:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(0);
}

.qrcode {
  display: flex;
  align-items: center;
}

.qrcode-container {
  text-align: center;
}

.qrcode-placeholder {
  width: 90px;
  height: 90px;
  background-color: #f5f5f5;
  margin: 0 auto 10px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
}

.qrcode-placeholder:after {
  content: '🤖';
}

.footer-bottom {
  text-align: center;
  padding-top: 30px;
  margin-top: 30px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
}

.footer-bottom p {
  margin-bottom: 12px;
}

.footer-badges {
  display: flex;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 12px;
}

.badge {
  padding: 4px 12px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 500;
  color: white;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.badge:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .footer-content {
    flex-direction: column;
  }

  .footer-section {
    width: 100%;
    margin-bottom: 20px;
    padding: 0;
  }
}

@media (max-width: 480px) {
  .app-footer {
    padding: 30px 0 15px;
  }

  .footer-section h4 {
    font-size: 0.95rem;
  }

  .footer-links a {
    font-size: 0.9rem;
  }

  .qrcode-placeholder {
    width: 80px;
    height: 80px;
  }
}
</style>
