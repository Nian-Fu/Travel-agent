<template>
  <div class="travel-assistant-container">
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
          <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
        </svg>
        基于LangGraph的旅行助手多智能体协作平台
      </h1>
      <div class="status-indicator" :class="connectionStatus">
        <span class="status-dot"></span>
        <span class="status-text">{{ statusText }}</span>
      </div>
    </div>

    <!-- 快捷功能区 -->
    <div class="quick-actions">
      <div 
        v-for="action in quickActions" 
        :key="action.type"
        class="action-chip"
        :class="{ active: selectedAction === action.type }"
        @click="selectAction(action)"
      >
        <span class="action-icon">{{ action.icon }}</span>
        <span class="action-label">{{ action.label }}</span>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 聊天区域 -->
      <div class="chat-area">
        <div class="messages-container" ref="messagesContainer">
          <!-- 欢迎消息 -->
          <div v-if="messages.length === 0" class="welcome-section">
            <div class="welcome-icon">🌍</div>
            <h2 class="welcome-title">欢迎使用携程式旅行助手</h2>
            <p class="welcome-desc">我是基于 LangChain 多智能体系统的智能旅行顾问，可以帮您：</p>
            <div class="feature-grid">
              <div class="feature-item" @click="sendQuickQuery('帮我查询北京到上海的机票')">
                <span class="feature-icon">✈️</span>
                <span class="feature-text">机票查询</span>
              </div>
              <div class="feature-item" @click="sendQuickQuery('推荐上海的五星级酒店')">
                <span class="feature-icon">🏨</span>
                <span class="feature-text">酒店预订</span>
              </div>
              <div class="feature-item" @click="sendQuickQuery('推荐杭州有哪些好玩的景点')">
                <span class="feature-icon">🎢</span>
                <span class="feature-text">景点推荐</span>
              </div>
              <div class="feature-item" @click="sendQuickQuery('帮我规划一个3天的北京旅游行程')">
                <span class="feature-icon">📋</span>
                <span class="feature-text">行程规划</span>
              </div>
              <div class="feature-item" @click="sendQuickQuery('比较一下各航空公司北京到深圳的机票价格')">
                <span class="feature-icon">💰</span>
                <span class="feature-text">价格对比</span>
              </div>
              <div class="feature-item" @click="sendQuickQuery('我想咨询一下退票政策')">
                <span class="feature-icon">💬</span>
                <span class="feature-text">客服咨询</span>
              </div>
            </div>
          </div>

          <!-- 消息列表 -->
          <div v-for="(msg, index) in messages" :key="index" class="message-wrapper">
            <!-- AI 消息 -->
            <div v-if="!msg.isUser" class="message ai-message">
              <div class="avatar ai-avatar">
                <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                  <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
                </svg>
              </div>
              <div class="message-content">
                <div class="message-header">
                  <span class="sender-name">旅行助手</span>
                  <span v-if="msg.intentType" class="intent-badge">{{ getIntentLabel(msg.intentType) }}</span>
                </div>
                
                <!-- 思考过程显示 -->
                <div v-if="msg.thinkingProcess && msg.thinkingProcess.length > 0" class="thinking-process">
                  <div class="thinking-header" @click="toggleThinkingProcess(index)">
                    <span class="thinking-icon">🧠</span>
                    <span class="thinking-title">多智能体思考过程</span>
                    <span class="thinking-toggle">
                      {{ msg.thinkingCollapsed ? '▼' : '▲' }}
                      <span class="thinking-count">({{ msg.thinkingProcess.length }})</span>
                    </span>
                  </div>
                  <div v-show="!msg.thinkingCollapsed" class="thinking-steps">
                    <div 
                      v-for="(step, stepIndex) in msg.thinkingProcess" 
                      :key="stepIndex"
                      class="thinking-step"
                      :class="step.status"
                    >
                      <div class="step-icon" :class="step.status">
                        <span v-if="step.status === 'processing'">⏳</span>
                        <span v-else-if="step.status === 'success'">✅</span>
                        <span v-else-if="step.status === 'warning'">⚠️</span>
                        <span v-else-if="step.status === 'failed' || step.status === 'error'">❌</span>
                        <span v-else>•</span>
                      </div>
                      <div class="step-content">
                        <div class="step-agent">{{ step.agent }}</div>
                        <div class="step-message" :class="step.status">{{ step.message }}</div>
                        <div v-if="step.details" class="step-details">
                          <span v-for="(value, key) in step.details" :key="key" class="detail-item">
                            <code>{{ key }}</code>: {{ value || 'N/A' }}
                          </span>
                        </div>
                        <!-- 参数缺失提示 -->
                        <div v-if="step.status === 'warning' || step.status === 'failed'" class="parameter-hint">
                          <div class="hint-icon">💡</div>
                          <div class="hint-content">
                            <div class="hint-text">
                              <strong>提示：</strong>{{ step.message || '请补充完整信息以获得更好的服务' }}
                            </div>
                            <div v-if="extractMissingParams(step.message).length > 0" class="hint-suggestions">
                              <div class="hint-suggestions-title">您可以这样说：</div>
                              <div class="hint-suggestion-buttons">
                                <button
                                  v-for="(suggestion, sugIndex) in generateParameterSuggestions(step, msg.intentType)"
                                  :key="sugIndex"
                                  class="suggestion-btn"
                                  @click="sendQuickQuery(suggestion)"
                                >
                                  {{ suggestion }}
                                </button>
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="message-bubble ai-bubble">
                  <div class="message-text" v-html="formatMessage(msg.content)"></div>
                  <!-- 推荐结果卡片 -->
                  <div v-if="msg.recommendations && msg.recommendations.length > 0" class="recommendations">
                    <div v-for="(rec, rIndex) in msg.recommendations" :key="rIndex" class="rec-card">
                      <div class="rec-title">{{ rec.name || rec.title }}</div>
                      <div class="rec-info">{{ rec.description || rec.info }}</div>
                      <div v-if="rec.price" class="rec-price">¥{{ rec.price }}</div>
                    </div>
                  </div>
                </div>

                <!-- 地图显示 -->
                <div v-if="msg.mapData" class="map-container">
                  <div class="map-header">
                    <span class="map-icon">🗺️</span>
                    <span class="map-title">位置信息</span>
                  </div>
                  <div class="map-content">
                    <div v-for="(location, locIndex) in msg.mapData.locations" :key="locIndex" class="location-item">
                      <strong>{{ location.type }}:</strong>
                      <a 
                        :href="`https://uri.amap.com/search?keyword=${encodeURIComponent(location.name)}`"
                        target="_blank"
                        class="location-link"
                      >
                        {{ location.name }}
                      </a>
                    </div>
                  </div>
                </div>

                <div class="message-time">{{ formatTime(msg.time) }}</div>
                <!-- 推荐提示词 -->
                <div v-if="index === messages.length - 1 && !isLoading && msg.suggestions" class="suggestions">
                  <div 
                    v-for="(suggestion, sIndex) in msg.suggestions" 
                    :key="sIndex" 
                    class="suggestion-chip"
                    @click="sendQuickQuery(suggestion)"
                  >
                    <span class="suggestion-icon">💡</span>
                    <span>{{ suggestion }}</span>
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

          <!-- 加载动画 -->
          <div v-if="isLoading" class="message ai-message loading-message">
            <div class="avatar ai-avatar">
              <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
              </svg>
            </div>
            <div class="message-content">
              <div class="message-bubble ai-bubble">
                <div class="typing-animation">
                  <span class="dot"></span>
                  <span class="dot"></span>
                  <span class="dot"></span>
                  <span class="thinking-text">正在分析您的需求...</span>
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
          @keydown.enter.shift.exact="() => {}"
          @input="autoResizeInput"
          placeholder="输入您的旅行问题，如：帮我查询北京到上海的机票..."
          class="input-field"
          :disabled="isLoading"
          rows="1"
          ref="inputField"
        ></textarea>
          <button 
            class="send-btn" 
            @click="sendMessage"
            :disabled="!inputMessage.trim() || isLoading"
          >
            <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </button>
        </div>
        <div class="input-hint">
          按 Enter 发送，Shift + Enter 换行 · 连接到 Python LangChain 后端 (端口 8000)
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useHead } from '@vueuse/head'
import { travelQuery, travelQueryStream, checkPythonHealth } from '../api'

