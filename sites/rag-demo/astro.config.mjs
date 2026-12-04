// @ts-check
import { defineConfig } from 'astro/config';

import tailwindcss from '@tailwindcss/vite';

// https://astro.build/config
export default defineConfig({
  devToolbar: { enabled: false },
  vite: {
    plugins: [tailwindcss()],
    server: {
      // local dev: forward /api/* to dev_api.py (on Vercel, api/ask.py serves it directly)
      proxy: { '/api': 'http://127.0.0.1:8787' },
    },
  },
});
