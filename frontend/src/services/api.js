import axios from 'axios'

// API 基礎 URL（根據你的 Django 設定調整）
const API_BASE_URL = process.env.VUE_APP_API_URL || (process.env.NODE_ENV === 'production' ? '' : 'http://localhost:8000')

// 創建 axios 實例
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  },
  timeout: 30000 // 30 秒超時
})

// API 服務
export default {
  /**
   * 文字搜尋
   * @param {string} query - 搜尋關鍵字
   * @param {string} model - 模型選擇 (vit_b32, vit_b16, vit_l14)
   * @returns {Promise}
   */
  searchByText(query, model = 'vit_b32') {
    return apiClient.get('/api/search/', {
      params: {
        q: query,
        model: model
      }
    })
  },

  /**
   * 圖片搜尋
   * @param {File} imageFile - 圖片檔案
   * @param {string} model - 模型選擇
   * @returns {Promise}
   */
  searchByImage(imageFile, model = 'vit_b32') {
    const formData = new FormData()
    formData.append('image_query', imageFile)
    formData.append('model', model)
    
    return apiClient.post('/api/search/image/', formData, {
      headers: {
        // 設定為 multipart/form-data，Axios 會自動處理 boundary
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 隨機抽取一個食物
   * @returns {Promise}
   */
  getRandomDish() {
    return apiClient.get('/api/random/')
  }
}

// 可用的模型列表
export const AVAILABLE_MODELS = [
  { value: 'vit_b32', label: 'ViT-B/32 (預設，快速)' },
  { value: 'vit_b16', label: 'ViT-B/16 (平衡)' },
  { value: 'vit_l14', label: 'ViT-L/14 (高精度)' }
]