useHead({
  title: '携程式旅行助手 - AI智能体平台',
  meta: [
    { name: 'description', content: '基于LangChain多智能体系统的智能旅行顾问，支持机票查询、酒店预订、景点推荐、行程规划等功能' }
  ]
})

const router = useRouter()
const messages = ref([])
const inputMessage = ref('')
const isLoading = ref(false)
const connectionStatus = ref('checking')
const selectedAction = ref(null)
const messagesContainer = ref(null)
const inputField = ref(null)
const userId = ref('user_' + Math.random().toString(36).substring(2, 10))
const sessionId = ref('session_' + Date.now())
let eventSource = null

// 快捷功能
const quickActions = [
  { type: 'flight', icon: '✈️', label: '机票', query: '查询机票' },
  { type: 'hotel', icon: '🏨', label: '酒店', query: '查询酒店' },
  { type: 'attraction', icon: '🎢', label: '景点', query: '推荐景点' },
  { type: 'itinerary', icon: '📋', label: '行程', query: '规划行程' },
  { type: 'price', icon: '💰', label: '比价', query: '价格对比' },
  { type: 'service', icon: '💬', label: '客服', query: '咨询客服' }
]

// 状态文本
const statusText = computed(() => {
  const statusMap = {
    connected: 'Python 后端已连接',
    checking: '检查连接中...',
    error: '连接失败'
  }
  return statusMap[connectionStatus.value] || '未知状态'
})

