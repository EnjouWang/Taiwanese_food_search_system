const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,

  // 編譯後輸出到 Django 的 static 目錄
  outputDir: '../BIR_final_project/food_search/static/vue',

  // 不生成 source map
  productionSourceMap: false,
  
  // 開發伺服器配置
  devServer: {
    port: 8080,
    open: true,  // 自動開啟瀏覽器
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/static/dataset_images': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  },
  
  // 生產環境配置
  publicPath: process.env.NODE_ENV === 'production' ? '/static/' : '/'
})