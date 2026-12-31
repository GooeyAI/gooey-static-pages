import assert from "node:assert/strict";
import test from "node:test";
import { assetUrls } from "./asset-urls.mjs";

test("only local resources use the deployment origin", () => {
  const cdn = "https://preview.pages.dev";
  const html = `<base href="/research/"><!-- GOOEY-BASE-HREF -->
<link rel="stylesheet" href="../language/site.css">
<a href="papers/one/">Paper</a><a href="/research/">Back</a>
<img src="images/logo.png"><script src="/menu.js"></script>
<video poster="cover.jpg" src="clip.mp4"></video>
<img src="https://external.test/photo.jpg"><img src="data:image/png;base64,AA">
<script>const markup = '<img src="untouched.png">';</script>`;
  const expected = html
    .replace("../language/site.css", cdn + "/language/site.css")
    .replace("images/logo.png", cdn + "/research/images/logo.png")
    .replace("/menu.js", cdn + "/menu.js")
    .replace("cover.jpg", cdn + "/research/cover.jpg")
    .replace("clip.mp4", cdn + "/research/clip.mp4");
  assert.equal(assetUrls(html, cdn), expected);
});
