// GA4: one "cta_click" event per click on a link marked data-cta. gtag exists only when gooey.ai serves the page
// with its Google tag, so local previews and the raw Pages site send nothing. Listening on document also covers
// buttons drawn after load, like the chain panel's.
document.addEventListener("click", e => {
  const a = e.target.closest("a[data-cta]");
  if (!a || typeof gtag !== "function") return;
  gtag("event", "cta_click", { cta_id: a.dataset.cta, link_url: a.href, link_text: a.textContent.trim() });
});
