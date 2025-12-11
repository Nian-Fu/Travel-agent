import axios from 'axios'

// ==================== API 配置 ====================

// Spring AI 后端 (Java)
const SPRING_AI_BASE_URL = import.meta.env.PROD
  ? '/api'
  : 'http://localhost:8123/api'

// Python LangChain 后端
const PYTHON_BASE_URL = import.meta.env.PROD
  ? '/python-api'
  : 'http://localhost:8000'

// ==================== Axios 实例 ====================

// 请求拦截器 - 添加通用配置
const requestInterceptor = (config) => {
  // 添加时间戳防止缓存
  config.params = {
    ...config.params,
    _t: Date.now()
  }
  return config
}

// 响应拦截器 - 统一错误处理
const responseInterceptor = (response) => {
  return response
}

const errorInterceptor = (error) => {
  // 统一错误处理
  if (error.response) {
    // 服务器返回了错误状态码
    console.error('API Error:', error.response.status, error.response.data)
  } else if (error.request) {
    // 请求已发出但没有收到响应
    console.error('Network Error:', error.message)
  } else {
    // 其他错误
    console.error('Error:', error.message)
  }
  return Promise.reject(error)
}

// Spring AI 请求实例
const springRequest = axios.create({
  baseURL: SPRING_AI_BASE_URL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

springRequest.interceptors.request.use(requestInterceptor)
springRequest.interceptors.response.use(responseInterceptor, errorInterceptor)

// Python 请求实例
const pythonRequest = axios.create({
  baseURL: PYTHON_BASE_URL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

pythonRequest.interceptors.request.use(requestInterceptor)
pythonRequest.interceptors.response.use(responseInterceptor, errorInterceptor)

// ==================== SSE 连接工具 ====================

/**
 * 封装SSE连接 (Spring AI 后端)
 */
export const connectSSE = (url, params, onMessage, onError) => {
  const queryString = Object.keys(params)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')

  const fullUrl = `${SPRING_AI_BASE_URL}${url}?${queryString}`
  const eventSource = new EventSource(fullUrl)

  eventSource.onmessage = event => {
    let data = event.data
    if (data === '[DONE]') {
      if (onMessage) onMessage('[DONE]')
    } else {
      if (onMessage) onMessage(data)
    }
  }

  eventSource.onerror = error => {
    if (onError) onError(error)
    eventSource.close()
  }

  return eventSource
}

// ==================== Spring AI 后端 API ====================

/**
 * AI旅游大师聊天 (SSE流式)
 */
export const chatWithTravelApp = (message, chatId) => {
  return connectSSE('/ai/travel_app/chat/sse', { message, chatId })
}

/**
 * AI旅游大师聊天 (同步)
 */
export const chatWithTravelAppSync = async (message, chatId) => {
  const response = await springRequest.get('/ai/travel_app/chat/sync', {
    params: { message, chatId }
  })
  return response.data
}

/**
 * AI超级智能体聊天 (SSE流式)
 */
export const chatWithManus = (message) => {
  return connectSSE('/ai/manus/chat', { message })
}

// ==================== Python LangChain 后端 API ====================

/**
 * 携程式旅行查询 (统一入口 - 同步)
 * 支持重试机制
 */
export const travelQuery = async (query, userId = 'guest', sessionId = null, retries = 2) => {
  let lastError
  for (let i = 0; i <= retries; i++) {
    try {
      const response = await pythonRequest.post('/api/v1/travel/query', {
        query,
        user_id: userId,
        session_id: sessionId
      })
      return response.data
    } catch (error) {
      lastError = error
      if (i < retries) {
        // 指数退避重试
        await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000))
      }
    }
  }
  throw lastError
}

/**
 * 携程式旅行查询 (流式输出 - SSE)
 * 实时接收多智能体思考过程和答案
 */
export const travelQueryStream = (query, userId = 'guest', sessionId = null) => {
  const fullUrl = `${PYTHON_BASE_URL}/api/v1/travel/query/stream`
  
  // 使用POST请求发送body，使用fetch API手动解析SSE流
  const controller = new AbortController()
  
  // 使用fetch进行POST请求，然后手动解析SSE流
  const eventSource = {
    onmessage: null,
    onerror: null,
    close: () => {
      controller.abort()
    }
  }
  
  // 异步处理流式响应
  ;(async () => {
    try {
      const response = await fetch(fullUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream'
        },
        body: JSON.stringify({
          query,
          user_id: userId,
          session_id: sessionId || `session_${Date.now()}`
        }),
        signal: controller.signal
      })
      
      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`)
      }
      
      if (!response.body) {
        throw new Error('Response body is null')
      }
      
      const reader = response.body.getReader()
      const decoder = new TextDecoder('utf-8')
      let buffer = ''
      
      while (true) {
        const { done, value } = await reader.read()
        
        if (done) {
          // 处理缓冲区中剩余的数据
          if (buffer.trim() && eventSource.onmessage) {
            const lines = buffer.split('\n')
            for (const line of lines) {
              if (line.trim().startsWith('data: ')) {
                const data = line.trim().slice(6) // 移除 'data: ' 前缀
                if (data) {
                  eventSource.onmessage({ data })
                }
              }
            }
          }
          // 发送完成信号
          if (eventSource.onmessage) {
            eventSource.onmessage({ data: JSON.stringify({ type: 'done' }) })
          }
          break
        }
        
        // 解码数据并添加到缓冲区
        buffer += decoder.decode(value, { stream: true })
        
        // 处理完整的行
        const lines = buffer.split('\n')
        buffer = lines.pop() || '' // 保留最后一个不完整的行
        
        for (const line of lines) {
          const trimmedLine = line.trim()
          if (trimmedLine.startsWith('data: ')) {
            const data = trimmedLine.slice(6) // 移除 'data: ' 前缀
            if (data && eventSource.onmessage) {
              try {
                eventSource.onmessage({ data })
              } catch (error) {
                console.error('Error handling message:', error)
              }
            }
          } else if (trimmedLine && trimmedLine !== '' && !trimmedLine.startsWith(':')) {
            // 处理没有"data: "前缀的行（某些SSE实现可能省略）
            if (eventSource.onmessage) {
              try {
                eventSource.onmessage({ data: trimmedLine })
              } catch (error) {
                console.error('Error handling message:', error)
              }
            }
          }
        }
      }
    } catch (error) {
      if (error.name === 'AbortError') {
        // 用户主动取消，不需要处理
        return
      }
      console.error('SSE stream error:', error)
      if (eventSource.onerror) {
        eventSource.onerror(error)
      }
    }
  })()
  
  return eventSource
}

/**
 * 机票查询
 */
export const queryFlight = async (params) => {
  const response = await pythonRequest.post('/api/v1/travel/flight', params)
  return response.data
}

/**
 * 酒店查询
 */
export const queryHotel = async (params) => {
  const response = await pythonRequest.post('/api/v1/travel/hotel', params)
  return response.data
}

/**
 * 景点推荐
 */
export const queryAttraction = async (params) => {
  const response = await pythonRequest.post('/api/v1/travel/attraction', params)
  return response.data
}

/**
 * 预订处理
 */
export const handleBooking = async (params) => {
  const response = await pythonRequest.post('/api/v1/travel/booking', params)
  return response.data
}

/**
 * 客服咨询
 */
export const customerService = async (params) => {
  const response = await pythonRequest.post('/api/v1/customer/service', params)
  return response.data
}

/**
 * 健康检查 - Python 后端
 * 带超时和重试
 */
export const checkPythonHealth = async (timeout = 5000) => {
  try {
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)
    
    const response = await pythonRequest.get('/health', {
      signal: controller.signal,
      timeout: timeout
    })
    
    clearTimeout(timeoutId)
    return response.data
  } catch (error) {
    if (error.name === 'AbortError' || error.code === 'ECONNABORTED') {
      return { status: 'timeout', message: '请求超时' }
    }
    return { status: 'error', message: error.message }
  }
}

/**
 * 健康检查 - Spring AI 后端
 * 带超时和重试
 */
export const checkSpringHealth = async (timeout = 5000) => {
  try {
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), timeout)
    
    const response = await springRequest.get('/actuator/health', {
      signal: controller.signal,
      timeout: timeout
    })
    
    clearTimeout(timeoutId)
    return response.data
  } catch (error) {
    if (error.name === 'AbortError' || error.code === 'ECONNABORTED') {
      return { status: 'timeout', message: '请求超时' }
    }
    return { status: 'error', message: error.message }
  }
}

/**
 * 获取性能指标
 */
export const getMetrics = async () => {
  try {
    const response = await pythonRequest.get('/api/v1/metrics')
    return response.data
  } catch (error) {
    return { success: false, error: error.message }
  }
}

export default {
  // Spring AI
  chatWithTravelApp,
  chatWithTravelAppSync,
  chatWithManus,
  // Python LangChain
  travelQuery,
  travelQueryStream,
  queryFlight,
  queryHotel,
  queryAttraction,
  handleBooking,
  customerService,
  // Health checks
  checkPythonHealth,
  checkSpringHealth,
  // Metrics
  getMetrics
}
