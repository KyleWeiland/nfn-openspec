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
  prefetch: {
    prefetchAll: true,
    defaultStrategy: 'viewport',
  }
});
