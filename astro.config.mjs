// @ts-check
import { cpSync, globSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { satteri } from '@astrojs/markdown-satteri';
import { defineConfig } from 'astro/config';
import { paperMarkdown } from './src/lib/paper-markdown.mjs';
import { assetUrls } from './scripts/asset-urls.mjs';

// Each Pages preview serves its own assets. Local builds stay self-contained.
const cdn = process.env.CF_PAGES_URL && new URL(process.env.CF_PAGES_URL).origin;
const repo = new URL('./', import.meta.url);

// language/ and models/ stay at the repo root: their assets, data and share images are copied into the build as they
// are; language/_src/ holds the builders' sources and is not served. language/data/ is served: the pages fetch it at
// run time.
const generatedPages = {
  name: 'generated-pages',
  hooks: {
    /** @param {{ dir: URL }} options */
    'astro:build:done': ({ dir }) => {
      const sources = fileURLToPath(new URL('language/_src', repo));
      // /language/<slug>/ and its ai-agent and speech-to-text pages are built by Astro (src/pages/language/[slug]/); an
      // older Python copy merged in from master must not overwrite them.
      const languageHub = /\/language\/[^/]+\/(ai-agent\/|speech-to-text\/)?index\.html$/;
      // Likewise /models/<model>/<language>/ and /models/<model>/ecocost/ (src/pages/models/[model]/).
      const modelPage = /\/models\/[^/]+\/[^/]+\/index\.html$/;
      const skip = (src) => src === sources || languageHub.test(src) || modelPage.test(src);
      for (const folder of ['language', 'models']) {
        cpSync(new URL(folder, repo), new URL(folder, dir), { recursive: true, filter: (src) => !skip(src) });
      }
      if (cdn) {
        const cwd = fileURLToPath(dir);
        for (const path of globSync('**/index.html', { cwd })) {
          const page = new URL(path, dir);
          writeFileSync(page, assetUrls(readFileSync(page, 'utf8'), cdn));
        }
      }
    },
  },
};

export default defineConfig({
  output: 'static',
  trailingSlash: 'always',
  // Each page carries its own CSS, as the hand-written pages always have: no /_astro/*.css to fetch through the proxy.
  build: { assetsPrefix: cdn, format: 'directory', inlineStylesheets: 'always' },
  // Ported pages keep their markup as written; collapsing whitespace can move inline elements.
  compressHTML: false,
  integrations: [generatedPages],
  // The research papers are the only Markdown on the site.
  markdown: { processor: satteri(paperMarkdown) },
});
