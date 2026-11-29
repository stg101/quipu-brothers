import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  // Multi-página: la app principal (index.html) y la prueba aislada de la yupana
  // (yupana.html) se construyen como entradas independientes, cada una con su URL.
  build: { rollupOptions: { input: { main: 'index.html', yupana: 'yupana.html' } } },
  server: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
  preview: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
});
