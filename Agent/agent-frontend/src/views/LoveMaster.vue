<template>
  <div class="love-master-container">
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
          <path d="M21 3H3c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h5l4 4 4-4h5c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-8 12.01h-2V14h2v1.01zM13 12h-2c0-3.11 3-2.75 3-5 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 2.5-3 2.75-3 5z"/>
        </svg>
        基于Spring AI的RAG知识增强的旅游大师平台
      </h1>
      <div class="chat-info">
        <span class="chat-id-label">会话</span>
        <span class="chat-id-value">{{ chatId.slice(-6) }}</span>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 聊天区域 -->
      <div class="chat-area">
        <div class="messages-container" ref="messagesContainer">
          <!-- 快捷提示 -->
          <div v-if="messages.length === 1" class="welcome-tips">
            <div class="tip-card" @click="sendQuickQuery('推荐一些北京的必去景点')">
              <span class="tip-icon">🏛️</span>
              <span class="tip-text">推荐北京景点</span>
            </div>
            <div class="tip-card" @click="sendQuickQuery('日本旅游需要注意什么')">
              <span class="tip-icon">🗾</span>
              <span class="tip-text">日本旅游攻略</span>
            </div>
            <div class="tip-card" @click="sendQuickQuery('美国自驾游路线推荐')">
              <span class="tip-icon">🚗</span>
              <span class="tip-text">美国自驾路线</span>
            </div>
          </div>

          <!-- 消息列表 -->
          <div v-for="(msg, index) in messages" :key="index" class="message-wrapper">
            <!-- AI 消息 -->
            <div v-if="!msg.isUser" class="message ai-message">
              <div class="avatar ai-avatar">
                <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M21 3H3c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h5l4 4 4-4h5c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-8 12.01h-2V14h2v1.01zM13 12h-2c0-3.11 3-2.75 3-5 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 2.5-3 2.75-3 5z"/>
                </svg>
              </div>
              <div class="message-content">
                <div class="message-bubble ai-bubble">
                  <div class="message-text" v-html="formatMessage(msg.content)">
                  </div>
                  <span v-if="connectionStatus === 'connecting' && index === messages.length - 1" class="typing-cursor">▋</span>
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
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-wrapper">
          <textarea
            v-model="inputMessage"
            @keydown.enter.exact.prevent="sendMessage"
            @input="autoResizeInput"
            placeholder="请输入您的旅游问题..."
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
          按 Enter 发送 · 基于 RAG 知识增强 · Spring AI 后端 (端口 8123)
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useHead } from '@vueuse/head'
import { chatWithTravelApp } from '../api'

useHead({
  title: 'AI 旅游大师 - AI 智能体平台',
  meta: [
    { name: 'description', content: '基于 RAG 知识增强的专业旅游顾问，提供专业旅游建议' }
  ]
})

const router = useRouter()
const messages = ref([])
const chatId = ref('')
const inputMessage = ref('')
const connectionStatus = ref('disconnected')
const messagesContainer = ref(null)
const inputField = ref(null)
let eventSource = null

// 生成会话ID
const generateChatId = () => {
  return 'travel_' + Math.random().toString(36).substring(2, 10) + '_' + Date.now()
}

// 格式化消息 (支持 Markdown)
const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/### (.*?)(<br>|$)/g, '<h4 style="margin: 12px 0 8px; color: #f5576c;">$1</h4>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/---/g, '<hr style="margin: 12px 0; border: none; border-top: 1px solid #eee;">')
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
const addMessage = (content, isUser, suggestions = null) => {
  messages.value.push({
    content,
    isUser,
    time: Date.now(),
    suggestions: suggestions
  })
  scrollToBottom()
}

