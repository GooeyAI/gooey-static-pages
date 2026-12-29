import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

// A research paper: its front matter here, its text in the Markdown body (src/lib/paper-markdown.mjs says what that can
// hold). The file's name is its page, /research/papers/<name>/. The front matter is TOML (+++), so that
// scripts/build_papers.py can read it with Python's standard library.
const papers = defineCollection({
  loader: glob({ base: "./src/content/papers", pattern: "*.md" }),
  schema: z.strictObject({
    title: z.string(),
    /** The search and link-preview summary; scripts/seo.py checks its length. */
    description: z.string(),
    /** Beside the PDF button: "Preprint", or where it was published. */
    status: z.string(),
    /** Where the PDF button goes, from /research/. */
    pdf: z.string(),
    abstract: z.string(),
    authors: z.array(
      z.strictObject({
        name: z.string(),
        affiliation: z.string(),
        email: z.email().optional(),
      }),
    ),
    /** The rows under the abstract, in order: Keywords, Venue, ... */
    meta: z.record(z.string(), z.string()),
  }),
});

export const collections = { papers };
