<template>
  <div class="super-agent-container">
    <!-- 顶部导航 -->
    <div class="header">
      <div class="back-button" @click="goBack">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
          <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
        </svg>
        <span>返回</span>
      </div>
      <h1 class="title">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" class="title-icon">
          <path d="M20.5 11H19V7c0-1.1-.9-2-2-2h-4V3.5C13 2.12 11.88 1 10.5 1S8 2.12 8 3.5V5H4c-1.1 0-1.99.9-1.99 2v3.8H3.5c1.49 0 2.7 1.21 2.7 2.7s-1.21 2.7-2.7 2.7H2V20c0 1.1.9 2 2 2h3.8v-1.5c0-1.49 1.21-2.7 2.7-2.7 1.49 0 2.7 1.21 2.7 2.7V22H17c1.1 0 2-.9 2-2v-4h1.5c1.38 0 2.5-1.12 2.5-2.5S21.88 11 20.5 11z"/>
        </svg>
        基于Spring AI的Tools工具调用的智能体平台
      </h1>
      <div class="status-badge" :class="connectionStatus">
        <span class="status-dot"></span>
        <span>{{ connectionStatus === 'connecting' ? '思考中...' : 'FuManus' }}</span>
      </div>
    </div>

    <!-- 工具提示 -->
    <div class="tools-bar">
      <div class="tool-item">
        <span class="tool-icon">🔍</span>
        <span>网页搜索</span>
      </div>
      <div class="tool-item">
        <span class="tool-icon">📄</span>
        <span>PDF生成</span>
      </div>
      <div class="tool-item">
        <span class="tool-icon">💾</span>
        <span>文件操作</span>
      </div>
      <div class="tool-item">
        <span class="tool-icon">🖥️</span>
        <span>终端命令</span>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 聊天区域 -->
      <div class="chat-area">
        <div class="messages-container" ref="messagesContainer">
          <!-- 消息列表 -->
          <div v-for="(msg, index) in messages" :key="index" class="message-wrapper">
            <!-- AI 消息 -->
            <div v-if="!msg.isUser" class="message ai-message" :class="msg.type">
              <div class="avatar ai-avatar">
                <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M20.5 11H19V7c0-1.1-.9-2-2-2h-4V3.5C13 2.12 11.88 1 10.5 1S8 2.12 8 3.5V5H4c-1.1 0-1.99.9-1.99 2v3.8H3.5c1.49 0 2.7 1.21 2.7 2.7s-1.21 2.7-2.7 2.7H2V20c0 1.1.9 2 2 2h3.8v-1.5c0-1.49 1.21-2.7 2.7-2.7 1.49 0 2.7 1.21 2.7 2.7V22H17c1.1 0 2-.9 2-2v-4h1.5c1.38 0 2.5-1.12 2.5-2.5S21.88 11 20.5 11z"/>
                </svg>
              </div>
              <div class="message-content">
                <div class="message-bubble ai-bubble">
                  <div class="message-text" v-html="formatMessage(msg.content)"></div>
                </div>
                <div class="message-time">{{ formatTime(msg.time) }}</div>
                <!-- 推荐提示词 - 每条 AI 消息完成后都显示推荐提示词 -->
                <div v-if="!msg.isUser && isLastAiMessage(index) && msg.suggestions && msg.suggestions.length > 0" class="suggestions">
                  <div 
                    v-for="(suggestion, sIndex) in msg.suggestions" 
                    :key="`${index}-${sIndex}`" 
                    class="suggestion-chip"
                    @click="sendQuickQuery(suggestion)"
                  >
                    <span class="suggestion-icon">💡</span>
                    <span class="suggestion-text">{{ suggestion }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 用户消息 -->
            <div v-else class="message user-message">
              <div class="message-content">
                <div class="message-bubble user-bubble">
                  <div class="message-text">{{ msg.content }}</div>
                </div>
                <div class="message-time">{{ formatTime(msg.time) }}</div>
              </div>
              <div class="avatar user-avatar">
                <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                </svg>
              </div>
            </div>
          </div>

          <!-- 思考中动画 -->
          <div v-if="connectionStatus === 'connecting'" class="message ai-message thinking">
            <div class="avatar ai-avatar">
              <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                <path d="M20.5 11H19V7c0-1.1-.9-2-2-2h-4V3.5C13 2.12 11.88 1 10.5 1S8 2.12 8 3.5V5H4c-1.1 0-1.99.9-1.99 2v3.8H3.5c1.49 0 2.7 1.21 2.7 2.7s-1.21 2.7-2.7 2.7H2V20c0 1.1.9 2 2 2h3.8v-1.5c0-1.49 1.21-2.7 2.7-2.7 1.49 0 2.7 1.21 2.7 2.7V22H17c1.1 0 2-.9 2-2v-4h1.5c1.38 0 2.5-1.12 2.5-2.5S21.88 11 20.5 11z"/>
              </svg>
            </div>
            <div class="message-content">
              <div class="message-bubble ai-bubble">
                <div class="thinking-animation">
                  <span class="dot"></span>
                  <span class="dot"></span>
                  <span class="dot"></span>
                  <span class="thinking-text">正在思考并调用工具...</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-wrapper">
          <textarea
            v-model="inputMessage"
            @keydown.enter.exact.prevent="sendMessage"
            @input="autoResizeInput"
            placeholder="输入任务，如：帮我搜索最新的AI新闻并生成PDF报告..."
            class="input-field"
            :disabled="connectionStatus === 'connecting'"
            rows="1"
            ref="inputField"
          ></textarea>
          <button 
            class="send-btn" 
            @click="sendMessage"
            :disabled="!inputMessage.trim() || connectionStatus === 'connecting'"
          >
            <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </button>
        </div>
        <div class="input-hint">
          按 Enter 发送 · 支持工具调用 · Spring AI 后端 (端口 8123)
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useHead } from '@vueuse/head'
import { chatWithManus } from '../api'

