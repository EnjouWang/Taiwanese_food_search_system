<template>
  <div id="app">
    <!-- 導航列 -->
    <NavBar />
    
    <!-- 路由視圖（不同頁面在這裡切換） -->
    <router-view />
  </div>
</template>

<script>
import NavBar from './components/NavBar.vue'

export default {
  name: 'App',
  components: {
    NavBar
  }
}
</script>

<style>
/* 全域樣式已在 global.css 中定義 */
#app {
  min-height: 100vh;
}
</style>