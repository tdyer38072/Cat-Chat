import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export default defineConfig({
  plugins: [react()],
  
  // FIX: Set the base path to '/' for Flask serving
  base: '/',
  
  server: {
    port: 3000,
    host: 'localhost',
    proxy: {
      '/api': 'http://localhost:5000'
    }
  },
  
  build: {
    outDir: 'dist',
    // FIX: Ensure assets are referenced correctly
    assetsDir: 'assets',
    rollupOptions: {
      input: path.resolve(__dirname, 'index.html'),
      output: {
        // FIX: Consistent asset naming
        entryFileNames: 'assets/[name]-[hash].js',
        chunkFileNames: 'assets/[name]-[hash].js',
        assetFileNames: 'assets/[name]-[hash].[ext]'
      }
    },
    // FIX: Ensure sourcemaps for debugging
    sourcemap: false
  },
  
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  
  // FIX: Ensure proper asset handling
  publicDir: 'public'
});
