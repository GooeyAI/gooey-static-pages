// Astro's assetsPrefix covers generated images (including srcset), but files
// copied from public/, language/ and models/ keep their literal URLs.
import { parse } from "parse5";

export function assetUrls(html, origin) {
  const edits = [];
  let base = new URL(origin);
  visit(parse(html, { sourceCodeLocationInfo: true }));

  // Patch only resource attributes. Reserializing the whole document could
  // change inline scripts, comments or the proxy's exact Login marker.
  for (const [start, end, value] of edits.sort((a, b) => b[0] - a[0])) {
    html = html.slice(0, start) + value + html.slice(end);
  }
  return html;

  function visit(node) {
    const attrs = Object.fromEntries(
      (node.attrs ?? []).map(({ name, value }) => [name, value]),
    );
    if (node.tagName === "base") base = new URL(attrs.href, origin);
    const resources = {
      img: "src",
      audio: "src",
      video: "src",
      source: "src",
      track: "src",
      script: "src",
      link: attrs.rel === "stylesheet" ? "href" : null,
    };
    const field = resources[node.tagName];
    if (field) rewrite(field);
    if (node.tagName === "video") rewrite("poster");
    for (const child of node.childNodes ?? []) visit(child);

    function rewrite(name) {
      const path = attrs[name];
      if (!path || /^(?:[a-z][\w+.-]*:|\/\/|#)/i.test(path)) return;
      const { startOffset, endOffset } = node.sourceCodeLocation.attrs[name];
      const url = new URL(path, base).href.replaceAll("&", "&amp;");
      edits.push([startOffset, endOffset, `${name}="${url}"`]);
    }
  }
}
