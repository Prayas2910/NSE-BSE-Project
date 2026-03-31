import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/', // Explicitly tell Vite it's served from the root
  server: {
    host: true, // Allows access via network IP (0.0.0.0)
    allowedHosts: true, // This can help with proxy-related 404s
    port: 5173,
  },
})