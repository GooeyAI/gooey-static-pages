// @ts-check
// How a research paper's Markdown (src/content/papers/<slug>.md) becomes HTML; astro.config.mjs passes it to Astro's
// Markdown processor. It is plain Markdown, plus what a paper needs:
//   [label](https://...)                   opens in a new tab
//   ## 1 Introduction {#introduction}      a section; its number is set apart from the title
//   ## References {#references .ruled}     a closing section has no number; .ruled draws a line above it
//   ![Figure 1: ...](/research/....jpg)    alone in a paragraph: a figure (a file in public/), with that text as its
//                                          caption
//   > — Name, Role                         a quotation's last paragraph: who said it

import { readFile } from "node:fs/promises";
import { imageMetadata } from "astro/assets/utils";

/**
 * @typedef {import("satteri").HastNode} HastNode
 * @typedef {Extract<HastNode, { type: "element" }>} Element
 */

/**
 * @param {string} tagName
 * @param {HastNode[]} children
 * @param {Element["properties"]} [properties]
 */
const element = (tagName, children, properties = {}) =>
  /** @type {Element} */ ({ type: "element", tagName, properties, children });

/** @param {string} value @returns {HastNode} */
const text = (value) => ({ type: "text", value });

/** @type {import("satteri").HastPluginDefinition} */
const blocks = {
  name: "paper-blocks",
  element: [
    {
      filter: ["h2"],
      visit(node, ctx) {
        const [first, ...rest] = node.children;
        if (first?.type !== "text") return;
        const numbered = /^(\d+)(\s.*)$/s.exec(first.value);
        if (!numbered) return;
        const number = element("span", [text(numbered[1])], {
          className: ["secnum"],
        });
        ctx.setField(node, "children", [number, text(numbered[2]), ...rest]);
      },
    },
    {
      filter: ["a"],
      visit(node, ctx) {
        ctx.setProperty(node, "target", "_blank");
        ctx.setProperty(node, "rel", "noopener");
      },
    },
    {
      filter: ["p"],
      async visit(node, ctx) {
        const [image, ...rest] = node.children;
        if (image?.type !== "element" || image.tagName !== "img") return;
        if (rest.length) return;
        // Its size reserves the space before it loads, so a contents link lands where it should.
        const src = String(image.properties.src);
        const { width, height } = await imageMetadata(
          await readFile(new URL(`../../public${src}`, import.meta.url)),
          src,
        );
        const img = { ...image.properties, width, height, loading: "lazy" };
        const caption = text(String(image.properties.alt));
        ctx.replaceNode(
          node,
          element("figure", [
            element("img", [], img),
            element("figcaption", [caption]),
          ]),
        );
      },
    },
    {
      filter: ["blockquote"],
      visit(node, ctx) {
        const last = node.children.findLast(
          (child) => child.type === "element",
        );
        const [first, ...rest] = last?.children ?? [];
        if (first?.type !== "text" || !first.value.startsWith("— ")) return;
        ctx.replaceNode(
          /** @type {Element} */ (last),
          element("cite", [text(first.value.slice(2)), ...rest]),
        );
      },
    },
  ],
};

/** @type {import("satteri").HastPluginDefinition} */
const sections = {
  name: "paper-sections",
  after(root, ctx) {
    /** @type {HastNode[]} */
    const top = [];
    let siblings = top;
    for (const node of root.children) {
      if (node.type === "element" && node.tagName === "h2") {
        const section = element("section", []);
        top.push(section);
        siblings = section.children;
      }
      siblings.push(node);
    }
    ctx.setField(root, "children", top);
  },
};

export const paperMarkdown = {
  features: { attributes: true, smartPunctuation: false },
  hastPlugins: [blocks, sections],
};
