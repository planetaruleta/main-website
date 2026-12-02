/* Planeta Ruleta theme init. Paste the code below this comment, without the comment, into an inline <script> in
   <head>, after the meta tags and before the stylesheets, so the theme is set before the
   first paint (no flash). A synchronous <script src="/js/theme-init.js"> in the same spot
   works too, at the cost of one request.
   Order: saved choice, then navy. The device step is off (follow is false); set follow to true to use it.
   follow is the one switch for the device step. With follow set to false the page starts on
   navy until the visitor chooses; js/theme.js reads the same switch from data-pr-follow. */
(function () {
  var follow = false, theme = null;
  try { theme = localStorage.getItem("pr-theme"); } catch (e) {}
  if (theme !== "paper" && theme !== "navy") {
    theme = "navy";
    try { if (follow && matchMedia("(prefers-color-scheme: light)").matches) theme = "paper"; } catch (e) {}
  }
  if (!follow) document.documentElement.setAttribute("data-pr-follow", "off");
  document.documentElement.setAttribute("data-theme", theme);
})();
