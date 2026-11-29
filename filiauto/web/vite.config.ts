import { defineConfig } from 'vite'

export default defineConfig({
  server: {
    host: '0.0.0.0',
    port: 8769,
    allowedHosts: ['127.0.0.1', 'localhost', 'frontend'],
    watch: process.env.FILIAUTO_VITE_POLL === '1' ? {usePolling: true, interval: 2500} : undefined,
    proxy: {
      '/robots.txt': { target: 'http://backend:8000', changeOrigin: false },
      '/api': { target: 'http://backend:8000', changeOrigin: false },
    },
  },
})
