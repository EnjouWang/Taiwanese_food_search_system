<template>
  <div class="home-page">
    <!-- 頁首標題 -->
    <header class="page-header">
      <div class="lantern lantern-left">🏮</div>
      <div class="header-content">
        <h1 class="title">台灣小吃搜尋引擎</h1>
        <p class="subtitle">🎯 探索台灣道地美味 🎯</p>
      </div>
      <div class="lantern lantern-right">🏮</div>
    </header>

    <!-- 搜尋區域 -->
    <SearchBar
      :is-searching="isSearching"
      @text-search="handleTextSearch"
      @image-search="handleImageSearch"
    />

    <!-- 裝飾線 -->
    <div class="decoration-line">
      <span>🍜 ═══════════ 🥟</span>
    </div>

    <!-- 介紹文字 -->
    <div class="intro-section">
      <h2 class="intro-title">開始探索台灣美食吧！</h2>
      <p class="intro-text">
        使用文字或圖片搜尋，找到你想吃的台灣小吃
      </p>
      <p class="intro-hint">
        ✨ 選擇不同的 AI 模型，體驗不同的搜尋效果
      </p>
    </div>
  </div>
</template>

<script>
import SearchBar from '../components/SearchBar.vue'
import api from '../services/api'

export default {
  name: 'HomePage',
  components: {
    SearchBar
  },
  data() {
    return {
      isSearching: false
    }
  },
  methods: {
    async handleTextSearch({ query, model }) {
      console.log('執行文字搜尋:', query, '模型:', model)
      
      this.isSearching = true
      
      try {
        const response = await api.searchByText(query, model)
        
        // 跳轉到搜尋結果頁面，並傳遞資料
        this.$router.push({
          name: 'SearchResults',
          query: { 
            q: query, 
            model: model 
          },
          state: { 
            results: response.data.results || [],
            searchTime: response.data.search_time || 0,
            searchType: 'text'
          }
        })
      } catch (error) {
        console.error('搜尋失敗:', error)
        alert('搜尋失敗，請檢查後端伺服器是否啟動')
      } finally {
        this.isSearching = false
      }
    },
    
    async handleImageSearch({ file, model }) {
      console.log('執行圖片搜尋:', file.name, '模型:', model)
      
      this.isSearching = true
      
      try {
        const response = await api.searchByImage(file, model)
        
        // 跳轉到搜尋結果頁面
        this.$router.push({
          name: 'SearchResults',
          query: { 
            type: 'image',
            model: model 
          },
          state: { 
            results: response.data.results || [],
            searchTime: response.data.search_time || 0,
            searchType: 'image'
          }
        })
      } catch (error) {
        console.error('圖片搜尋失敗:', error)
        alert('圖片搜尋失敗，請檢查後端伺服器是否啟動')
      } finally {
        this.isSearching = false
      }
    }
  }
}
</script>

<style scoped>
.home-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--spacing-xl) var(--spacing-md);
}

.page-header {
  background: linear-gradient(135deg, #d4a373 0%, #c89666 100%);
  border-radius: var(--radius-lg);
  border: 5px solid var(--color-border);
  box-shadow: 0 8px 0 #6b3410;
  margin-bottom: var(--spacing-xl);
  padding: var(--spacing-xl);
  position: relative;
  text-align: center;
  animation: fadeIn 0.8s ease-out;
}

.lantern {
  position: absolute;
  font-size: 3em;
  top: 50%;
  transform: translateY(-50%);
  animation: bounce 2s ease-in-out infinite;
}

.lantern-left {
  left: 20px;
}

.lantern-right {
  right: 20px;
  animation-delay: 1s;
}

.header-content {
  padding: 0 80px;
}

.title {
  font-size: 3em;
  color: var(--color-primary-dark);
  text-shadow: 3px 3px 0 var(--color-accent);
  margin-bottom: var(--spacing-sm);
  letter-spacing: 5px;
}

.subtitle {
  color: var(--color-text-secondary);
  font-size: 1.2em;
  font-weight: 600;
  background: var(--color-accent);
  display: inline-block;
  padding: 5px 20px;
  border-radius: 20px;
  border: 2px solid var(--color-border);
}

.decoration-line {
  text-align: center;
  margin: var(--spacing-xl) 0;
  font-size: 1.5em;
  color: var(--color-primary);
}

.intro-section {
  text-align: center;
  padding: var(--spacing-xl);
  background: white;
  border: 4px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  animation: fadeIn 1s ease-out;
}

.intro-title {
  font-size: 2em;
  color: var(--color-primary-dark);
  margin-bottom: var(--spacing-md);
  text-shadow: 2px 2px 0 var(--color-accent);
}

.intro-text {
  font-size: 1.2em;
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-sm);
  font-weight: 500;
}

.intro-hint {
  font-size: 1em;
  color: #666;
  font-style: italic;
}

/* 響應式設計 */
@media (max-width: 768px) {
  .header-content {
    padding: 0 50px;
  }
  
  .title {
    font-size: 2em;
    letter-spacing: 3px;
  }
  
  .lantern {
    font-size: 2em;
  }
}

@media (max-width: 480px) {
  .header-content {
    padding: 0 30px;
  }
  
  .title {
    font-size: 1.5em;
  }
}
</style>