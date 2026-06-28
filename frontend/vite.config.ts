// TRACE: FR-065, ADR-003, TASK-036
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/incidents': {
        target: 'http://localhost:7071',
        changeOrigin: true,
      },
    },
  },
})