// 意图类型标签
const getIntentLabel = (intentType) => {
  const labels = {
    flight_query: '机票查询',
    hotel_query: '酒店查询',
    attraction_recommend: '景点推荐',
    itinerary_plan: '行程规划',
    price_compare: '价格对比',
    booking: '预订服务',
    customer_service: '客服咨询',
    general: '通用查询'
  }
  return labels[intentType] || intentType
}

// 根据用户查询、意图类型和 AI 回答内容智能生成推荐提示词
const generateSuggestions = (userQuery, intentType, aiResponse = '') => {
  const combined = userQuery + ' ' + aiResponse
  
  // 根据意图类型返回对应的深入提示词
  const suggestionMap = {
    flight_query: [
      '查询返程机票',
      '有没有更便宜的航班？',
      '帮我预订这个航班'
    ],
    hotel_query: [
      '附近有什么好吃的餐厅？',
      '帮我预订这家酒店',
      '还有其他价位的酒店推荐吗？'
    ],
    attraction_recommend: [
      '这些景点怎么安排行程最合理？',
      '附近有什么特色美食？',
      '景点门票怎么预订？'
    ],
    itinerary_plan: [
      '帮我预订行程中的酒店',
      '查询行程相关的机票',
      '行程中有哪些必去的美食？'
    ],
    price_compare: [
      '帮我预订最便宜的那个',
      '有没有优惠券或折扣？',
      '这个价格包含哪些服务？'
    ],
    customer_service: [
      '还有其他问题想咨询',
      '帮我查询订单状态',
      '如何联系人工客服？'
    ]
  }
  
  // 优先使用意图类型
  if (intentType && suggestionMap[intentType]) {
    return suggestionMap[intentType]
  }
  
  // 根据内容智能匹配
  if (combined.includes('北京') || combined.includes('上海') || combined.includes('广州')) {
    const city = combined.includes('北京') ? '北京' : combined.includes('上海') ? '上海' : '广州'
    return [`${city}有什么特色美食？`, `${city}必去的景点有哪些？`, `帮我规划${city}的行程`]
  }
  
  if (combined.includes('机票') || combined.includes('航班') || combined.includes('飞机')) {
    return ['查询返程机票', '有更早的航班吗？', '帮我预订机票']
  }
  
  if (combined.includes('酒店') || combined.includes('住宿') || combined.includes('民宿')) {
    return ['查看酒店详情', '附近有什么景点？', '帮我预订酒店']
  }
  
  if (combined.includes('景点') || combined.includes('旅游') || combined.includes('游玩')) {
    return ['帮我规划详细行程', '景点门票多少钱？', '最佳游玩时间是什么时候？']
  }
  
  if (combined.includes('美食') || combined.includes('餐厅') || combined.includes('小吃')) {
    return ['推荐当地特色餐厅', '人均消费大概多少？', '有什么必吃的美食？']
  }
  
  // 默认通用提示词
  return [
    '帮我规划一个详细的行程',
    '有什么特别的旅行建议吗？',
    '查询相关的机票和酒店'
  ]
}