useHead({
  title: 'AI 超级智能体 - AI 智能体平台',
  meta: [
    { name: 'description', content: 'FuManus 全能智能体，支持网页搜索、文件操作、PDF生成等多种工具调用' }
  ]
})

const router = useRouter()
const messages = ref([])
const inputMessage = ref('')
const connectionStatus = ref('disconnected')
const messagesContainer = ref(null)
const inputField = ref(null)
let eventSource = null

// 格式化消息
const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/### (.*?)(<br>|$)/g, '<h4 style="margin: 10px 0 6px; color: #4facfe;">$1</h4>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code style="background: #f0f0f0; padding: 2px 6px; border-radius: 4px; font-size: 13px;">$1</code>')
}

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 添加消息
const addMessage = (content, isUser, type = '', suggestions = null) => {
  messages.value.push({
    content,
    isUser,
    type,
    time: Date.now(),
    suggestions: suggestions
  })
  scrollToBottom()
}

// 发送快捷查询
const sendQuickQuery = (query) => {
  inputMessage.value = query
  sendMessage()
}

// 判断是否是最后一条 AI 消息且不在加载中
const isLastAiMessage = (index) => {
  // 如果正在连接中，不显示推荐提示词
  if (connectionStatus.value === 'connecting') {
    return false
  }
  
  // 找到最后一条 AI 消息的索引
  let lastAiIndex = -1
  for (let i = messages.value.length - 1; i >= 0; i--) {
    if (!messages.value[i].isUser) {
      lastAiIndex = i
      break
    }
  }
  
  // 如果当前消息是最后一条 AI 消息，且不是空消息，则显示推荐提示词
  return index === lastAiIndex && lastAiIndex >= 0 && messages.value[index].content
}

// 根据用户查询和 AI 回答内容智能生成推荐提示词
const generateSuggestions = (userQuery, aiResponse = '') => {
  const combined = (userQuery + ' ' + aiResponse).toLowerCase()
  let suggestions = []
  
  if (combined.includes('搜索') || combined.includes('查找') || combined.includes('查询')) {
    suggestions = ['把搜索结果整理成文档', '生成一份PDF报告', '继续深入搜索更多信息']
  } else if (combined.includes('pdf') || combined.includes('文档') || combined.includes('报告')) {
    suggestions = ['帮我保存这个文件', '调整文档的格式', '生成一份其他主题的报告']
  } else if (combined.includes('文件') || combined.includes('下载') || combined.includes('图片')) {
    suggestions = ['查看文件内容', '把文件转换成其他格式', '帮我整理这些文件']
  } else if (combined.includes('代码') || combined.includes('程序') || combined.includes('开发')) {
    suggestions = ['帮我解释这段代码', '优化这段代码', '帮我写一个类似的程序']
  } else if (combined.includes('旅游') || combined.includes('景点') || combined.includes('旅行')) {
    suggestions = ['生成一份详细的旅游攻略PDF', '搜索当地美食推荐', '帮我规划详细行程']
  } else if (combined.includes('天气') || combined.includes('气象')) {
    suggestions = ['明天的天气怎么样？', '本周天气预报', '适合出行吗？']
  } else if (combined.includes('新闻') || combined.includes('热点') || combined.includes('资讯')) {
    suggestions = ['搜索更多相关新闻', '整理成新闻摘要', '分析这个话题的趋势']
  } else {
    // 默认通用提示词
    suggestions = ['帮我搜索最新的资讯', '生成一份PDF报告', '帮我整理一些资料']
  }
  
  // 确保返回最多3条
  return suggestions.slice(0, 3)
}

