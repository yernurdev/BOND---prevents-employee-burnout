import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [react()],
  // The .env of the whole repository. Only variables that start with VITE_ get into the bundle.
  envDir: '../..',
  // The backend allows this origin (CORS_ALLOWED_ORIGINS), so another port would not work.
  server: { port: 5173, strictPort: true },
  test: { environment: 'jsdom', setupFiles: './src/test/setup.ts', css: false },
});