// 提取地图数据
const extractMapData = (intent) => {
  if (!intent) return null
  
  const locations = []
  if (intent.departure) {
    locations.push({ type: '出发地', name: intent.departure })
  }
  if (intent.destination) {
    locations.push({ type: '目的地', name: intent.destination })
  }
  
  return locations.length > 0 ? { locations } : null
}

// 格式化消息 (支持换行和 Markdown 简单格式)
const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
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

// 选择快捷功能
const selectAction = (action) => {
  selectedAction.value = action.type
  inputMessage.value = action.query + '：'
  inputField.value?.focus()
}

// 发送快捷查询
const sendQuickQuery = (query) => {
  inputMessage.value = query
  sendMessage()
}

// 切换思考过程的折叠/展开
const toggleThinkingProcess = (index) => {
  if (messages.value[index]) {
    messages.value[index].thinkingCollapsed = !messages.value[index].thinkingCollapsed
  }
}

// 提取缺失的参数
const extractMissingParams = (message) => {
  if (!message) return []
  const params = []
  if (message.includes('出发地') || message.includes('departure')) {
    params.push('出发地')
  }
  if (message.includes('目的地') || message.includes('destination')) {
    params.push('目的地')
  }
  if (message.includes('出发日期') || message.includes('departure_date') || message.includes('日期')) {
    params.push('出发日期')
  }
  return params
}

// 根据缺失参数和意图类型生成建议
const generateParameterSuggestions = (step, intentType) => {
  const suggestions = []
  const message = step.message || ''
  const missingParams = extractMissingParams(message)
  
  // 根据意图类型和缺失参数生成建议
  if (intentType === 'itinerary' || message.includes('行程')) {
    if (missingParams.includes('出发地') && missingParams.includes('目的地')) {
      suggestions.push('帮我规划一个从北京到上海3天的行程，12月25日出发')
      suggestions.push('规划上海5日游，明天开始')
    } else if (missingParams.includes('目的地')) {
      suggestions.push('规划上海的行程，明天开始')
      suggestions.push('为我制定一个杭州的旅游计划')
    } else if (missingParams.includes('出发日期')) {
      suggestions.push('规划上海3日游，12月25日出发')
      suggestions.push('为我制定一个杭州的旅游计划，明天开始')
    }
  } else if (intentType === 'flight_query' || message.includes('机票') || message.includes('航班')) {
    if (missingParams.includes('出发地') || missingParams.includes('目的地')) {
      suggestions.push('查询北京到上海的机票，12月25日出发')
      suggestions.push('帮我查一下明天从上海到北京的航班')
    } else if (missingParams.includes('出发日期')) {
      suggestions.push('查询北京到上海的机票，12月25日出发')
      suggestions.push('帮我查一下明天从北京到上海的航班')
    }
  } else if (intentType === 'hotel_query' || message.includes('酒店')) {
    if (missingParams.includes('目的地')) {
      suggestions.push('推荐上海的五星级酒店')
      suggestions.push('查询北京天安门附近的酒店，12月25日入住')
    }
  } else if (intentType === 'attraction_recommend' || message.includes('景点')) {
    if (missingParams.includes('目的地')) {
      suggestions.push('推荐上海有哪些好玩的景点')
      suggestions.push('北京有哪些必去的旅游景点')
    }
  }
  
  // 如果还是没有建议，生成通用建议
  if (suggestions.length === 0) {
    if (missingParams.includes('目的地')) {
      suggestions.push('请告诉我目的地是哪里？')
    }
    if (missingParams.includes('出发日期')) {
      suggestions.push('请告诉我什么时候出发？')
    }
    if (missingParams.includes('出发地')) {
      suggestions.push('请告诉我从哪里出发？')
    }
  }
  
  return suggestions.slice(0, 3)  // 最多返回3个建议
}

