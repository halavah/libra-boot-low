import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'
import { demoApi } from './mock-api.mjs'

const root = dirname(fileURLToPath(import.meta.url))
export default defineConfig({
  plugins: [vue(), demoApi()],
  resolve: {
    alias: [
      { find: '@/service/shop', replacement: resolve(root, 'generated/shop/products/05-web/service') },
      { find: '@', replacement: resolve(root, 'src') }
    ]
  },
  server: { host: '127.0.0.1', port: 18780, strictPort: true }
})
