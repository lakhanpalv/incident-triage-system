// TRACE: NFR-015, TC-193-D, TC-195-D, TC-196-D, TC-197-D, TC-198-D, TASK-036a
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test-setup.ts',
  },
})
