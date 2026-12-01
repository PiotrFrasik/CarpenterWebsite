// Page themes: <html data-theme="b"> switches colours, fonts and layout
// variants defined in css/themes/<x>.css.

// Keys match SiteConfig.theme in the backend; names are shown in the demo bar.
export const THEMES = {
  b: "Skandynawski",
  c: "Edytorski",
  d: "Ciepły",
  e: "Jasny błękit",
  g: "Plakatowy",
};

// The theme picked in the admin. Only on the demo site (demo_mode) can
// ?motyw=c in the address show another one; a real client's site always
// uses its own.
export function pickTheme(config) {
  const fromUrl = new URLSearchParams(window.location.search).get("motyw");
  return config.demo_mode && Object.hasOwn(THEMES, fromUrl ?? "") ? fromUrl : config.theme;
}

export function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
}
