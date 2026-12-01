// Picking a measurement slot in the inquiry form.
//
// GET /api/slots/ returns only FREE slots, e.g.
//   { "start": "2026-12-02T08:00:00+01:00", "end": "2026-12-02T09:00:00+01:00" }
// We show the days between the first and the last slot. A day without any free
// slot (weekend, day off, fully booked) is shown crossed out.
//
// Dates and times are read straight from the text, not converted to the
// visitor's time zone: the workshop's local time is what matters.
//
// The chosen slot goes into the hidden <input name="slot_start">.
// The day/hour radio buttons only drive the UI and are not sent.
import { api } from "../api.js";
import { el } from "../dom.js";

const WEEKDAYS = ["Nd", "Pon", "Wt", "Śr", "Czw", "Pt", "Sob"];
const DAY_MS = 24 * 60 * 60 * 1000;

const message = document.getElementById("slot-message");
const daysBox = document.getElementById("slot-days");
const hoursBox = document.getElementById("slot-hours");
const input = document.getElementById("slot-start");
const summary = document.getElementById("slot-summary");
const clearButton = document.getElementById("slot-clear");

let slotsByDay = new Map(); // "2026-12-02" -> ["2026-12-02T08:00:00+01:00", ...]

clearButton.addEventListener("click", clearSlot);

export async function loadSlots() {
  showMessage("Ładowanie wolnych terminów…");
  let slots = [];
  try {
    slots = await api.getSlots();
  } catch (error) {
    console.error("Slots failed to load:", error);
  }

  slotsByDay = groupByDay(slots);
  if (slotsByDay.size === 0) {
    clearSlot();
    daysBox.replaceChildren();
    hoursBox.replaceChildren();
    showMessage("Brak wolnych terminów online. Wyślij zapytanie bez terminu, a oddzwonię.");
    return;
  }
  showMessage("");

  // Keep the visitor's choice if that slot is still free (e.g. after a reload).
  const chosenDay = input.value.slice(0, 10);
  if (input.value && !slotsByDay.get(chosenDay)?.includes(input.value)) {
    clearSlot();
  }
  renderDays();
  selectDay(slotsByDay.has(chosenDay) ? chosenDay : slotsByDay.keys().next().value);
}

// "Śr 2.12, 08:00" or "" when nothing is chosen.
export function selectedSlotLabel() {
  return input.value ? `${dayLabel(input.value.slice(0, 10))}, ${timeLabel(input.value)}` : "";
}

export function clearSlot() {
  input.value = "";
  for (const radio of hoursBox.querySelectorAll("input")) {
    radio.checked = false;
  }
  updateSummary();
}

function groupByDay(slots) {
  const byDay = new Map();
  for (const { start } of slots) {
    const day = start.slice(0, 10);
    byDay.set(day, [...(byDay.get(day) ?? []), start]);
  }
  return byDay;
}

function renderDays() {
  const days = [...slotsByDay.keys()];
  const first = Date.parse(`${days[0]}T00:00:00Z`);
  const last = Date.parse(`${days.at(-1)}T00:00:00Z`);

  const radios = [];
  for (let ms = first; ms <= last; ms += DAY_MS) {
    const day = new Date(ms).toISOString().slice(0, 10);
    const free = slotsByDay.has(day);
    const [weekday, date] = dayParts(day);
    radios.push(
      radioPill({
        name: "slot_day",
        value: day,
        disabled: !free,
        className: "slot--day",
        // Screen readers hear the full date and why a day cannot be picked.
        label: free ? `${weekday} ${date}` : `${weekday} ${date}, brak wolnych terminów`,
        content: [el("span", { class: "slot__weekday", text: weekday }), el("span", { text: date })],
        onChange: () => selectDay(day),
      }),
    );
  }
  daysBox.replaceChildren(...radios);
}

function selectDay(day) {
  const dayRadio = daysBox.querySelector(`input[value="${day}"]`);
  dayRadio.checked = true;

  hoursBox.replaceChildren(
    ...slotsByDay.get(day).map((start) =>
      radioPill({
        name: "slot_time",
        value: start,
        checked: start === input.value,
        className: "slot--time",
        label: `${dayLabel(day)}, godzina ${timeLabel(start)}`,
        content: [el("span", { text: timeLabel(start) })],
        onChange: () => {
          input.value = start;
          updateSummary();
        },
      }),
    ),
  );
}

// <label><input type="radio" class="visually hidden"><span>pill</span></label>
function radioPill({ name, value, checked, disabled, className, label, content, onChange }) {
  const radio = el("input", { type: "radio", name, value, class: "slot__input", "aria-label": label });
  radio.checked = Boolean(checked);
  radio.disabled = Boolean(disabled);
  radio.addEventListener("change", onChange);
  return el("label", { class: `slot ${className}` }, [
    radio,
    el("span", { class: "slot__label", "aria-hidden": "true" }, content),
  ]);
}

function updateSummary() {
  const label = selectedSlotLabel();
  summary.textContent = label ? `Wybrany termin: ${label}` : "Nie wybrano terminu.";
  clearButton.hidden = !label;
}

function showMessage(text) {
  message.textContent = text;
  message.hidden = !text;
}

// "2026-12-02" -> ["Śr", "2.12"]
function dayParts(day) {
  const [year, month, date] = day.split("-").map(Number);
  const weekday = WEEKDAYS[new Date(Date.UTC(year, month - 1, date)).getUTCDay()];
  return [weekday, `${date}.${month}`];
}

function dayLabel(day) {
  return dayParts(day).join(" ");
}

// "2026-12-02T08:00:00+01:00" -> "08:00"
function timeLabel(start) {
  return start.slice(11, 16);
}
