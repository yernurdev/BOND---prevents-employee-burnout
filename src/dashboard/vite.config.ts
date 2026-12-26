import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [react()],
  // .env is in the repo root
  envDir: '../..',
  // CORS allows only this port
  server: { port: 5173, strictPort: true },
  test: {
    environment: 'jsdom',
    testTimeout: 20_000,
    setupFiles: './src/test/setup.ts',
    css: false,
  },
});
