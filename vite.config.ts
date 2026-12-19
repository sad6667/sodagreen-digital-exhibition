import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          three: ['three'],
          framework: ['react', 'react-dom/client', 'react-router-dom'],
          motion: ['framer-motion'],
        },
      },
    },
  },
})