// 发送消息
const sendMessage = () => {
  const message = inputMessage.value.trim()
  if (!message || connectionStatus.value === 'connecting') return

  addMessage(message, true, 'user-question')
  inputMessage.value = ''

  // 关闭之前的连接
  if (eventSource) {
    eventSource.close()
  }

  connectionStatus.value = 'connecting'

  // 消息缓冲
  let messageBuffer = []
  let lastBubbleTime = Date.now()
  let isFirstResponse = true
  const chineseEndPunctuation = ['。', '！', '？', '…', '\n']
  const minBubbleInterval = 600

  // 创建气泡
  const createBubble = (content, type = 'ai-answer') => {
    if (!content.trim()) return

    const now = Date.now()
    const timeSinceLastBubble = now - lastBubbleTime

    if (isFirstResponse) {
      addMessage(content, false, type)
      isFirstResponse = false
    } else if (timeSinceLastBubble < minBubbleInterval) {
      setTimeout(() => {
        addMessage(content, false, type)
      }, minBubbleInterval - timeSinceLastBubble)
    } else {
      addMessage(content, false, type)
    }

    lastBubbleTime = now
    messageBuffer = []
  }

  eventSource = chatWithManus(message)

  eventSource.onmessage = (event) => {
    const data = event.data

    if (data && data !== '[DONE]') {
      messageBuffer.push(data)
      const combinedText = messageBuffer.join('')
      const lastChar = data.charAt(data.length - 1)
      const hasCompleteSentence = chineseEndPunctuation.includes(lastChar) || data.includes('\n\n')
      const isLongEnough = combinedText.length > 50

      if (hasCompleteSentence || isLongEnough) {
        createBubble(combinedText)
      }
    }

    if (data === '[DONE]') {
      if (messageBuffer.length > 0) {
        createBubble(messageBuffer.join(''), 'ai-final')
      }
      // 根据用户问题和 AI 回答内容生成推荐提示词
      if (messages.value.length > 0) {
        const lastMsg = messages.value[messages.value.length - 1]
        if (!lastMsg.isUser) {
          // 收集当前对话中所有 AI 回复内容（只收集最近的几条）
          const recentAiMessages = messages.value
            .filter(m => !m.isUser && m.content)
            .slice(-3) // 只取最近的3条 AI 消息
          const allAiContent = recentAiMessages.map(m => m.content).join(' ')
          // 生成推荐提示词
          const suggestions = generateSuggestions(message, allAiContent)
          lastMsg.suggestions = suggestions
          // 强制触发响应式更新
          nextTick(() => {
            scrollToBottom()
          })
        }
      }
      connectionStatus.value = 'disconnected'
      eventSource.close()
    }
  }

  eventSource.onerror = (error) => {
    console.error('SSE Error:', error)
    connectionStatus.value = 'error'
    if (messageBuffer.length > 0) {
      createBubble(messageBuffer.join(''), 'ai-error')
    } else {
      addMessage('抱歉，连接出现问题，请确保 Spring AI 后端服务 (端口 8123) 已启动。', false, 'ai-error')
    }
    eventSource.close()
  }
}

// 返回首页
const goBack = () => {
  router.push('/')
}

// 自动调整输入框高度
const autoResizeInput = () => {
  const textarea = inputField.value
  if (textarea) {
    textarea.style.height = 'auto'
    textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px'
  }
}

// 监听消息变化
watch(() => messages.value.length, scrollToBottom)

// 监听输入内容变化
watch(inputMessage, () => {
  nextTick(autoResizeInput)
})

onMounted(() => {
  // 欢迎消息带默认推荐提示词
  addMessage(
    '你好，我是 FuManus 超级智能体。我可以调用多种工具来完成复杂任务，包括：网页搜索、PDF生成、文件操作、终端命令等。请告诉我您需要完成什么任务？', 
    false, 
    '',
    ['帮我搜索最新的科技新闻', '生成一份旅游攻略PDF', '查询今天的天气情况']
  )
})

onBeforeUnmount(() => {
  if (eventSource) {
    eventSource.close()
  }
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;600;700&display=swap');

.super-agent-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  font-family: 'Noto Sans SC', sans-serif;
  position: fixed;
  top: 0;
  left: 0;
  overflow: hidden;
}

/* 顶部导航 */
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-shrink: 0;
}

.back-button {
  display: flex;
  align-items: center;
  gap: 6px;
  color: white;
  cursor: pointer;
  font-size: 14px;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.2s;
}

.back-button:hover {
  background: rgba(255, 255, 255, 0.15);
}

.title {
  display: flex;
  align-items: center;
  gap: 10px;
  color: white;
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.status-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 20px;
  font-size: 12px;
  color: white;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #4ade80;
}

