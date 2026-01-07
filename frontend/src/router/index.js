import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../views/HomePage.vue'
import SearchResultsPage from '../views/SearchResultsPage.vue'
import RandomPage from '../views/RandomPage.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomePage,
    meta: { title: '台灣小吃搜尋系統' }
  },
  {
    path: '/search',
    name: 'SearchResults',
    component: SearchResultsPage,
    meta: { title: '搜尋結果' }
  },
  {
    path: '/random',
    name: 'Random',
    component: RandomPage,
    meta: { title: '今天吃什麼' }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// 路由守衛：設定頁面標題
router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '台灣小吃搜尋系統'
  next()
})

export default router