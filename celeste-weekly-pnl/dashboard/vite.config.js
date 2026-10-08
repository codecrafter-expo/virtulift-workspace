import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'

// data/pnl.json lives OUTSIDE this app dir (../data). It is imported as a module so
// Rollup inlines it into the bundle at build time -> the built app is fully
// self-contained and needs no server, no fetch, no network.
// PNL_DATA is a dry-run seam only: it lets you build the app against a what-if
// copy of the dataset (e.g. a filled COGS ladder) without touching data/pnl.json.
// Unset - which is the normal case - it resolves to exactly ../data/pnl.json.
const PNL = process.env.PNL_DATA || fileURLToPath(new URL('../data/pnl.json', import.meta.url))

export default defineConfig({
  base: './',
  plugins: [react()],
  resolve: {
    alias: { '@pnl': PNL },
  },
  server: {
    // allow the dev server to read the sibling data/ dir
    fs: { allow: ['..'] },
  },
  build: {
    outDir: 'dist',
    assetsInlineLimit: 0,
  },
})
