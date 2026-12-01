// "Realizacje": project cards from GET /api/projects/ with category filters.
// All projects are loaded once and filtered in the browser, so switching
// a filter is instant and needs no extra request.
import { el, isHttpUrl } from "../dom.js";
import { pluralize } from "../format.js";
import { openLightbox } from "../lightbox.js";

const section = document.getElementById("realizacje");
const list = document.getElementById("gallery");
const status = document.getElementById("gallery-status");
const filterButtons = [...section.querySelectorAll(".filters__button")];

// Category names come from the filter buttons, so they live in one place (HTML).
const categoryLabels = Object.fromEntries(
  filterButtons.map((button) => [button.dataset.category, button.textContent]),
);

export function renderGallery(allProjects) {
  // A project without photos has nothing to show in a photo gallery.
  const projects = allProjects.filter((project) => isHttpUrl(project.images[0]?.thumb));
  if (projects.length === 0) {
    hideSection();
    return;
  }

  list.replaceChildren(...projects.map(renderCard));

  // Hide filters for categories that have no projects yet.
  for (const button of filterButtons) {
    const category = button.dataset.category;
    button.hidden = category !== "" && !projects.some((project) => project.category === category);
    button.addEventListener("click", () => applyFilter(category));
  }
}

function renderCard(project) {
  const cover = project.images[0];
  const metaText = [categoryLabels[project.category], project.material]
    .filter(Boolean)
    .join(" · ");
  const photoCount = project.images.length;

  const media = el("span", { class: "project-card__media" }, [
    // alt="" because the card text below already says what the photo shows.
    el("img", { src: cover.thumb, alt: "", loading: "lazy", decoding: "async" }),
  ]);
  if (photoCount > 1) {
    media.append(
      el("span", {
        class: "project-card__count",
        text: `${photoCount} ${pluralize(photoCount, "zdjęcie", "zdjęcia", "zdjęć")}`,
      }),
    );
  }

  const button = el("button", { type: "button", class: "project-card__button" }, [
    media,
    el("span", { class: "project-card__text" }, [
      el("span", { class: "project-card__title", text: project.title }),
      el("span", { class: "project-card__meta", text: metaText }),
    ]),
  ]);
  button.addEventListener("click", () => openLightbox(project, metaText, button));

  return el("li", { class: "project-card", "data-category": project.category }, [button]);
}

function applyFilter(category) {
  for (const button of filterButtons) {
    button.setAttribute("aria-pressed", String(button.dataset.category === category));
  }
  let visible = 0;
  for (const card of list.children) {
    card.hidden = category !== "" && card.dataset.category !== category;
    visible += card.hidden ? 0 : 1;
  }
  // Read out by screen readers, invisible on screen.
  status.textContent = `Pokazano ${visible} ${pluralize(visible, "realizację", "realizacje", "realizacji")}.`;
}

// No projects at all: hide the section and every link pointing to it.
function hideSection() {
  section.hidden = true;
  for (const link of document.querySelectorAll('a[href="#realizacje"]')) {
    (link.closest("li") ?? link).hidden = true;
  }
}
