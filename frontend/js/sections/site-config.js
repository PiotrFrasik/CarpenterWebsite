// Fills the page with company data from GET /api/site-config/:
// texts ([data-field]), links ([data-link]), photos and the trust bar.
// Anything the carpenter left empty in the admin is hidden, not shown blank.
import { el, isHttpUrl } from "../dom.js";
import { formatPhone, pluralize, whatsappUrl } from "../format.js";

const FORMATTERS = {
  phone: formatPhone,
};

export function renderSiteConfig(config) {
  if (config.company_name) {
    document.title = `${config.company_name} · meble na wymiar`;
  }
  fillFields(config);
  fillLinks(config);
  renderAboutText(config.about_text);
  // The hero photo is the largest image on screen, so the browser loads it first.
  renderPhoto("hero-media", config.hero_image, { alt: "", fetchpriority: "high" });
  renderPhoto("about-media", config.owner_photo, { alt: config.about_title, loading: "lazy" });
  renderTrust(config);
  document.getElementById("footer-nip").hidden = !config.nip;
}

// Exported for the privacy policy page, which shows the same company data.
export function fillFields(config) {
  for (const element of document.querySelectorAll("[data-field]")) {
    const field = element.dataset.field;
    if (!(field in config)) {
      continue; // e.g. "rating" belongs to the reviews section
    }
    const value = config[field] ?? "";
    const format = FORMATTERS[field];
    element.textContent = format ? format(value) : value;
  }
}

export function fillLinks(config) {
  for (const link of document.querySelectorAll("[data-link]")) {
    const href = linkFor(link.dataset.link, config);
    // Hide the whole list item, so an empty link does not leave a gap.
    (link.closest("li") ?? link).hidden = !href;
    if (!href) {
      continue;
    }
    link.href = href;
    if (href.startsWith("http")) {
      link.target = "_blank";
      link.rel = "noopener";
    }
  }
}

function linkFor(kind, config) {
  switch (kind) {
    case "tel":
      return config.phone ? `tel:${config.phone.replace(/\s/g, "")}` : "";
    case "mailto":
      return config.email ? `mailto:${config.email}` : "";
    case "whatsapp":
      return config.whatsapp_number
        ? whatsappUrl(config.whatsapp_number, config.whatsapp_message)
        : "";
    default: // a URL field: facebook_url, instagram_url, google_maps_url
      return isHttpUrl(config[kind]) ? config[kind] : "";
  }
}

// An empty line in the admin text starts a new paragraph.
function renderAboutText(text = "") {
  const paragraphs = text
    .split(/\n\s*\n/)
    .map((part) => part.trim())
    .filter(Boolean);
  document
    .getElementById("about-text")
    .replaceChildren(...paragraphs.map((part) => el("p", { text: part })));
}

function renderPhoto(figureId, src, attributes) {
  const figure = document.getElementById(figureId);
  const hasPhoto = isHttpUrl(src);
  figure.hidden = !hasPhoto;
  if (hasPhoto) {
    figure.replaceChildren(el("img", { src, decoding: "async", ...attributes }));
  }
}

function renderTrust(config) {
  document.getElementById("trust-projects").hidden = !config.projects_count;

  const years = config.warranty_years;
  document.getElementById("trust-warranty").hidden = !years;
  if (years) {
    document.getElementById("trust-warranty-text").textContent =
      `${years} ${pluralize(years, "rok", "lata", "lat")}`;
  }
}
