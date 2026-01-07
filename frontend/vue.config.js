const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  
  // 開發伺服器配置
  devServer: {
    port: 8080,
    open: true,  // 自動開啟瀏覽器
    proxy: {
      // 當後端 API 完成後，取消註解以下配置
      // '/api': {
      //   target: 'http://localhost:8000',
      //   changeOrigin: true
      // }
    }
  },
  
  // 生產環境配置
  publicPath: process.env.NODE_ENV === 'production' ? '/static/' : '/'
})