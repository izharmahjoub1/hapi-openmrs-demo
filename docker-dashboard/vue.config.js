const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  
  // Development server configuration
  devServer: {
    port: 8080,
    host: '0.0.0.0',
    allowedHosts: 'all',
    client: {
      webSocketURL: 'ws://0.0.0.0:8080/ws'
    }
  },
  
  // Production build configuration
  publicPath: process.env.NODE_ENV === 'production' ? '/' : '/',
  
  // Output directory
  outputDir: 'dist',
  
  // Assets directory
  assetsDir: 'static',
  
  // Production source map
  productionSourceMap: false,
  
  // CSS configuration
  css: {
    extract: process.env.NODE_ENV === 'production',
    sourceMap: false
  },
  
  // Webpack configuration
  configureWebpack: {
    resolve: {
      alias: {
        '@': require('path').resolve(__dirname, 'src')
      }
    }
  },
  
  // Chain webpack configuration
  chainWebpack: config => {
    // Optimize chunks
    config.optimization.splitChunks({
      chunks: 'all',
      cacheGroups: {
        vendor: {
          name: 'chunk-vendors',
          test: /[\\/]node_modules[\\/]/,
          priority: 10,
          chunks: 'initial'
        },
        common: {
          name: 'chunk-common',
          minChunks: 2,
          priority: 5,
          chunks: 'initial',
          reuseExistingChunk: true
        }
      }
    })
  }
})
