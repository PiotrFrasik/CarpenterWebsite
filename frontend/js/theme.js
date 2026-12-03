// Page themes: <html data-theme="b"> switches colours, fonts and layout
// variants defined in css/themes/<x>.css.
//
// The HTML starts without data-theme and stays hidden until the theme is
// known (see base.css), so visitors never see a wrong theme flash first.

// Keys match SiteConfig.theme in the backend; names are shown in the demo bar.
export const THEMES = {
  b: "Skandynawski",
  c: "Edytorski",
  d: "Ciepły",
  e: "Jasny błękit",
  g: "Plakatowy",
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

function isTheme(key) {
  return Object.hasOwn(THEMES, key ?? "");
}