// 根据用户查询和 AI 回答内容智能生成推荐提示词
const generateSuggestions = (userQuery, aiResponse = '') => {
  const combined = (userQuery + ' ' + aiResponse).toLowerCase()
  let suggestions = []
  
  // 根据内容关键词智能匹配
  if (combined.includes('日本') || combined.includes('东京') || combined.includes('大阪')) {
    if (combined.includes('签证') || combined.includes('入境')) {
      suggestions = ['日本签证需要哪些材料？', '入境日本有什么注意事项？', '日本免签政策是什么？']
    } else if (combined.includes('交通') || combined.includes('jr') || combined.includes('新干线')) {
      suggestions = ['JR Pass 怎么购买最划算？', '东京地铁怎么乘坐？', '日本交通卡推荐哪种？']
    } else if (combined.includes('美食') || combined.includes('餐厅')) {
      suggestions = ['日本有哪些必吃美食？', '东京米其林餐厅推荐', '日本便利店有什么好吃的？']
    } else if (combined.includes('住宿') || combined.includes('酒店') || combined.includes('民宿')) {
      suggestions = ['日本住宿怎么选择？', '温泉旅馆推荐', '日本民宿体验如何？']
    } else {
      suggestions = ['日本有什么特色美食？', '东京必去景点推荐', '日本旅游预算大概多少？']
    }
  } else if (combined.includes('北京') || combined.includes('故宫') || combined.includes('长城')) {
    suggestions = ['北京有什么特色美食？', '故宫门票怎么预约？', '长城哪个段落最值得去？']
  } else if (combined.includes('上海') || combined.includes('外滩') || combined.includes('迪士尼')) {
    suggestions = ['上海迪士尼攻略', '外滩周边有什么好玩的？', '上海本帮菜推荐']
  } else if (combined.includes('美国') || combined.includes('纽约') || combined.includes('洛杉矶')) {
    suggestions = ['美国签证办理流程？', '美国自驾游攻略', '推荐几个美国国家公园']
  } else if (combined.includes('行程') || combined.includes('规划') || combined.includes('路线')) {
    suggestions = ['这个行程可以再详细一些吗？', '行程中住宿怎么安排？', '有什么省钱的小技巧？']
  } else if (combined.includes('机票') || combined.includes('航班') || combined.includes('飞机')) {
    suggestions = ['机票什么时候买最便宜？', '航空公司怎么选择？', '转机需要注意什么？']
  } else if (combined.includes('酒店') || combined.includes('住宿') || combined.includes('民宿')) {
    suggestions = ['酒店和民宿怎么选？', '住宿预算怎么控制？', '订房有什么技巧？']
  } else if (combined.includes('签证') || combined.includes('护照')) {
    suggestions = ['签证材料清单', '签证办理需要多久？', '签证被拒怎么办？']
  } else if (combined.includes('美食') || combined.includes('餐厅') || combined.includes('小吃')) {
    suggestions = ['有什么必吃的特色小吃？', '推荐几家性价比高的餐厅', '当地人一般去哪里吃饭？']
  }
  
  // 如果没有匹配到，返回通用提示词
  if (suggestions.length === 0) {
    suggestions = ['帮我规划一个详细的行程', '有什么旅游注意事项？', '推荐一些当地特色体验']
  }
  
  // 确保返回最多3条
  return suggestions.slice(0, 3)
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

// 发送消息
const sendMessage = () => {
  const message = inputMessage.value.trim()
  if (!message || connectionStatus.value === 'connecting') return

  addMessage(message, true)
  inputMessage.value = ''

  // 关闭之前的连接
  if (eventSource) {
    eventSource.close()
  }

  // 创建空的 AI 回复
  const aiMessageIndex = messages.value.length
  addMessage('', false)

  connectionStatus.value = 'connecting'
  eventSource = chatWithTravelApp(message, chatId.value)

  eventSource.onmessage = (event) => {
    const data = event.data
    if (data && data !== '[DONE]') {
      if (aiMessageIndex < messages.value.length) {
        messages.value[aiMessageIndex].content += data
        scrollToBottom()
      }
    }
    if (data === '[DONE]') {
      // 根据用户问题和 AI 回答内容生成推荐提示词
      if (aiMessageIndex < messages.value.length) {
        const aiContent = messages.value[aiMessageIndex].content || ''
        // 确保生成推荐提示词
        const suggestions = generateSuggestions(message, aiContent)
        // 直接修改对象，确保响应式更新
        const msgObj = messages.value[aiMessageIndex]
        msgObj.suggestions = suggestions
        // 强制触发响应式更新
        nextTick(() => {
          scrollToBottom()
        })
      }
      connectionStatus.value = 'disconnected'
      eventSource.close()
    }
  }

  eventSource.onerror = (error) => {
    console.error('SSE Error:', error)
    connectionStatus.value = 'error'
    if (aiMessageIndex < messages.value.length && !messages.value[aiMessageIndex].content) {
      messages.value[aiMessageIndex].content = '抱歉，连接出现问题，请确保 Spring AI 后端服务 (端口 8123) 已启动。'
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
watch(() => messages.value.map(m => m.content).join(''), scrollToBottom)

// 监听输入内容变化
watch(inputMessage, () => {
  nextTick(autoResizeInput)
})

onMounted(() => {
  chatId.value = generateChatId()
  // 欢迎消息带默认推荐提示词
  addMessage(
    '欢迎来到 AI 旅游大师！我拥有丰富的旅游知识库，可以为您提供中国、日本、美国等地的专业旅游建议。请问有什么可以帮助您的？', 
    false,
    ['推荐一些北京的必去景点', '日本旅游需要注意什么？', '美国自驾游路线推荐']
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

.love-master-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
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

.chat-info {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 20px;
  font-size: 12px;
  color: white;
}

.chat-id-label {
  opacity: 0.8;
}

.chat-id-value {
  font-family: monospace;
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

/* 快捷提示 */
.welcome-tips {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
  margin: 16px 0;
}

.tip-card {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.tip-card:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

.tip-icon {
  font-size: 18px;
}

/* 消息样式 */
.message-wrapper {
  margin-bottom: 20px;
}

.message {
  display: flex;
  gap: 8px;
  max-width: 85%;
  align-items: flex-start;
}

.ai-message .message-content {
  align-items: flex-start;
}

.user-message .message-content {
  align-items: flex-end;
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

.ai-avatar {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(245, 87, 108, 0.3);
}

.user-avatar {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(79, 172, 254, 0.3);
}

.avatar svg {
  width: 18px;
  height: 18px;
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
  display: inline-block;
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

.typing-cursor {
  display: inline-block;
  animation: blink 0.7s infinite;
  margin-left: 2px;
  color: #f5576c;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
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
  border: 1px solid rgba(245, 87, 108, 0.3);
  border-radius: 20px;
  font-size: 13px;
  color: #555;
  cursor: pointer;
  transition: all 0.25s ease;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.suggestion-chip:hover {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 87, 108, 0.35);
}

.suggestion-chip:hover .suggestion-icon {
  transform: scale(1.1);
}

.suggestion-icon {
  font-size: 15px;
  transition: transform 0.2s;
}

.suggestion-text {
  font-weight: 500;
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
  caret-color: #f5576c;
  line-height: 1.5;
  overflow-y: auto;
  transition: height 0.1s ease;
}

.input-field::placeholder {
  color: #999;
}

.input-field:focus {
  box-shadow: 0 4px 20px rgba(245, 87, 108, 0.3);
}

.input-field::-webkit-scrollbar {
  width: 4px;
}

.input-field::-webkit-scrollbar-thumb {
  background: rgba(245, 87, 108, 0.3);
  border-radius: 2px;
}

.send-btn {
  width: 46px;
  height: 46px;
  border: none;
  border-radius: 50%;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(245, 87, 108, 0.4);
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

  .chat-info {
    display: none;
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
