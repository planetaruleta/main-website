/* Planeta Ruleta theme init. Paste this file's code, as is, into an inline <script> in
   <head>, after the meta tags and before the stylesheets, so the theme is set before the
   first paint (no flash). A synchronous <script src="/js/theme-init.js"> in the same spot
   works too, at the cost of one request.
   Order: saved choice, then the device (light reports paper, dark reports navy), then navy.
   To make navy the start for everyone until they choose, set follow to false. */
(function () {
  var follow = true, theme = null;
  try { theme = localStorage.getItem("pr-theme"); } catch (e) {}
  if (theme !== "paper" && theme !== "navy") {
    theme = "navy";
    try { if (follow && matchMedia("(prefers-color-scheme: light)").matches) theme = "paper"; } catch (e) {}
  }
  document.documentElement.setAttribute("data-theme", theme);
})();
