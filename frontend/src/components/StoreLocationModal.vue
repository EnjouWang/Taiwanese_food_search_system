<template>
  <div class="modal-overlay" @click="handleOverlayClick">
    <div class="modal-content" @click.stop>
      <button class="close-btn" @click="closeModal">✕</button>
      
      <div class="modal-body">
        <!-- 左側：圖片 -->
        <div class="image-section">
          <img :src="snack.image" :alt="snack.name" class="snack-image" />
          <h2 class="snack-title">{{ snack.name }}</h2>
          <p v-if="snack.name_en" class="snack-title-en">{{ snack.name_en }}</p>
        </div>
        
        <!-- 右側：地圖 -->
        <div class="map-section">
          <div class="section-header">
            <h3 class="section-title">📍 店家位置</h3>
            <button @click="openInGoogleMaps" class="open-maps-btn">
              🗺️ 在 Google Maps 中開啟
            </button>
          </div>
          
          <!-- Google Maps 嵌入式地圖 -->
          <div class="map-container">
            <iframe
              :src="mapEmbedUrl"
              width="100%"
              height="100%"
              style="border:0;"
              allowfullscreen=""
              loading="lazy"
              referrerpolicy="no-referrer-when-downgrade"
            ></iframe>
          </div>
          
          <p class="map-hint">
            💡 提示：地圖顯示「{{ snack.name }} 台南」的搜尋結果
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'StoreLocationModal',
  props: {
    snack: {
      type: Object,
      required: true
    }
  },
  data() {
    return {
      // 從環境變數讀取 API Key
      apiKey: process.env.VUE_APP_GOOGLE_MAPS_API_KEY || '',
      isDevelopment: process.env.NODE_ENV === 'development'
    }
  },
  computed: {
    // 檢查是否有 API Key
    hasApiKey() {
      return this.apiKey && this.apiKey.length > 0
    },
    // Google Maps 嵌入式地圖 URL
    mapEmbedUrl() {
      // 使用 Google Maps Embed API
      // 注意：生產環境建議使用 API Key
      const query = encodeURIComponent(`${this.snack.name} 台南`)
    //   return `https://www.google.com/maps/embed/v1/search?key=${this.apiKey}&q=${query}&zoom=13`
      
      // 如果沒有 API Key，可以用這個（但功能受限）：
      return `https://maps.google.com/maps?q=${query}&t=&z=13&ie=UTF8&iwloc=&output=embed`
    }
  },
  mounted() {
    document.body.style.overflow = 'hidden'
    console.log('StoreLocationModal - 店家資訊:', this.snack)
  },
  beforeUnmount() {
    document.body.style.overflow = ''
  },
  methods: {
    closeModal() {
      this.$emit('close')
    },
    handleOverlayClick() {
      this.closeModal()
    },
    openInGoogleMaps() {
      // 使用後端提供的 map_url 或自己生成
      const url = this.snack.map_url || `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(this.snack.name + ' 台南')}`
      window.open(url, '_blank')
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
  max-width: 1200px;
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
  grid-template-columns: 350px 1fr;
  gap: var(--spacing-lg);
  padding: var(--spacing-lg);
}

/* 左側：圖片區 */
.image-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.snack-image {
  width: 100%;
  height: 350px;
  object-fit: cover;
  border-radius: var(--radius-md);
  border: 4px solid var(--color-border);
  box-shadow: var(--shadow-card);
}

.snack-title {
  font-size: 2em;
  color: var(--color-primary-dark);
  text-shadow: 2px 2px 0 var(--color-accent);
  text-align: center;
  margin: 0;
}

.snack-title-en {
  font-size: 1.2em;
  color: var(--color-text-secondary);
  text-align: center;
  font-weight: 600;
  margin: 0;
}

/* 右側：地圖區 */
.map-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--spacing-sm);
}

.section-title {
  font-size: 1.5em;
  color: var(--color-primary);
  margin: 0;
  font-weight: 700;
}

.open-maps-btn {
  background: var(--color-primary);
  color: var(--color-accent);
  border: 3px solid var(--color-primary-dark);
  padding: 10px 20px;
  border-radius: 25px;
  font-weight: 700;
  font-size: 1em;
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-button);
}

.open-maps-btn:hover {
  transform: translateY(-2px);
  box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.3);
}

.map-container {
  background: white;
  border: 4px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
  height: 450px;
  box-shadow: var(--shadow-card);
}

.map-hint {
  background: var(--color-bg-secondary);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-sm);
  border: 2px solid var(--color-border-light);
  color: var(--color-text-secondary);
  font-size: 0.95em;
  text-align: center;
  margin: 0;
}

/* 響應式設計 */
@media (max-width: 968px) {
  .modal-body {
    grid-template-columns: 1fr;
  }
  
  .snack-image {
    height: 250px;
  }
  
  .map-container {
    height: 350px;
  }
}

@media (max-width: 480px) {
  .section-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .open-maps-btn {
    width: 100%;
  }
  
  .map-container {
    height: 300px;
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