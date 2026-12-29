import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// Vercel sets this at build time; it makes the social preview URLs absolute.
const host = process.env.VERCEL_PROJECT_PRODUCTION_URL;

export default defineConfig({
  site: host ? `https://${host}` : 'http://localhost:4321',
  devToolbar: { enabled: false },
  vite: { plugins: [tailwindcss()] },
});
