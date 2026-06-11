import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/auth': 'http://localhost:8000',
      '/instrument': 'http://localhost:8000',
      '/borrow': 'http://localhost:8000',
      '/teacher': 'http://localhost:8000',
      '/dashboard': 'http://localhost:8000'
    }
  }
})