// 发送消息（流式输出）
const sendMessage = async () => {
  const message = inputMessage.value.trim()
  if (!message || isLoading.value) return

  // 添加用户消息
  messages.value.push({
    content: message,
    isUser: true,
    time: Date.now()
  })

  inputMessage.value = ''
  selectedAction.value = null
  isLoading.value = true
  scrollToBottom()

  // 关闭之前的连接
  if (eventSource) {
    eventSource.close()
  }

  // 创建空的 AI 回复消息
  const aiMessageIndex = messages.value.length
  const aiMessage = {
    content: '',
    isUser: false,
    time: Date.now(),
    intentType: '',
    thinkingProcess: [],
    thinkingCollapsed: false,  // 默认展开
    recommendations: [],
    results: {},
    mapData: null,
    suggestions: []
  }
  messages.value.push(aiMessage)

  connectionStatus.value = 'connecting'

  try {
    // 使用流式查询
    eventSource = travelQueryStream(message, userId.value, sessionId.value)

    eventSource.onmessage = (event) => {
      const data = event.data
      
      // 检查是否为完成信号
      if (data === '[DONE]' || data.trim() === '[DONE]') {
        isLoading.value = false
        connectionStatus.value = 'connected'
        scrollToBottom()
        return
      }
      
      // 尝试解析JSON格式的done信号
      try {
        const parsed = JSON.parse(data)
        if (parsed.type === 'done') {
          isLoading.value = false
          connectionStatus.value = 'connected'
          
          // 生成推荐提示词
          const msgObj = messages.value[aiMessageIndex]
          const aiContent = msgObj.content || ''
          const suggestions = generateSuggestions(
            message, 
            msgObj.intentType, 
            aiContent
          )
          msgObj.suggestions = suggestions
          
          // 提取地图数据
          if (msgObj.results) {
            const mapData = extractMapData(msgObj.results)
            if (mapData) {
              msgObj.mapData = mapData
            }
          }
          
          nextTick(() => {
            scrollToBottom()
          })
          return
        }
      } catch (e) {
        // 不是JSON格式，继续处理
      }

      try {
        const parsed = JSON.parse(data)
        const msgObj = messages.value[aiMessageIndex]

        switch (parsed.type) {
          case 'start':
            // 开始处理
            msgObj.content = parsed.message || '正在分析您的需求...'
            scrollToBottom()
            break

          case 'thinking':
            // 思考过程更新 - 追加新的思考步骤
            if (parsed.thinking_process && Array.isArray(parsed.thinking_process)) {
              if (!msgObj.thinkingProcess) {
                msgObj.thinkingProcess = []
              }
              // 追加新的思考步骤，避免重复
              parsed.thinking_process.forEach(newStep => {
                const exists = msgObj.thinkingProcess.some(
                  step => step.agent === newStep.agent && 
                          step.step === newStep.step &&
                          step.message === newStep.message
                )
                if (!exists) {
                  msgObj.thinkingProcess.push(newStep)
                }
              })
            }
            scrollToBottom()
            break

          case 'answer_chunk':
            // 答案片段 - 流式追加
            if (parsed.chunk) {
              msgObj.content += parsed.chunk
              scrollToBottom()
            }
            break

          case 'complete':
            // 完整结果
            if (parsed.final_answer) {
              msgObj.content = parsed.final_answer
            }
            if (parsed.intent_type) {
              msgObj.intentType = parsed.intent_type
            }
            if (parsed.thinking_process && Array.isArray(parsed.thinking_process)) {
              // 如果后端一次性返回完整的思考过程，直接替换
              msgObj.thinkingProcess = parsed.thinking_process
            }
            if (parsed.recommendations) {
              msgObj.recommendations = parsed.recommendations
            }
            if (parsed.results) {
              msgObj.results = parsed.results
            }
            scrollToBottom()
            break

          case 'error':
            // 错误处理
            isLoading.value = false
            connectionStatus.value = 'error'
            msgObj.content = `❌ 错误: ${parsed.error || '未知错误'}`
            if (parsed.message) {
              msgObj.content += `\n\n${parsed.message}`
            }
            scrollToBottom()
            break

          case 'done':
            // 完成
            isLoading.value = false
            connectionStatus.value = 'connected'
            
            // 生成推荐提示词
            const aiContent = msgObj.content || ''
            const suggestions = generateSuggestions(
              message, 
              msgObj.intentType, 
              aiContent
            )
            msgObj.suggestions = suggestions
            
            // 提取地图数据
            if (msgObj.results) {
              const mapData = extractMapData(msgObj.results)
              if (mapData) {
                msgObj.mapData = mapData
              }
            }
            
            scrollToBottom()
            break

          default:
            // 未知类型，尝试提取有用信息
            console.warn('Unknown message type:', parsed.type, parsed)
            if (parsed.message) {
              msgObj.content = parsed.message
            }
            scrollToBottom()
        }
      } catch (parseError) {
        // JSON解析失败，可能是格式问题
        console.error('JSON parse error:', parseError, 'Data:', data)
        if (data && data !== '[DONE]' && data.trim() !== '') {
          // 如果不是JSON，尝试作为纯文本处理
          const msgObj = messages.value[aiMessageIndex]
          if (msgObj) {
            msgObj.content += (msgObj.content ? '\n' : '') + data
            scrollToBottom()
          }
        }
      }
    }

    eventSource.onerror = (error) => {
      console.error('SSE Error:', error)
      isLoading.value = false
      connectionStatus.value = 'error'
      
      if (aiMessageIndex < messages.value.length) {
        const currentContent = messages.value[aiMessageIndex].content
        if (!currentContent || currentContent.trim() === '') {
          messages.value[aiMessageIndex].content = 
            '❌ 连接出现问题，请确保 Python 后端服务 (端口 8000) 已启动。\n\n' +
            '如果问题持续存在，请：\n' +
            '1. 检查后端服务是否正常运行\n' +
            '2. 检查网络连接\n' +
            '3. 刷新页面重试'
        }
      }
      
      if (eventSource) {
        eventSource.close()
      }
      scrollToBottom()
    }

  } catch (error) {
    console.error('Query error:', error)
    isLoading.value = false
    connectionStatus.value = 'error'
    
    if (aiMessageIndex < messages.value.length) {
      messages.value[aiMessageIndex].content = 
        '抱歉，服务暂时不可用。\n无法连接到 Python 后端服务 (端口 8000)，请确保服务已启动。'
    }
    scrollToBottom()
  }
}

