<template>
  <div class="results-section">
    <div v-if="isLoading" class="loading-state">
      <div class="loading-spinner"></div>
      <p class="loading-text">搜尋中...</p>
    </div>
    
    <div v-else-if="results.length > 0" class="results-container">
      <div class="decoration-line">
        <span>🍜 ═══════════ 🥟</span>
      </div>
      
      <h2 class="results-title">
        找到 {{ results.length }} 個結果
      </h2>
      
      <div class="results-grid">
        <SnackCard
          v-for="snack in results"
          :key="snack.id"
          :snack="snack"
          :show-score="showScore"
          @card-click="handleCardClick"
        />
      </div>
      
      <div class="decoration-line">
        <span>🥢 ═══════════ 🍵</span>
      </div>
    </div>
    
    <div v-else-if="hasSearched" class="no-results">
      <div class="no-results-icon">😢</div>
      <p class="no-results-text">沒有找到相關的小吃...</p>
      <p class="no-results-hint">試試看其他關鍵字或上傳不同的圖片</p>
    </div>
    
    <div v-else class="empty-state">
      <div class="empty-icon">🔍</div>
      <p class="empty-text">開始搜尋，探索台灣美味小吃！</p>
    </div>
  </div>
</template>

<script>
import SnackCard from './SnackCard.vue'

export default {
  name: 'ResultsGrid',
  components: {
    SnackCard
  },
  props: {
    results: {
      type: Array,
      default: () => []
    },
    isLoading: {
      type: Boolean,
      default: false
    },
    hasSearched: {
      type: Boolean,
      default: false
    },
    showScore: {
      type: Boolean,
      default: true
    }
  },
  methods: {
    handleCardClick(snack) {
      console.log('ResultsGrid 收到卡片點擊:', snack)
      this.$emit('card-click', snack)
    }
  }
}
</script>

<style scoped>
.results-section {
  margin-top: var(--spacing-xl);
  min-height: 300px;
}

/* 載入狀態 */
.loading-state {
  text-align: center;
  padding: var(--spacing-xl) 0;
  animation: fadeIn 0.3s ease-out;
}

.loading-spinner {
  width: 60px;
  height: 60px;
  border: 6px solid var(--color-bg-secondary);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  margin: 0 auto var(--spacing-md);
  animation: spin 1s linear infinite;
}

.loading-text {
  font-size: 1.3em;
  font-weight: 700;
  color: var(--color-primary-dark);
}

/* 結果容器 */
.results-container {
  animation: fadeIn 0.6s ease-out;
}

.decoration-line {
  text-align: center;
  margin: var(--spacing-lg) 0;
  font-size: 1.5em;
  color: var(--color-primary);
}

.results-title {
  text-align: center;
  font-size: 2em;
  color: var(--color-primary-dark);
  margin-bottom: var(--spacing-xl);
  text-shadow: 2px 2px 0 var(--color-accent);
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--spacing-lg);
  margin: var(--spacing-xl) 0;
}

/* 無結果狀態 */
.no-results {
  text-align: center;
  padding: var(--spacing-xl) var(--spacing-md);
  background: white;
  border: 4px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  max-width: 500px;
  margin: var(--spacing-xl) auto;
  animation: fadeIn 0.6s ease-out;
}

.no-results-icon {
  font-size: 5em;
  margin-bottom: var(--spacing-md);
}

.no-results-text {
  font-size: 1.5em;
  font-weight: 700;
  color: var(--color-primary-dark);
  margin-bottom: var(--spacing-sm);
}

.no-results-hint {
  color: #666;
  font-size: 1em;
}

/* 空狀態（未搜尋） */
.empty-state {
  text-align: center;
  padding: var(--spacing-xl) var(--spacing-md);
  animation: fadeIn 0.6s ease-out;
}

.empty-icon {
  font-size: 5em;
  margin-bottom: var(--spacing-md);
  opacity: 0.5;
}

.empty-text {
  font-size: 1.3em;
  color: #999;
}

/* 響應式設計 */
@media (max-width: 1200px) {
  .results-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  .results-grid {
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: var(--spacing-md);
  }
  
  .results-title {
    font-size: 1.5em;
  }
  
  .decoration-line {
    font-size: 1.2em;
  }
}

@media (max-width: 480px) {
  .results-grid {
    grid-template-columns: 1fr;
  }
}
</style>