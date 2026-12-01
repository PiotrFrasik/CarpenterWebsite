// Entry point: loads the shared data and starts the page sections.
// Section modules (gallery, reviews, form...) come in the next commits.
import { api } from "./api.js";

async function start() {
  const siteConfig = await api.getSiteConfig();
  // Theme picked in the admin (SiteConfig.theme) -> <html data-theme="b">.
  document.documentElement.dataset.theme = siteConfig.theme;
}

start().catch((error) => console.error("Page failed to start:", error));
