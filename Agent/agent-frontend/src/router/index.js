import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue'),
    meta: {
      title: 'AI 智能体平台 - Spring AI & LangChain 双引擎',
      description: '融合 Spring AI Alibaba 与 LangChain 的多智能体协作平台'
    }
  },
  {
    path: '/travel-assistant',
    name: 'TravelAssistant',
    component: () => import('../views/TravelAssistant.vue'),
    meta: {
      title: '携程式旅行助手 - AI 智能体平台',
      description: '基于 LangChain 多智能体系统的智能旅行顾问'
    }
  },
  {
    path: '/love-master',
    name: 'LoveMaster',
    component: () => import('../views/LoveMaster.vue'),
    meta: {
      title: 'AI 旅游大师 - AI 智能体平台',
      description: '基于 RAG 知识增强的专业旅游顾问'
    }
  },
  {
    path: '/super-agent',
    name: 'SuperAgent',
    component: () => import('../views/SuperAgent.vue'),
    meta: {
      title: 'AI 超级智能体 - AI 智能体平台',
      description: 'FuManus 全能智能体，支持多种工具调用'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局导航守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title
  }
  next()
})

export default router
