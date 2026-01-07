<template>
  <div class="search-container">
    <!-- 左側：文字搜尋 -->
    <div class="search-section text-search">
      <label class="search-label">🔍 你想要吃什麼？</label>
      <div class="search-controls">
        <select 
          v-model="selectedModel" 
          class="model-select"
          :disabled="isSearching"
        >
          <option 
            v-for="model in availableModels" 
            :key="model.value" 
            :value="model.value"
          >
            {{ model.label }}
          </option>
        </select>
        <input
          v-model="textQuery"
          type="text"
          class="search-input"
          placeholder="請描述你想找的台灣小吃..."
          @keyup.enter="handleTextSearch"
          :disabled="isSearching"
        />        
        <button
          class="search-btn"
          @click="handleTextSearch"
          :disabled="isSearching || !textQuery.trim()"
        >
          {{ isSearching ? '搜尋中...' : '搜尋' }}
        </button>
      </div>
    </div>

    <!-- 右側：圖片上傳 -->
    <div class="search-section image-search">
      <label class="search-label">📸 相片搜尋</label>
      <select 
          v-model="selectedModel" 
          class="model-select"
          :disabled="isSearching"
        >
          <option 
            v-for="model in availableModels" 
            :key="model.value" 
            :value="model.value"
          >
            {{ model.label }}
          </option>
        </select>
      <div
        class="upload-area"
        :class="{ 'dragging': isDragging, 'has-image': previewImage }"
        @click="triggerFileInput"
        @dragover.prevent="onDragOver"
        @dragleave.prevent="onDragLeave"
        @drop.prevent="onDrop"
      >
        <input
          ref="fileInput"
          type="file"
          accept="image/*"
          @change="onFileSelect"
          style="display: none"
        />
        
        <div v-if="!previewImage" class="upload-content">
          <span class="upload-icon">📷</span>
          <span class="upload-text">{{ isDragging ? '放開上傳' : '點擊或拖曳' }}</span>
        </div>
        
        <div v-else class="preview-content">
          <img :src="previewImage" alt="預覽" class="preview-image" />
          <button @click.stop="clearImage" class="clear-btn">✕</button>
        </div>
      </div>
      <button
        v-if="previewImage"
        @click="handleImageSearch"
        class="search-btn image-search-btn"
        :disabled="isSearching"
      >
        {{ isSearching ? '搜尋中...' : '🔍 開始搜尋' }}
      </button>
    </div>
  </div>
</template>

<script>
import { AVAILABLE_MODELS } from '../services/api'

export default {
  name: 'SearchBar',
  props: {
    isSearching: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      textQuery: '',
      selectedModel: 'vit_b32',
      availableModels: AVAILABLE_MODELS,
      isDragging: false,
      previewImage: null,
      selectedFile: null,
      errorMessage: ''
    }
  },
  methods: {
    handleTextSearch() {
      if (!this.isSearching && this.textQuery.trim()) {
        this.$emit('text-search', {
          query: this.textQuery.trim(),
          model: this.selectedModel
        })
      }
    },
    
    triggerFileInput() {
      if (!this.isSearching) {
        this.$refs.fileInput.click()
      }
    },
    
    onDragOver() {
      this.isDragging = true
    },
    
    onDragLeave() {
      this.isDragging = false
    },
    
    onDrop(event) {
      this.isDragging = false
      const files = event.dataTransfer.files
      if (files.length > 0) {
        this.handleFile(files[0])
      }
    },
    
    onFileSelect(event) {
      const files = event.target.files
      if (files.length > 0) {
        this.handleFile(files[0])
      }
    },
    
    handleFile(file) {
      this.errorMessage = ''
      
      if (!file.type.startsWith('image/')) {
        this.errorMessage = '請上傳圖片檔案'
        return
      }
      
      if (file.size > 10 * 1024 * 1024) {
        this.errorMessage = '圖片檔案太大，請選擇小於 10MB 的圖片'
        return
      }
      
      this.selectedFile = file
      const reader = new FileReader()
      reader.onload = (e) => {
        this.previewImage = e.target.result
      }
      reader.readAsDataURL(file)
    },
    
    clearImage() {
      this.previewImage = null
      this.selectedFile = null
      this.errorMessage = ''
      this.$refs.fileInput.value = ''
    },
    
    handleImageSearch() {
      if (this.selectedFile && !this.isSearching) {
        this.$emit('image-search', {
          file: this.selectedFile,
          model: this.selectedModel
        })
      }
    }
  }
}
</script>

<style scoped>
.search-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-lg);
  margin: var(--spacing-lg) 0;
  animation: fadeIn 0.6s ease-out;
}

.search-section {
  background: white;
  border: 4px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--spacing-md);
  box-shadow: var(--shadow-card);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.search-label {
  display: block;
  color: var(--color-primary-dark);
  font-size: 1.1em;
  font-weight: 700;
  text-align: center;
}

.search-controls {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.search-input {
  flex: 1;
  border: 3px solid var(--color-border-light);
  padding: 12px 15px;
  font-size: 1em;
  border-radius: var(--radius-sm);
  background: var(--color-bg-card);
  transition: all var(--transition-normal);
}

.search-input:focus {
  border-color: var(--color-primary);
  background: white;
  box-shadow: 0 0 0 3px rgba(220, 20, 60, 0.1);
}

.model-select {
  padding: 10px 12px;
  border: 3px solid var(--color-border-light);
  border-radius: var(--radius-sm);
  font-size: 0.95em;
  background: var(--color-bg-card);
  cursor: pointer;
  font-weight: 600;
  transition: all var(--transition-normal);
}

.model-select:focus {
  border-color: var(--color-primary);
  outline: none;
}

.search-btn {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  color: var(--color-accent);
  border: 3px solid var(--color-primary-dark);
  padding: 12px 24px;
  border-radius: var(--radius-sm);
  font-size: 1.1em;
  font-weight: 700;
  box-shadow: var(--shadow-button);
  transition: all var(--transition-fast);
  cursor: pointer;
}

.search-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 5px 5px 0 rgba(0, 0, 0, 0.4);
}

.search-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 圖片上傳區域 */
.upload-area {
  border: 3px dashed var(--color-border-light);
  border-radius: var(--radius-sm);
  padding: var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-normal);
  min-height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-secondary);
  position: relative;
}

.upload-area:hover:not(.has-image) {
  border-color: var(--color-primary);
  background: white;
}

.upload-area.dragging {
  border-color: var(--color-primary);
  border-style: solid;
  background: white;
  transform: scale(1.02);
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-xs);
}

.upload-icon {
  font-size: 2em;
}

.upload-text {
  font-size: 0.9em;
  color: #666;
  font-weight: 600;
}

.preview-content {
  width: 100%;
  position: relative;
}

.preview-image {
  max-width: 100%;
  max-height: 150px;
  object-fit: contain;
  border-radius: var(--radius-sm);
}

.clear-btn {
  position: absolute;
  top: -10px;
  right: -10px;
  background: var(--color-primary);
  color: white;
  border: 2px solid var(--color-primary-dark);
  width: 30px;
  height: 30px;
  border-radius: 50%;
  cursor: pointer;
  font-weight: bold;
  transition: all var(--transition-fast);
}

.clear-btn:hover {
  transform: scale(1.1) rotate(90deg);
}

.image-search-btn {
  margin-top: var(--spacing-sm);
  width: 100%;
}

/* 響應式設計 */
@media (max-width: 968px) {
  .search-container {
    grid-template-columns: 1fr;
  }
}
</style>