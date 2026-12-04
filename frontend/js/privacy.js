// Entry point of the privacy policy page: the policy text is static HTML,
// only the company data (who the data controller is) and the theme come from
// GET /api/site-config/, the same way as on the main page.
import { api } from "./api.js";
import { fillFields, fillLinks } from "./sections/site-config.js";
import { applyTheme, DEFAULT_THEME, keepThemeInLinks, pickTheme } from "./theme.js";

// As on the main page: show the default theme if site-config is slow.
const SHOW_PAGE_AFTER_MS = 3000;

const fallback = setTimeout(() => applyTheme(DEFAULT_THEME), SHOW_PAGE_AFTER_MS);
try {
  const config = await api.getSiteConfig();
  document.title = `Polityka prywatności · ${config.company_name}`;
  fillFields(config);
  fillLinks(config);
  // Parts of a sentence that make sense only with the field, e.g. ", NIP …".
  for (const element of document.querySelectorAll("[data-if]")) {
    element.hidden = !config[element.dataset.if];
  }
  const theme = pickTheme(config);
  applyTheme(theme);
  if (config.demo_mode) {
    keepThemeInLinks(theme);
  }
} catch (error) {
  applyTheme(DEFAULT_THEME);
  console.error("Site config failed:", error);
} finally {
  clearTimeout(fallback);
}
