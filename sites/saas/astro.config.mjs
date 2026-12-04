// @ts-check
import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// Absolute site URL is needed for canonical + Open Graph URLs.
// On Vercel, VERCEL_PROJECT_PRODUCTION_URL is set automatically at build time;
// SITE_URL overrides it (e.g. once a custom domain is attached).
const site =
  process.env.SITE_URL ??
  (process.env.VERCEL_PROJECT_PRODUCTION_URL
    ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`
    : 'http://localhost:4321');

// https://astro.build/config
export default defineConfig({
  site,
  vite: {
    plugins: [tailwindcss()],
  },
});
