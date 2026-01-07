<template>
  <div class="snack-card" @click="handleClick">
    <div class="card-badge"></div>
    <img :src="snack.image" :alt="snack.name" class="snack-image" />
    <div class="snack-content">
      <h3 class="snack-title">{{ snack.name }}</h3>
      <p class="snack-description">{{ snack.description }}</p>
      <div v-if="showScore" class="snack-score">
        相似度：{{ (snack.score * 100).toFixed(0) }}%
      </div>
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
  cursor: pointer;
  position: relative;
  animation: fadeIn 0.6s ease-out;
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

.snack-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-bottom: 4px solid var(--color-border);
  transition: transform var(--transition-slow);
}

.snack-card:hover .snack-image {
  transform: scale(1.05);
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
}

.snack-tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-xs);
  margin-bottom: var(--spacing-sm);
}

.tag {
  background: var(--color-primary);
  color: var(--color-accent);
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.85em;
  font-weight: 700;
  border: 2px solid var(--color-primary-dark);
  box-shadow: 2px 2px 0 rgba(0, 0, 0, 0.2);
  transition: transform var(--transition-fast);
}

.tag:hover {
  transform: scale(1.05);
}

.snack-score {
  margin-top: var(--spacing-sm);
  padding-top: var(--spacing-sm);
  border-top: 2px dashed var(--color-border-light);
  color: var(--color-primary);
  font-weight: 700;
  text-align: center;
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
}
</style>