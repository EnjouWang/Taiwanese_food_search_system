<template>
  <div class="random-page">
    <div class="random-container">
      <!-- 標題 -->
      <h1 class="page-title">今天吃什麼？</h1>
      <p class="page-subtitle">讓命運決定你的美食！</p>

      <!-- 抽籤按鈕 -->
      <button 
        class="random-btn"
        :class="{ 'spinning': isSpinning }"
        @click="drawRandom"
        :disabled="isSpinning"
      >
        <span class="btn-icon">{{ isSpinning ? '🎰' : '🎲' }}</span>
        <span class="btn-text">{{ isSpinning ? '抽籤中...' : '抽一個！' }}</span>
      </button>

      <!-- 結果顯示 -->
      <transition name="result-fade">
        <div v-if="randomDish" class="result-card">
          <div class="result-header">
            <span class="result-badge">✨ 今天就吃這個 ✨</span>
          </div>
          
          <img 
            :src="randomDish.image" 
            :alt="randomDish.name" 
            class="result-image"
          />
          
          <div class="result-content">
            <h4 class="result-title">{{ randomDish.name }}</h4>
            <p class="result-description">{{ randomDish.description }}</p>
          </div>
          
          <button 
            class="detail-btn"
            @click="showDetail = true"
          >
            查看詳情
          </button>
        </div>
      </transition>

      <!-- 使用說明 -->
      <div v-if="!randomDish" class="instruction">
        <p>🎯 點擊按鈕，隨機抽選一道台灣小吃</p>
        <p>🍜 解決選擇困難</p>
      </div>
    </div>

    <!-- 詳情彈窗 -->
    <SnackDetailModal
      v-if="showDetail && randomDish"
      :snack="randomDish"
      @close="showDetail = false"
    />
  </div>
</template>

<script>
import SnackDetailModal from '../components/SnackDetailModal.vue'
import api from '../services/api'

export default {
  name: 'RandomPage',
  components: {
    SnackDetailModal
  },
  data() {
    return {
      randomDish: null,
      isSpinning: false,
      showDetail: false
    }
  },
  methods: {
    async drawRandom() {
      this.isSpinning = true
      this.randomDish = null
      
      try {
        // 模擬抽籤動畫延遲
        await new Promise(resolve => setTimeout(resolve, 1500))
        
        // 呼叫後端 API
        const response = await api.getRandomDish()
        this.randomDish = response.data
        
      } catch (error) {
        console.error('抽籤失敗:', error)
        alert('抽籤失敗，請檢查後端伺服器是否啟動\n（後端需要實作 /random/ 端點）')
      } finally {
        this.isSpinning = false
      }
    }
  }
}
</script>

<style scoped>
.random-page {
  min-height: calc(100vh - 200px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-xl) var(--spacing-md);
}

.random-container {
  max-width: 600px;
  width: 100%;
  text-align: center;
}

.page-title {
  font-size: 3em;
  color: var(--color-primary-dark);
  text-shadow: 3px 3px 0 var(--color-accent);
  margin-bottom: var(--spacing-sm);
  animation: fadeIn 0.6s ease-out;
}

.page-subtitle {
  font-size: 1.3em;
  color: var(--color-text-secondary);
  font-weight: 600;
  margin-bottom: var(--spacing-xl);
  animation: fadeIn 0.8s ease-out;
}

.random-btn {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  color: white;
  border: 5px solid var(--color-border);
  padding: var(--spacing-lg) var(--spacing-xl);
  border-radius: 50px;
  font-size: 1.5em;
  font-weight: 900;
  cursor: pointer;
  box-shadow: 0 8px 20px rgba(220, 20, 60, 0.4);
  transition: all var(--transition-normal);
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-sm);
  animation: fadeIn 1s ease-out;
}

.random-btn:hover:not(:disabled) {
  transform: translateY(-5px) scale(1.05);
  box-shadow: 0 12px 30px rgba(220, 20, 60, 0.6);
}

.random-btn:disabled {
  opacity: 0.8;
  cursor: not-allowed;
}

.random-btn.spinning {
  animation: shake 0.5s ease-in-out infinite;
}

@keyframes shake {
  0%, 100% { transform: translateX(0) rotate(0deg); }
  25% { transform: translateX(-5px) rotate(-5deg); }
  75% { transform: translateX(5px) rotate(5deg); }
}

.btn-icon {
  font-size: 1.5em;
  animation: bounce 1s ease-in-out infinite;
}

.btn-text {
  letter-spacing: 2px;
}

.instruction {
  margin-top: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: white;
  border: 3px solid var(--color-border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  animation: fadeIn 1.2s ease-out;
}

.instruction p {
  font-size: 1.1em;
  color: var(--color-text-secondary);
  margin: var(--spacing-xs) 0;
  font-weight: 500;
}

/* 結果卡片 */
.result-card {
  margin-top: var(--spacing-xl);
  background: white;
  border: 5px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.result-header {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  padding: var(--spacing-md);
}

.result-badge {
  color: var(--color-accent);
  font-size: 1.3em;
  font-weight: 900;
  letter-spacing: 2px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
}

.result-image {
  width: 100%;
  height: 300px;
  object-fit: cover;
  border-bottom: 4px solid var(--color-border);
}

.result-content {
  padding: var(--spacing-lg);
  text-align: left;
}

.result-title {
  font-size: 2.5em;
  color: var(--color-primary-dark);
  text-shadow: 2px 2px 0 var(--color-accent);
  margin-bottom: var(--spacing-md);
  text-align: center;
}

.result-description {
  font-size: 1.1em;
  color: var(--color-text-body);
  line-height: 1.8;
  margin-bottom: var(--spacing-md);
}

.result-tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-xs);
  margin-bottom: var(--spacing-md);
}

.tag {
  background: var(--color-primary);
  color: var(--color-accent);
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.9em;
  font-weight: 700;
  border: 2px solid var(--color-primary-dark);
}

.result-region {
  font-size: 1.1em;
  color: var(--color-text-secondary);
  font-weight: 600;
  text-align: center;
  padding-top: var(--spacing-md);
  border-top: 2px dashed var(--color-border-light);
}

.detail-btn {
  width: 100%;
  background: var(--color-secondary);
  color: var(--color-text-primary);
  border: 3px solid var(--color-border);
  padding: var(--spacing-md);
  font-size: 1.1em;
  font-weight: 700;
  cursor: pointer;
  transition: all var(--transition-normal);
}

.detail-btn:hover {
  background: var(--color-accent);
  transform: translateY(-2px);
}

/* 結果淡入動畫 */
.result-fade-enter-active {
  animation: resultAppear 0.8s ease-out;
}

@keyframes resultAppear {
  0% {
    opacity: 0;
    transform: scale(0.8) rotateY(90deg);
  }
  100% {
    opacity: 1;
    transform: scale(1) rotateY(0);
  }
}

/* 響應式設計 */
@media (max-width: 768px) {
  .page-title {
    font-size: 2em;
  }
  
  .random-btn {
    font-size: 1.2em;
    padding: var(--spacing-md) var(--spacing-lg);
  }
  
  .result-image {
    height: 200px;
  }
  
  .result-title {
    font-size: 2em;
  }
}
</style>