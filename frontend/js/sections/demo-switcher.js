// Demo bar: a note that the content is made up and buttons to switch themes.
// Shown only when site-config.demo_mode is on, never on a client's site.
// The chosen theme goes into the address (?motyw=c), so a link or a page
// reload keeps it.
import { el } from "../dom.js";
import { THEMES, applyTheme, keepThemeInLinks } from "../theme.js";

export function initDemoSwitcher(currentTheme) {
  const bar = document.getElementById("demo-bar");
  const list = document.getElementById("demo-themes");

  const buttons = Object.entries(THEMES).map(([key, name]) => {
    const button = el("button", {
      type: "button",
      class: "demo-bar__theme",
      "data-value": key,
      "aria-pressed": String(key === currentTheme),
      text: name,
    });
    button.addEventListener("click", () => selectTheme(key));
    return button;
  });

  function selectTheme(key) {
    applyTheme(key);
    keepThemeInLinks(key);
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.value === key));
    }
    const url = new URL(window.location.href);
    url.searchParams.set("motyw", key);
    window.history.replaceState(null, "", url);
  }

  list.replaceChildren(...buttons);
  keepThemeInLinks(currentTheme);
  bar.hidden = false;
}