// 检查后端健康状态
const checkHealth = async () => {
  try {
    const health = await checkPythonHealth()
    connectionStatus.value = health.status === 'healthy' ? 'connected' : 'error'
  } catch {
    connectionStatus.value = 'error'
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
  checkHealth()
  inputField.value?.focus()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;600;700&display=swap');

.travel-assistant-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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

.title-icon {
  opacity: 0.9;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  padding: 6px 12px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.1);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #4ade80;
}

.status-indicator.checking .status-dot {
  background: #fbbf24;
  animation: pulse 1s infinite;
}

.status-indicator.error .status-dot {
  background: #f87171;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 快捷功能区 */
.quick-actions {
  display: flex;
  gap: 10px;
  padding: 10px 24px;
  overflow-x: auto;
  background: rgba(255, 255, 255, 0.05);
  flex-shrink: 0;
}

.quick-actions::-webkit-scrollbar {
  display: none;
}

.action-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 20px;
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.action-chip:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
}

.action-chip.active {
  background: white;
  color: #667eea;
}

.action-icon {
  font-size: 16px;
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

/* 欢迎区域 */
.welcome-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100%;
  text-align: center;
  color: white;
  padding: 40px 20px;
}

.welcome-icon {
  font-size: 56px;
  margin-bottom: 16px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.welcome-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 10px;
}

.welcome-desc {
  font-size: 15px;
  opacity: 0.9;
  margin-bottom: 24px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  max-width: 450px;
  width: 100%;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 16px 12px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-3px);
}

