// The only module that talks to the backend. The rest of the page calls
// api.* and does not know whether the data comes from mocks or Django.
import { config } from "./config.js";

const DAY_MS = 24 * 60 * 60 * 1000;
const WEEK_MS = 7 * DAY_MS;

// A request that hangs fails instead of spinning forever. Sending the form
// gets more time: the attachment (up to 5 MB) may upload slowly on a phone.
const GET_TIMEOUT_MS = 10_000;
const POST_TIMEOUT_MS = 30_000;

// 400/409 responses carry field errors, e.g. {"slot_start": ["Termin jest już zajęty"]}.
export class ApiError extends Error {
  constructor(status, data) {
    super(`API error ${status}`);
    this.status = status;
    this.data = data;
  }
}

export const api = {
  getSiteConfig: () => get("site-config/"),
  getProjects: (category) => get("projects/", { category }),
  getServices: () => get("services/"),
  getReviews: (demoMode) =>
    config.demoMockReviews && demoMode ? getMock("reviews/") : get("reviews/"),
  getSlots: (from, days) => get("slots/", { from, days }),
  createInquiry: (formData) => post("inquiries/", formData),
};

async function get(path, params = {}) {
  if (config.useMocks) {
    return getMock(path, params);
  }
  const query = new URLSearchParams(withoutEmpty(params)).toString();
  const url = config.apiBaseUrl + path + (query ? `?${query}` : "");
  const response = await fetch(url, {
    headers: { Accept: "application/json" },
    signal: AbortSignal.timeout(GET_TIMEOUT_MS),
  });
  return readJson(response);
}

async function post(path, formData) {
  if (config.useMocks) {
    await wait(600); // feels like a real request
    return { id: 1 };
  }
  // FormData = multipart/form-data, needed for the attachment.
  const response = await fetch(config.apiBaseUrl + path, {
    method: "POST",
    body: formData,
    headers: { Accept: "application/json" },
    signal: AbortSignal.timeout(POST_TIMEOUT_MS),
  });
  return readJson(response);
}

async function readJson(response) {
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(response.status, data);
  }
  return data;
}

function withoutEmpty(params) {
  return Object.fromEntries(
    Object.entries(params).filter(([, value]) => value != null && value !== ""),
  );
}

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// --- Mocks -------------------------------------------------------------------

async function getMock(path, params = {}) {
  const data = await readJson(await fetch(config.mocksBaseUrl + MOCK_FILES[path]));
  const filter = MOCK_FILTERS[path];
  return filter ? filter(data, params) : data;
}

const MOCK_FILES = {
  "site-config/": "site-config.json",
  "projects/": "projects.json",
  "services/": "services.json",
  "reviews/": "reviews.json",
  "slots/": "slots.json",
};

// Make the static JSON files behave like the real API for the same params.
const MOCK_FILTERS = {
  "projects/": (projects, { category }) =>
    category ? projects.filter((project) => project.category === category) : projects,
  "slots/": (slots, { from, days }) => filterSlots(moveSlotsToFuture(slots), from, days),
};

// Mock slots have fixed dates. Move them forward by whole weeks, so they are
// always in the future and keep their weekdays. The UTC offset in the text
// stays as written, so it can be an hour off across DST - fine for mocks.
function moveSlotsToFuture(slots) {
  if (slots.length === 0) {
    return slots;
  }
  const gap = dayToMs(localToday()) - dayToMs(slots[0].start.slice(0, 10));
  const weeks = gap < 0 ? 0 : Math.floor(gap / WEEK_MS) + 1;
  const shift = (stamp) =>
    msToDay(dayToMs(stamp.slice(0, 10)) + weeks * WEEK_MS) + stamp.slice(10);
  return slots.map((slot) => ({ start: shift(slot.start), end: shift(slot.end) }));
}

function filterSlots(slots, from, days) {
  if (!from) {
    return slots;
  }
  const end = days ? msToDay(dayToMs(from) + Number(days) * DAY_MS) : "9999-12-31";
  return slots.filter((slot) => {
    const day = slot.start.slice(0, 10);
    return day >= from && day < end;
  });
}

// Date-only arithmetic on "YYYY-MM-DD" strings, done in UTC to avoid DST jumps.
function dayToMs(day) {
  return Date.parse(`${day}T00:00:00Z`);
}

function msToDay(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

function localToday() {
  const now = new Date();
  const pad = (number) => String(number).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}
