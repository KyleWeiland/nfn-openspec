import { defineConfig } from 'astro/config';

// https://astro.build/config
export default defineConfig({
  output: 'static',
  // Served from the root of the custom domain. Revert both of these to
  // base: '/nfn-openspec/' if the site moves back to github.io.
  site: 'https://nofrills.news',
  base: '/',
  build: {
    assets: '_assets'
  },
  // Astro 7 changed the default to 'jsx', which removes the whitespace between
  // inline elements (React's rules): the nav links and the "date · source"
  // bylines would run together. true keeps HTML's rules, as in Astro 4 to 6.
  compressHTML: true,
  // Astro 7 minifies CSS with Lightning CSS for the newest browsers only, which
  // rewrites `@media (min-width: 768px)` as `(width>=768px)`: browsers from
  // before 2023 ignore that and fall back to the mobile layout. These are the
  // browsers Astro 4 (Vite 5's default target) built for, so support is unchanged.
  vite: {
    build: {
      cssTarget: ['chrome87', 'edge88', 'firefox78', 'safari14'],
    },
  },
  prefetch: {
    prefetchAll: true,
    defaultStrategy: 'viewport',
  }
});