.status-badge.connecting .status-dot {
  background: #fbbf24;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 工具栏 */
.tools-bar {
  display: flex;
  gap: 10px;
  padding: 10px 24px;
  background: rgba(255, 255, 255, 0.05);
  overflow-x: auto;
  flex-shrink: 0;
}

.tools-bar::-webkit-scrollbar {
  display: none;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 14px;
  color: white;
  font-size: 12px;
  white-space: nowrap;
}

.tool-icon {
  font-size: 14px;
}

/* 主内容区 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 0;
}

/* 聊天区域 */
.chat-area {
  flex: 1;
  overflow: hidden;
  position: relative;
  min-height: 0;
}

.messages-container {
  position: absolute;
  inset: 0;
  overflow-y: auto;
  padding: 20px 24px;
  scroll-behavior: smooth;
}

/* 消息样式 */
.message-wrapper {
  margin-bottom: 20px;
}

.message {
  display: flex;
  gap: 8px;
  max-width: 85%;
  animation: fadeIn 0.3s ease-out;
  align-items: flex-start;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.user-message {
  margin-left: auto;
  flex-direction: row-reverse;
}

.user-message .message-content {
  flex: none;
  max-width: calc(100% - 40px);
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}

.avatar svg {
  width: 18px;
  height: 18px;
}

.ai-avatar {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(79, 172, 254, 0.3);
}

.user-avatar {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(245, 87, 108, 0.3);
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
  max-width: calc(100% - 40px);
}

.ai-message .message-content {
  flex: 1;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 18px;
  max-width: 100%;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.ai-bubble {
  background: white;
  color: #333;
  border-top-left-radius: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  text-align: left;
}

.user-bubble {
  background: rgba(255, 255, 255, 0.95);
  color: #333;
  border-top-right-radius: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.message-text {
  font-size: 14px;
  line-height: 1.7;
  text-align: left;
  white-space: pre-wrap;
  word-break: break-word;
}

.message-time {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 4px;
}

.user-message .message-time {
  text-align: right;
}

/* 推荐提示词 */
.suggestions {
  display: flex !important;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
  padding: 12px 0 4px;
}

.suggestion-chip {
  display: inline-flex !important;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: white;
  border: 1px solid rgba(79, 172, 254, 0.3);
  border-radius: 20px;
  font-size: 13px;
  color: #555;
  cursor: pointer;
  transition: all 0.25s ease;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.suggestion-chip:hover {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(79, 172, 254, 0.35);
}

.suggestion-chip:hover .suggestion-icon {
  transform: scale(1.1);
}

.suggestion-text {
  font-weight: 500;
}

.suggestion-icon {
  font-size: 15px;
  transition: transform 0.2s;
}

/* 思考动画 */
.thinking-animation {
  display: flex;
  align-items: center;
  gap: 6px;
}

.thinking-animation .dot {
  width: 8px;
  height: 8px;
  background: #4facfe;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.thinking-animation .dot:nth-child(1) { animation-delay: -0.32s; }
.thinking-animation .dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.thinking-text {
  font-size: 12px;
  color: #666;
  margin-left: 8px;
}

/* 输入区域 */
.input-area {
  padding: 12px 24px 20px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  flex-shrink: 0;
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-field {
  flex: 1;
  padding: 12px 16px;
  border: none;
  border-radius: 20px;
  background: white;
  font-size: 14px;
  resize: none;
  outline: none;
  min-height: 44px;
  max-height: 150px;
  font-family: inherit;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  color: #333;
  caret-color: #4facfe;
  line-height: 1.5;
  overflow-y: auto;
  transition: height 0.1s ease;
}

.input-field::placeholder {
  color: #999;
}

.input-field:focus {
  box-shadow: 0 4px 20px rgba(79, 172, 254, 0.3);
}

.input-field::-webkit-scrollbar {
  width: 4px;
}

.input-field::-webkit-scrollbar-thumb {
  background: rgba(79, 172, 254, 0.3);
  border-radius: 2px;
}

.send-btn {
  width: 46px;
  height: 46px;
  border: none;
  border-radius: 50%;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4);
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.input-hint {
  text-align: center;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.6);
  margin-top: 8px;
}

/* 响应式 */
@media (max-width: 768px) {
  .header {
    padding: 10px 16px;
  }

  .title {
    font-size: 16px;
  }

  .status-badge {
    display: none;
  }

  .tools-bar {
    padding: 8px 16px;
  }

  .messages-container {
    padding: 16px;
  }

  .message {
    max-width: 88%;
  }

  .input-area {
    padding: 10px 16px 16px;
  }
}

@media (max-width: 480px) {
  .avatar {
    width: 32px;
    height: 32px;
  }

  .message-bubble {
    padding: 10px 14px;
  }

  .message-text {
    font-size: 13px;
  }
}
</style>
