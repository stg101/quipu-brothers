import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import historicalSlides from './historical-slides.mts';

export default defineConfig({
  plugins: [react(), historicalSlides()],
  // La raíz abre el Reto; el recorrido, slides y metodología tienen entradas propias.
  build: { rollupOptions: { input: { main: 'index.html', reto: 'reto.html', recorrido: 'recorrido.html', metodologia: 'metodologia.html', yupana: 'yupana.html' } } },
  server: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
  preview: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
});