.feature-icon {
  font-size: 28px;
}

.feature-text {
  font-size: 13px;
  font-weight: 500;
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

.avatar svg {
  width: 18px;
  height: 18px;
}

.ai-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(102, 126, 234, 0.3);
}

.user-avatar {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
  box-shadow: 0 3px 10px rgba(79, 172, 254, 0.3);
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

.message-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.sender-name {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  font-weight: 500;
}

.intent-badge {
  font-size: 10px;
  padding: 2px 8px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  color: white;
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
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-top-right-radius: 4px;
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.4);
}

.message-text {
  font-size: 14px;
  line-height: 1.6;
  text-align: left;
  white-space: pre-wrap;
  word-break: break-word;
}

.message-time {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.6);
  margin-top: 4px;
}

.user-message .message-time {
  text-align: right;
}

/* 推荐卡片 */
.recommendations {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #eee;
}

.rec-card {
  padding: 10px 12px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 3px solid #667eea;
}

.rec-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  font-size: 13px;
}

.rec-info {
  font-size: 12px;
  color: #666;
}

.rec-price {
  font-size: 14px;
  font-weight: 600;
  color: #f5576c;
  margin-top: 4px;
}

/* 推荐提示词 */
.suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
  padding: 12px 0 4px;
}

.suggestion-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: white;
  border: 1px solid rgba(102, 126, 234, 0.25);
  border-radius: 20px;
  font-size: 13px;
  color: #666;
  cursor: pointer;
  transition: all 0.25s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.suggestion-chip:hover {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.35);
}

.suggestion-chip:hover .suggestion-icon {
  transform: scale(1.1);
}

.suggestion-icon {
  font-size: 15px;
  transition: transform 0.2s;
}

/* 加载动画 */
.loading-message .message-bubble {
  padding: 14px 20px;
}

.typing-animation {
  display: flex;
  align-items: center;
  gap: 6px;
}

.typing-animation .dot {
  width: 8px;
  height: 8px;
  background: #667eea;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.typing-animation .dot:nth-child(1) { animation-delay: -0.32s; }
.typing-animation .dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.thinking-text {
  font-size: 12px;
  color: #666;
  margin-left: 8px;
}

/* 思考过程显示 */
.thinking-process {
  margin: 12px 0;
  padding: 12px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 12px;
  border-left: 4px solid #667eea;
}

.thinking-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: rgba(102, 126, 234, 0.1);
  border-radius: 8px;
  font-weight: 600;
  color: #667eea;
  font-size: 13px;
  cursor: pointer;
  user-select: none;
  transition: background 0.2s ease;
}

.thinking-header:hover {
  background: rgba(102, 126, 234, 0.15);
}

.thinking-toggle {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  opacity: 0.7;
  transition: opacity 0.2s ease;
}

.thinking-header:hover .thinking-toggle {
  opacity: 1;
}

.thinking-count {
  font-weight: 500;
  color: rgba(102, 126, 234, 0.8);
}

.thinking-icon {
  font-size: 16px;
}

.thinking-steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.thinking-step {
  padding: 10px 12px;
  background: white;
  border-radius: 8px;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  transition: all 0.3s ease;
  border-left: 3px solid transparent;
}

