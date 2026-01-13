<template>
  <div class="search-results-page">
    <!-- 搜尋區域（保留） -->
    <div class="search-area">
      <SearchBar
        :is-searching="isSearching"
        @text-search="handleTextSearch"
        @image-search="handleImageSearch"
      />
    </div>

    <!-- 搜尋資訊 -->
    <div v-if="searchInfo" class="search-info">
      <p class="search-query" v-if="searchInfo.query">
        搜尋關鍵字：<strong>{{ searchInfo.query }}</strong>
      </p>
      <p class="search-meta">
        使用模型：<span class="model-badge">{{ getModelLabel(searchInfo.model) }}</span>
        <span class="divider">|</span>
        搜尋時間：<strong>{{ searchInfo.searchTime }}秒</strong>
        <span class="divider">|</span>
        找到 <strong>{{ results.length }}</strong> 個結果
      </p>
    </div>

    <!-- 搜尋結果 -->
    <ResultsGrid
      :results="results"
      :is-loading="isSearching"
      :has-searched="hasSearched"
      :show-score="false"
      @card-click="handleCardClick"
    />

    <!-- 店家位置彈窗（取代原本的詳情彈窗） -->
    <StoreLocationModal
      v-if="selectedSnack"
      :snack="selectedSnack"
      @close="selectedSnack = null"
    />
  </div>
</template>

<script>
import SearchBar from '../components/SearchBar.vue'
import ResultsGrid from '../components/ResultsGrid.vue'
import StoreLocationModal from '../components/StoreLocationModal.vue'
import api, { AVAILABLE_MODELS } from '../services/api'

export default {
  name: 'SearchResultsPage',
  components: {
    SearchBar,
    ResultsGrid,
    StoreLocationModal
  },
  data() {
    return {
      results: [],
      isSearching: false,
      hasSearched: false,
      searchInfo: null,
      selectedSnack: null
    }
  },
  mounted() {
    // 從路由狀態獲取搜尋結果
    const state = history.state
    if (state && state.results) {
      this.results = state.results
      this.hasSearched = true
      this.searchInfo = {
        query: this.$route.query.q || '',
        model: this.$route.query.model || 'vit_b32',
        searchTime: state.searchTime || 0,
        searchType: state.searchType || 'text'
      }
    } else {
      // 如果沒有狀態（例如直接訪問URL），重新執行搜尋
      this.performSearchFromQuery()
    }
  },
  methods: {
    async performSearchFromQuery() {
      const query = this.$route.query.q
      const model = this.$route.query.model || 'vit_b32'
      const type = this.$route.query.type || 'text'
      
      if (!query && type === 'text') {
        return
      }
      
      this.isSearching = true
      this.hasSearched = true
      
      try {
        if (type === 'text' && query) {
          const response = await api.searchByText(query, model)
          this.results = response.data.results || []
          this.searchInfo = {
            query: query,
            model: model,
            searchTime: response.data.search_time || 0,
            searchType: 'text'
          }
        }
      } catch (error) {
        console.error('搜尋失敗:', error)
        alert('搜尋失敗，請稍後再試')
      } finally {
        this.isSearching = false
      }
    },
    
    async handleTextSearch({ query, model }) {
      this.isSearching = true
      this.hasSearched = true
      
      try {
        const response = await api.searchByText(query, model)
        this.results = response.data.results || []
        this.searchInfo = {
          query: query,
          model: model,
          searchTime: response.data.search_time || 0,
          searchType: 'text'
        }
        
        // 更新 URL
        this.$router.replace({
          query: { q: query, model: model }
        })
      } catch (error) {
        console.error('搜尋失敗:', error)
        alert('搜尋失敗，請檢查後端伺服器')
      } finally {
        this.isSearching = false
      }
    },
    
    async handleImageSearch({ file, model }) {
      this.isSearching = true
      this.hasSearched = true
      
      try {
        const response = await api.searchByImage(file, model)
        this.results = response.data.results || []
        this.searchInfo = {
          query: '',
          model: model,
          searchTime: response.data.search_time || 0,
          searchType: 'image'
        }
        
        // 更新 URL
        this.$router.replace({
          query: { type: 'image', model: model }
        })
      } catch (error) {
        console.error('圖片搜尋失敗:', error)
        alert('圖片搜尋失敗，請檢查後端伺服器')
      } finally {
        this.isSearching = false
      }
    },
    
    handleCardClick(snack) {
      console.log('準備開啟店家位置:', snack)
      // 檢查是否誤收到事件物件
      if (snack instanceof Event) {
        console.error('錯誤：收到的是事件物件')
        return
      }
      this.selectedSnack = snack
    },
    
    getModelLabel(modelValue) {
      const model = AVAILABLE_MODELS.find(m => m.value === modelValue)
      return model ? model.label : modelValue
    }
  }
}
</script>

<style scoped>
.search-results-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: var(--spacing-lg) var(--spacing-md);
}

.search-area {
  margin-bottom: var(--spacing-lg);
}

.search-info {
  background: white;
  border: 3px solid var(--color-border-light);
  border-radius: var(--radius-md);
  padding: var(--spacing-md);
  margin-bottom: var(--spacing-lg);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  animation: fadeIn 0.5s ease-out;
}

.search-query {
  font-size: 1.2em;
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-xs);
}

.search-query strong {
  color: var(--color-primary);
  font-weight: 700;
}

.search-meta {
  font-size: 0.95em;
  color: #666;
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-xs);
  align-items: center;
}

.model-badge {
  background: var(--color-primary);
  color: white;
  padding: 3px 10px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.9em;
}

.divider {
  color: #ccc;
  margin: 0 var(--spacing-xs);
}

.search-meta strong {
  color: var(--color-primary);
  font-weight: 700;
}

/* 響應式設計 */
@media (max-width: 768px) {
  .search-meta {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .divider {
    display: none;
  }
}
</style>