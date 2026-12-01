// Entry point: loads data and starts every page section.
// Sections load in parallel and fail on their own: if one request breaks,
// the rest of the page still works.
import { api } from "./api.js";
import { renderGallery } from "./sections/gallery.js";
import { initInquiryForm } from "./sections/inquiry-form.js";
import { hideReviews, renderReviews } from "./sections/reviews.js";
import { renderServices } from "./sections/services.js";
import { renderSiteConfig } from "./sections/site-config.js";

const sections = {
  "site config": async () => {
    const config = await api.getSiteConfig();
    // Theme picked in the admin (SiteConfig.theme) -> <html data-theme="b">.
    document.documentElement.dataset.theme = config.theme;
    renderSiteConfig(config);
  },
  gallery: async () => renderGallery(await api.getProjects()),
  services: async () => renderServices(await api.getServices()),
  "inquiry form": () => initInquiryForm(),
  // Google can be down or slow: then the reviews section simply disappears.
  reviews: async () => {
    try {
      renderReviews(await api.getReviews());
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
