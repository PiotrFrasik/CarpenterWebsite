// "Opinie klientów": Google reviews from GET /api/reviews/ in a carousel,
// plus the Google rating in the hero trust bar.
//
// The carousel is a sideways-scrolling list (swipe, trackpad, arrow keys)
// that moves on by itself every few seconds. It stops while the mouse is
// over it, while something inside has focus, after the visitor scrolls it,
// and when the pause button is pressed. With "reduce motion" switched on in
// the system it never moves by itself.
import { el, isHttpUrl } from "../dom.js";
import { formatRating, pluralize } from "../format.js";

const MAX_REVIEWS = 10;
const AUTO_ADVANCE_MS = 6000;
const QUIET_AFTER_USER_MS = 10000; // no auto-scroll right after the visitor scrolls

const section = document.getElementById("opinie");
const track = document.getElementById("reviews-list");
const controls = document.getElementById("reviews-controls");
const pauseButton = document.getElementById("reviews-pause");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

let pausedByButton = false;
let mouseOver = false;
let focusInside = false;
let lastUserScroll = 0;

export function renderReviews(data) {
  renderTrustRating(data);

  const reviews = (data.reviews ?? []).slice(0, MAX_REVIEWS);
  if (reviews.length === 0) {
    hideReviews();
    return;
  }

  renderSummary(data);
  const googleLink = document.getElementById("reviews-google-link");
  googleLink.hidden = !isHttpUrl(data.google_url);
  if (!googleLink.hidden) {
    googleLink.href = data.google_url;
    googleLink.target = "_blank";
    googleLink.rel = "noopener";
  }

  track.replaceChildren(...reviews.map(renderReview));
  section.hidden = false;
  startCarousel();
}

// No reviews or the request failed: hide the section and links pointing to it.
export function hideReviews() {
  section.hidden = true;
  for (const link of document.querySelectorAll('a[href="#opinie"]')) {
    (link.closest("li") ?? link).hidden = true;
  }
}

// --- Content ---------------------------------------------------------------

function renderTrustRating({ rating, count }) {
  if (!rating || !count) {
    return;
  }
  document.getElementById("trust-rating-value").replaceChildren(
    `${formatRating(rating)} `,
    el("span", { class: "stars", "aria-hidden": "true", text: "★" }),
  );
  document.getElementById("trust-rating-label").textContent = reviewsCountText(count);
  document.getElementById("trust-rating").hidden = false;
}

function renderSummary({ rating, count }) {
  const summary = document.getElementById("reviews-summary");
  if (!rating || !count) {
    summary.hidden = true;
    return;
  }
  summary.replaceChildren(
    el("strong", { class: "reviews__rating", text: formatRating(rating) }),
    renderStars(rating, `Średnia ocena ${formatRating(rating)} na 5`),
    el("span", { text: reviewsCountText(count) }),
  );
}

function renderReview(review) {
  const author = review.author || "Klient Google";
  const name = isHttpUrl(review.author_url)
    ? el("a", {
        class: "review__name",
        href: review.author_url,
        target: "_blank",
        rel: "noopener nofollow",
        text: author,
      })
    : el("span", { class: "review__name", text: author });

  const card = el("li", { class: "review" }, [
    renderStars(review.rating, `Ocena: ${Math.round(review.rating)} na 5`),
  ]);
  // Some reviews are stars only, without any text.
  if (review.text) {
    card.append(el("blockquote", { class: "review__text" }, [el("p", { text: review.text })]));
  }
  card.append(
    el("p", { class: "review__author" }, [
      el("span", { class: "review__avatar", "aria-hidden": "true", text: author[0].toUpperCase() }),
      el("span", {}, [
        name,
        el("span", {
          class: "review__meta",
          text: [review.relative_time, "Google"].filter(Boolean).join(" · "),
        }),
      ]),
    ]),
  );
  return card;
}

// Five stars: filled ones in the theme's star colour, the rest faded.
// Screen readers get the label instead of "black star, black star...".
function renderStars(rating, label) {
  const filled = Math.max(0, Math.min(5, Math.round(rating)));
  return el("span", { class: "stars", role: "img", "aria-label": label }, [
    el("span", { text: "★".repeat(filled) }),
    el("span", { class: "stars__empty", text: "★".repeat(5 - filled) }),
  ]);
}

function reviewsCountText(count) {
  return `${count} ${pluralize(count, "opinia", "opinie", "opinii")} w Google`;
}

// --- Carousel --------------------------------------------------------------

function startCarousel() {
  updateControls();
  new ResizeObserver(updateControls).observe(track);
  reducedMotion.addEventListener("change", updateControls);

  document.getElementById("reviews-prev").addEventListener("click", () => scrollByUser(-1));
  document.getElementById("reviews-next").addEventListener("click", () => scrollByUser(1));
  pauseButton.addEventListener("click", () => {
    pausedByButton = !pausedByButton;
    pauseButton.setAttribute("aria-pressed", String(pausedByButton));
  });

  // Hover pause only for a real mouse: on phones a tap would "hover" forever.
  section.addEventListener("pointerenter", (event) => {
    mouseOver = event.pointerType === "mouse";
  });
  section.addEventListener("pointerleave", () => {
    mouseOver = false;
  });
  section.addEventListener("focusin", () => {
    focusInside = true;
  });
  section.addEventListener("focusout", (event) => {
    focusInside = section.contains(event.relatedTarget);
  });
  for (const type of ["pointerdown", "wheel", "keydown"]) {
    track.addEventListener(type, markUserScroll, { passive: true });
  }

  setInterval(autoAdvance, AUTO_ADVANCE_MS);
}

// Buttons only make sense when the cards do not all fit on screen.
function updateControls() {
  controls.hidden = !canScroll();
  pauseButton.hidden = reducedMotion.matches;
}

function autoAdvance() {
  const quiet = Date.now() - lastUserScroll < QUIET_AFTER_USER_MS;
  if (
    !canScroll() ||
    reducedMotion.matches ||
    pausedByButton ||
    mouseOver ||
    focusInside ||
    quiet ||
    document.hidden
  ) {
    return;
  }
  move(1);
}

function scrollByUser(direction) {
  markUserScroll();
  move(direction);
}

function markUserScroll() {
  lastUserScroll = Date.now();
}

// One card forward or back; from the last card it goes back to the first.
function move(direction) {
  const behavior = reducedMotion.matches ? "auto" : "smooth";
  const atStart = track.scrollLeft <= 2;
  const atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;

  if (direction > 0 && atEnd) {
    track.scrollTo({ left: 0, behavior });
  } else if (direction < 0 && atStart) {
    track.scrollTo({ left: track.scrollWidth, behavior });
  } else {
    track.scrollBy({ left: direction * cardStep(), behavior });
  }
}

function cardStep() {
  const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
  return track.firstElementChild.getBoundingClientRect().width + gap;
}

function canScroll() {
  return track.scrollWidth > track.clientWidth + 1;
}
