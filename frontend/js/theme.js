// Page themes: <html data-theme="b"> switches colours, fonts and layout
// variants defined in css/themes/<x>.css.
//
// The HTML starts without data-theme and stays hidden until the theme is
// known (see base.css), so visitors never see a wrong theme flash first.

// Keys match SiteConfig.theme in the backend; names are shown in the demo bar.
export const THEMES = {
  a: "Jasny błękit",
  b: "Plakatowy",
  c: "Edytorski",
  d: "Skandynawski",
  e: "Ciepły",
};

// Used when site-config cannot be loaded, so the page still shows up.
export const DEFAULT_THEME = "b";

// The theme picked in the admin. Only on the demo site (demo_mode) can
// ?motyw=c in the address show another one; a real client's site always
// uses its own.
export function pickTheme(config) {
  const fromUrl = new URLSearchParams(window.location.search).get("motyw");
  const theme = config.demo_mode && isTheme(fromUrl) ? fromUrl : config.theme;
  return isTheme(theme) ? theme : DEFAULT_THEME;
}

export function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
}

// Demo site: links between its pages (main page <-> privacy policy) carry
// ?motyw=, so the theme a visitor picked stays when they move between them.
export function keepThemeInLinks(theme) {
  for (const link of document.querySelectorAll("a[data-keeps-theme]")) {
    const url = new URL(link.getAttribute("href"), window.location.href);
    url.searchParams.set("motyw", theme);
    link.href = url;
  }
}

function isTheme(key) {
  return Object.hasOwn(THEMES, key ?? "");
}
