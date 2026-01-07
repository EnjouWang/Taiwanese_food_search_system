import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './assets/styles/global.css'

const app = createApp(App)

// 使用 router
app.use(router)

  // 全域錯誤處理
  app.config.errorHandler = (err, instance, info) => {
    console.error('全域錯誤:', err)
    console.error('錯誤資訊:', info)
  }

app.mount('#app')