.thinking-step:hover {
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.thinking-step.processing {
  border-left-color: #fbbf24;
}

.thinking-step.success {
  border-left-color: #10b981;
}

.thinking-step.failed,
.thinking-step.error {
  border-left-color: #ef4444;
  background: rgba(239, 68, 68, 0.05);
}

.thinking-step.warning {
  border-left-color: #fbbf24;
  background: rgba(251, 191, 36, 0.05);
}

.step-message.warning {
  color: #fbbf24;
}

.step-message.failed,
.step-message.error {
  color: #ef4444;
}

.parameter-hint {
  margin-top: 12px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(251, 191, 36, 0.15) 0%, rgba(251, 191, 36, 0.05) 100%);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 8px;
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.hint-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.hint-content {
  flex: 1;
}

.hint-text {
  font-size: 13px;
  color: #92400e;
  line-height: 1.6;
  margin-bottom: 8px;
}

.hint-text strong {
  color: #78350f;
}

.hint-suggestions {
  margin-top: 10px;
}

.hint-suggestions-title {
  font-size: 12px;
  font-weight: 600;
  color: #78350f;
  margin-bottom: 8px;
}

.hint-suggestion-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.suggestion-btn {
  padding: 6px 12px;
  background: rgba(251, 191, 36, 0.2);
  border: 1px solid rgba(251, 191, 36, 0.4);
  border-radius: 6px;
  font-size: 12px;
  color: #92400e;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.suggestion-btn:hover {
  background: rgba(251, 191, 36, 0.3);
  border-color: rgba(251, 191, 36, 0.6);
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(251, 191, 36, 0.2);
}

.suggestion-btn:active {
  transform: translateY(0);
}

.step-icon {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 12px;
}

.step-icon.processing {
  background: #fbbf24;
  color: white;
  animation: spin 1s linear infinite;
}

.step-icon.success {
  background: #10b981;
  color: white;
}

.step-icon.failed,
.step-icon.error {
  background: #ef4444;
  color: white;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.step-content {
  flex: 1;
}

.step-agent {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
  font-size: 13px;
}

.step-message {
  color: #666;
  font-size: 12px;
  line-height: 1.5;
}

.step-details {
  margin-top: 6px;
  padding: 6px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 11px;
  color: #888;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.detail-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.detail-item code {
  background: rgba(102, 126, 234, 0.1);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 10px;
  color: #667eea;
}

/* 地图显示 */
.map-container {
  margin: 12px 0;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 12px;
  border-left: 4px solid #667eea;
}

.map-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  font-weight: 600;
  color: #667eea;
  font-size: 13px;
}

.map-icon {
  font-size: 16px;
}

.map-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.location-item {
  font-size: 13px;
  color: #333;
  padding: 6px 0;
}

.location-link {
  color: #667eea;
  text-decoration: none;
  font-weight: 500;
  margin-left: 4px;
  transition: all 0.2s ease;
}

.location-link:hover {
  color: #764ba2;
  text-decoration: underline;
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
  caret-color: #667eea;
  line-height: 1.5;
  overflow-y: auto;
  transition: height 0.1s ease;
}

.input-field::placeholder {
  color: #999;
}

.input-field:focus {
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
}

.input-field::-webkit-scrollbar {
  width: 4px;
}

.input-field::-webkit-scrollbar-thumb {
  background: rgba(102, 126, 234, 0.3);
  border-radius: 2px;
}

.send-btn {
  width: 46px;
  height: 46px;
  border: none;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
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

  .status-indicator {
    display: none;
  }

  .quick-actions {
    padding: 8px 16px;
  }

  .action-chip {
    padding: 6px 12px;
    font-size: 13px;
  }

  .messages-container {
    padding: 16px;
  }

  .feature-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }

  .feature-item {
    padding: 14px 10px;
  }

  .message {
    max-width: 88%;
  }

  .input-area {
    padding: 10px 16px 16px;
  }
}

@media (max-width: 480px) {
  .welcome-title {
    font-size: 20px;
  }

  .welcome-desc {
    font-size: 13px;
  }

  .feature-icon {
    font-size: 24px;
  }

  .feature-text {
    font-size: 12px;
  }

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
