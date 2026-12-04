// Links between the language, ai-agent and model pages are written as relative paths, so they can be checked
// against the files in this repo and work on the raw Cloudflare Pages site. When gooey.ai serves a page through
// its proxy, the <base> is the Pages host, so a relative link would leave gooey.ai; point those at gooey.ai instead.
(() => {
  const base = new URL(document.baseURI);
  if (base.host === location.host) return;
  document.querySelectorAll("a[href]").forEach(a => {
    const raw = a.getAttribute("href");
    if (/^([a-z][a-z0-9+.-]*:|\/\/|#)/i.test(raw)) return;
    const url = new URL(raw, document.baseURI);
    a.href = location.origin + url.pathname + url.search + url.hash;
  });
})();

// GA4: one "cta_click" event per click on a link marked data-cta. gtag exists only when gooey.ai serves the page
// with its Google tag, so local previews and the raw Pages site send nothing. Listening on document also covers
// buttons drawn after load, like the chain panel's.
document.addEventListener("click", e => {
  const a = e.target.closest("a[data-cta]");
  if (!a || typeof gtag !== "function") return;
  gtag("event", "cta_click", { cta_id: a.dataset.cta, link_url: a.href, link_text: a.textContent.trim() });
});
