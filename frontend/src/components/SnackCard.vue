<template>
  <div class="snack-card" @click="handleClick">
    <div class="card-badge"></div>
    <!-- 圖片區域 - 可點擊 -->
    <div class="image-wrapper" @click="handleClick">
      <img :src="snack.image" :alt="snack.name" class="snack-image" />
    </div>
    <div class="snack-content">
      <h3 class="snack-title">{{ snack.name }}</h3>
      <p class="snack-description">{{ snack.description }}</p>
      <!-- 只在有 score 時顯示 -->
      <div v-if="showScore && snack.score" class="snack-score">
        相似度：{{ (snack.score * 100).toFixed(0) }}%
      </div>
      <!-- 搜尋店家按鈕 -->
      <button @click="handleClick" class="store-btn">
        📍 搜尋店家
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SnackCard',
  props: {
    snack: {
      type: Object,
      required: true
    },
    showScore: {
      type: Boolean,
      default: false
    }
  },
  methods: {
    handleClick() {
      this.$emit('card-click', this.snack)
    }
  }
}
</script>

<style scoped>
.snack-card {
  background: var(--color-bg-card);
  border: 4px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
  box-shadow: var(--shadow-card);
  transition: all var(--transition-normal);
  position: relative;
  animation: fadeIn 0.6s ease-out;
  display: flex;
  flex-direction: column;
}

.snack-card:hover {
  transform: translateY(-5px) rotate(-1deg);
  box-shadow: var(--shadow-hover);
}

.card-badge {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 40px;
  height: 40px;
  background: var(--color-primary);
  border-radius: 50%;
  border: 3px solid var(--color-accent);
  z-index: 10;
}

.image-wrapper {
  cursor: pointer;
  overflow: hidden;
  position: relative;
}

.snack-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-bottom: 4px solid var(--color-border);
  transition: transform var(--transition-slow);
}

.image-wrapper:hover .snack-image {
  transform: scale(1.08);
}

.snack-content {
  padding: var(--spacing-md);
  background: repeating-linear-gradient(
    0deg,
    var(--color-bg-card),
    var(--color-bg-card) 2px,
    var(--color-bg-secondary) 2px,
    var(--color-bg-secondary) 4px
  );
  flex: 1;
  display: flex;
  flex-direction: column;
}

.snack-title {
  font-size: 1.5em;
  color: var(--color-primary-dark);
  margin-bottom: var(--spacing-xs);
  font-weight: 900;
  text-shadow: 2px 2px 0 var(--color-accent);
}

.snack-description {
  color: var(--color-text-secondary);
  line-height: 1.8;
  font-size: 0.95em;
  font-weight: 500;
  margin-bottom: var(--spacing-sm);
  flex: 1;
  /* 限制描述高度，避免卡片不一致 */
  display: -webkit-box;
  /* -webkit-line-clamp: 3; */
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.snack-score {
  margin-bottom: var(--spacing-sm);
  padding: var(--spacing-xs);
  border-top: 2px dashed var(--color-border-light);
  border-bottom: 2px dashed var(--color-border-light);
  color: var(--color-primary);
  font-weight: 700;
  text-align: center;
}

/* 搜尋店家按鈕 */
.store-btn {
  width: 100%;
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  color: var(--color-accent);
  border: 3px solid var(--color-primary-dark);
  padding: 12px;
  border-radius: var(--radius-sm);
  font-size: 1.1em;
  font-weight: 700;
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-button);
  margin-top: auto;
}

.store-btn:hover {
  transform: translateY(-3px);
  box-shadow: 5px 5px 0 rgba(0, 0, 0, 0.4);
}

.store-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 rgba(0, 0, 0, 0.3);
}

/* 卡片進場動畫 - 交錯效果 */
@media (prefers-reduced-motion: no-preference) {
  .snack-card:nth-child(1) { animation-delay: 0s; }
  .snack-card:nth-child(2) { animation-delay: 0.1s; }
  .snack-card:nth-child(3) { animation-delay: 0.2s; }
  .snack-card:nth-child(4) { animation-delay: 0.3s; }
  .snack-card:nth-child(5) { animation-delay: 0.4s; }
  .snack-card:nth-child(6) { animation-delay: 0.5s; }
}

/* 響應式設計 */
@media (max-width: 768px) {
  .snack-image {
    height: 180px;
  }
  
  .snack-title {
    font-size: 1.3em;
  }
  
  .store-btn {
    font-size: 1em;
    padding: 10px;
  }
}
</style>