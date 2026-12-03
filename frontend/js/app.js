// Entry point: loads data and starts every page section.
// Sections load in parallel and fail on their own: if one request breaks,
// the rest of the page still works.
import { api } from "./api.js";
import { initDemoSwitcher } from "./sections/demo-switcher.js";
import { renderGallery } from "./sections/gallery.js";
import { initInquiryForm } from "./sections/inquiry-form.js";
import { hideReviews, renderReviews } from "./sections/reviews.js";
import { renderServices } from "./sections/services.js";
import { renderSiteConfig } from "./sections/site-config.js";
import { applyTheme, DEFAULT_THEME, pickTheme } from "./theme.js";

// The page is hidden until it has a theme. If site-config is slow, show the
// default theme after this time instead of a blank page.
const SHOW_PAGE_AFTER_MS = 3000;

// One request, shared by the sections that need it.
const siteConfig = api.getSiteConfig();

const sections = {
  "site config": async () => {
    const fallback = setTimeout(() => applyTheme(DEFAULT_THEME), SHOW_PAGE_AFTER_MS);
    try {
      const config = await siteConfig;
      const theme = pickTheme(config);
      renderSiteConfig(config);
      // After the texts are filled in, so the page shows up complete.
      applyTheme(theme);
      if (config.demo_mode) {
        initDemoSwitcher(theme);
      }
    } catch (error) {
      applyTheme(DEFAULT_THEME);
      throw error;
    } finally {
      clearTimeout(fallback);
    }
  },
  gallery: async () => renderGallery(await api.getProjects()),
  services: async () => renderServices(await api.getServices()),
  "inquiry form": () => initInquiryForm(),
  // Google can be down or slow: then the reviews section simply disappears.
  reviews: async () => {
    try {
      const { demo_mode } = await siteConfig;
      renderReviews(await api.getReviews(demo_mode));
    } catch (error) {
      hideReviews();
      throw error;
    }
  },
};

await Promise.all(
  Object.entries(sections).map(([name, start]) =>
    start().catch((error) => console.error(`Section "${name}" failed:`, error)),
  ),
);
