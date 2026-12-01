// Full-screen viewer for the photos of one project.
// Built on <dialog>: showModal() traps focus and Esc closes it.
// Arrows, buttons and swipe change photos.
import { isHttpUrl } from "./dom.js";

const SWIPE_MIN_PX = 50;

const dialog = document.getElementById("lightbox");
const image = document.getElementById("lightbox-image");
const title = document.getElementById("lightbox-title");
const meta = document.getElementById("lightbox-meta");
const counter = document.getElementById("lightbox-counter");
const controls = document.getElementById("lightbox-controls");

let photos = [];
let current = 0;
let opener = null;

// opener: the card button. Focus goes back to it on close (Safari does not
// focus buttons on click, so the browser alone would not know where to return).
export function openLightbox(project, metaText, openerButton) {
  photos = project.images.filter((photo) => isHttpUrl(photo.full));
  if (photos.length === 0) {
    return;
  }
  opener = openerButton;
  title.textContent = project.title;
  meta.textContent = metaText;
  controls.hidden = photos.length < 2;
  show(0);
  dialog.showModal();
}

function show(index) {
  current = (index + photos.length) % photos.length; // wraps around at both ends
  const photo = photos[current];
  image.src = photo.full;
  image.alt = photo.alt;
  counter.textContent = `${current + 1} / ${photos.length}`;
  preload(photos[(current + 1) % photos.length]);
}

// Start downloading the next photo, so "next" feels instant.
function preload(photo) {
  if (photo && photos.length > 1) {
    new Image().src = photo.full;
  }
}

// Every way of closing (button, Esc, click outside) goes through here.
function closeLightbox() {
  dialog.close();
  opener?.focus();
}

document.getElementById("lightbox-close").addEventListener("click", closeLightbox);
document.getElementById("lightbox-prev").addEventListener("click", () => show(current - 1));
document.getElementById("lightbox-next").addEventListener("click", () => show(current + 1));

// Esc: the browser fires "cancel" first; we close it ourselves instead.
dialog.addEventListener("cancel", (event) => {
  event.preventDefault();
  closeLightbox();
});

dialog.addEventListener("keydown", (event) => {
  if (photos.length < 2) {
    return;
  }
  if (event.key === "ArrowLeft") {
    show(current - 1);
  } else if (event.key === "ArrowRight") {
    show(current + 1);
  }
});

// A click on the dark area around the photo (the dialog itself) closes it.
dialog.addEventListener("click", (event) => {
  if (event.target === dialog) {
    closeLightbox();
  }
});

// Swipe left/right on touch screens.
let swipeStartX = null;
image.addEventListener("pointerdown", (event) => {
  swipeStartX = event.clientX;
});
image.addEventListener("pointerup", (event) => {
  if (swipeStartX === null || photos.length < 2) {
    return;
  }
  const distance = event.clientX - swipeStartX;
  swipeStartX = null;
  if (Math.abs(distance) >= SWIPE_MIN_PX) {
    show(distance < 0 ? current + 1 : current - 1);
  }
});
