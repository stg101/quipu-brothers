import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  // La raíz abre el Reto; el recorrido, slides y metodología tienen entradas propias.
  build: { rollupOptions: { input: { main: 'index.html', reto: 'reto.html', recorrido: 'recorrido.html', slides: 'slides.html', metodologia: 'metodologia.html', yupana: 'yupana.html' } } },
  server: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
  preview: { host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': 'http://127.0.0.1:5174' } },
});
