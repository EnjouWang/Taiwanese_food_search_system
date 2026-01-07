<template>
  <div class="modal-overlay" @click="handleOverlayClick">
    <div class="modal-content" @click.stop>
      <button class="close-btn" @click="closeModal">✕</button>
      
      <div class="modal-body">
        <img :src="snack.image" :alt="snack.name" class="modal-image" />
        
        <div class="modal-info">
          <h2 class="modal-title">{{ snack.name }}</h2>
          
          <div class="info-section">
            <h3 class="section-title">📝 介紹</h3>
            <p class="description">{{ snack.description }}</p>
          </div>        
          
          <!-- <div v-if="snack.score" class="info-section">
            <h3 class="section-title">🎯 相似度</h3>
            <div class="score-bar">
              <div
                class="score-fill"
                :style="{ width: (snack.score * 100) + '%' }"
              ></div>
              <span class="score-text">{{ (snack.score * 100).toFixed(0) }}%</span>
            </div>
          </div> -->
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SnackDetailModal',
  props: {
    snack: {
      type: Object,
      required: true
    }
  },
  mounted() {
    // 防止背景滾動
    document.body.style.overflow = 'hidden'
  },
  beforeUnmount() {
    // 恢復背景滾動
    document.body.style.overflow = ''
  },
  methods: {
    closeModal() {
      this.$emit('close')
    },
    handleOverlayClick() {
      this.closeModal()
    }
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  padding: var(--spacing-md);
  animation: fadeIn 0.3s ease-out;
}

.modal-content {
  background: var(--color-bg-card);
  border: 5px solid var(--color-border);
  border-radius: var(--radius-lg);
  max-width: 900px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
  box-shadow: 0 10px 50px rgba(0, 0, 0, 0.5);
  animation: slideInUp 0.4s ease-out;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.close-btn {
  position: absolute;
  top: 15px;
  right: 15px;
  background: var(--color-primary);
  color: white;
  border: 3px solid var(--color-primary-dark);
  width: 45px;
  height: 45px;
  border-radius: 50%;
  font-size: 1.5em;
  font-weight: bold;
  cursor: pointer;
  z-index: 10;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-button);
}

.close-btn:hover {
  transform: rotate(90deg) scale(1.1);
  background: var(--color-primary-dark);
}

.modal-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-lg);
  padding: var(--spacing-lg);
}

.modal-image {
  width: 100%;
  height: 400px;
  object-fit: cover;
  border-radius: var(--radius-md);
  border: 4px solid var(--color-border);
}

.modal-info {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.modal-title {
  font-size: 2.5em;
  color: var(--color-primary-dark);
  text-shadow: 3px 3px 0 var(--color-accent);
  margin-bottom: var(--spacing-sm);
}

.info-section {
  background: white;
  padding: var(--spacing-md);
  border-radius: var(--radius-sm);
  border: 3px solid var(--color-border-light);
}

.section-title {
  font-size: 1.2em;
  color: var(--color-primary);
  margin-bottom: var(--spacing-sm);
  font-weight: 700;
}

.description {
  color: var(--color-text-body);
  line-height: 1.8;
}

.region {
  color: var(--color-text-secondary);
  font-weight: 600;
  font-size: 1.1em;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-xs);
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

.score-bar {
  position: relative;
  height: 40px;
  background: var(--color-bg-secondary);
  border-radius: 20px;
  overflow: hidden;
  border: 3px solid var(--color-border-light);
}

.score-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary) 0%, var(--color-accent) 100%);
  transition: width 0.8s ease-out;
}

.score-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: var(--color-text-primary);
  font-weight: 700;
  font-size: 1.1em;
  z-index: 1;
  text-shadow: 1px 1px 2px white;
}

/* 響應式設計 */
@media (max-width: 768px) {
  .modal-body {
    grid-template-columns: 1fr;
  }
  
  .modal-image {
    height: 250px;
  }
  
  .modal-title {
    font-size: 2em;
  }
}

/* 滾動條樣式 */
.modal-content::-webkit-scrollbar {
  width: 8px;
}

.modal-content::-webkit-scrollbar-track {
  background: var(--color-bg-secondary);
}

.modal-content::-webkit-scrollbar-thumb {
  background: var(--color-border-light);
  border-radius: 4px;
}
</style>