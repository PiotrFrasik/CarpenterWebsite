// Inquiry form: checks the fields, sends POST /api/inquiries/ (multipart,
// because of the attachment) and shows the result.
//
// Errors are shown next to the right field, both our own checks and the ones
// from the API: 400 {"phone": ["..."]}, 409 {"slot_start": ["..."]}.
// The API checks everything again; these checks only save the visitor a trip.
import { ApiError, api } from "../api.js";
import { el } from "../dom.js";
import { clearSlot, loadSlots, selectedSlotLabel } from "./slot-picker.js";

const MAX_FILE_BYTES = 15 * 1024 * 1024; // the same limit as the backend
const FILE_EXTENSIONS = ["jpg", "jpeg", "png", "pdf"];
const MIN_PHONE_DIGITS = 9;

const form = document.getElementById("inquiry-form");
const status = document.getElementById("form-status");
const submitButton = form.querySelector('button[type="submit"]');

export function initInquiryForm() {
  form.noValidate = true; // our own messages in Polish, next to the fields
  form.addEventListener("submit", onSubmit);
  // An error disappears as soon as the visitor fixes that field.
  form.addEventListener("input", (event) => clearError(event.target.name));
  form.addEventListener("change", (event) => clearError(event.target.name));
  return loadSlots();
}

async function onSubmit(event) {
  event.preventDefault();
  clearAllErrors();
  setStatus("");

  const errors = validate();
  if (Object.keys(errors).length > 0) {
    showErrors(errors);
    return;
  }

  const slot = selectedSlotLabel();
  setSending(true);
  try {
    await api.createInquiry(buildFormData());
    form.reset();
    clearSlot();
    setStatus(successText(slot), "success");
    loadSlots(); // the booked slot is no longer free
  } catch (error) {
    await handleSendError(error);
  } finally {
    setSending(false);
  }
}

// --- Checks ----------------------------------------------------------------

function validate() {
  const errors = {};
  const value = (name) => form.elements[name].value.trim();

  for (const name of ["name", "phone", "category"]) {
    if (!value(name)) {
      errors[name] = ["To pole jest wymagane."];
    }
  }
  if (!errors.phone && value("phone").replace(/\D/g, "").length < MIN_PHONE_DIGITS) {
    errors.phone = [`Podaj numer telefonu (co najmniej ${MIN_PHONE_DIGITS} cyfr).`];
  }
  if (form.elements.email.validity.typeMismatch) {
    errors.email = ["Podaj poprawny adres e-mail."];
  }

  const file = form.elements.attachment.files[0];
  if (file) {
    const extension = file.name.split(".").pop().toLowerCase();
    if (!FILE_EXTENSIONS.includes(extension)) {
      errors.attachment = ["Dozwolone pliki: JPG, PNG lub PDF."];
    } else if (file.size > MAX_FILE_BYTES) {
      errors.attachment = ["Plik może mieć najwyżej 15 MB."];
    }
  }

  if (!form.elements.gdpr_consent.checked) {
    errors.gdpr_consent = ["Zgoda jest wymagana, żeby wysłać zapytanie."];
  }
  return errors;
}

function buildFormData() {
  const data = new FormData(form);
  // Day/hour radios only drive the slot picker; the slot itself is in slot_start.
  data.delete("slot_day");
  data.delete("slot_time");
  if (!data.get("slot_start")) {
    data.delete("slot_start");
  }
  if (!form.elements.attachment.files[0]) {
    data.delete("attachment");
  }
  return data;
}

// --- Results ---------------------------------------------------------------

function successText(slot) {
  const when = slot ? ` Termin pomiaru: ${slot}.` : " Oddzwonię, żeby ustalić termin pomiaru.";
  return `Dziękuję! Zgłoszenie zostało wysłane.${when} Jeśli podano e-mail, przyjdzie na niego potwierdzenie.`;
}

async function handleSendError(error) {
  if (!(error instanceof ApiError)) {
    console.error("Inquiry failed:", error);
    setStatus("Nie udało się wysłać zgłoszenia. Sprawdź połączenie i spróbuj ponownie.", "error");
    return;
  }
  if (error.status === 409) {
    // Someone else booked this slot a moment ago. Reload the slots first,
    // so the error and focus land on the fresh list.
    clearSlot();
    await loadSlots();
    showErrors({ slot_start: ["Ten termin został właśnie zajęty. Wybierz inny."] });
    return;
  }
  if (error.status === 429) {
    setStatus("Za dużo zgłoszeń w krótkim czasie. Spróbuj ponownie za kilka minut.", "error");
    return;
  }
  if (error.status === 400 && error.data) {
    const unknown = showErrors(error.data);
    if (unknown.length > 0) {
      setStatus(unknown.join(" "), "error");
    }
    return;
  }
  setStatus("Coś poszło nie tak po naszej stronie. Spróbuj ponownie później.", "error");
}

// Shows {"field": ["message", ...]} next to the fields and focuses the first
// one. Returns messages that do not belong to any field in the form.
function showErrors(errors) {
  const unknown = [];
  let firstInvalid = null;

  for (const [name, messages] of Object.entries(errors)) {
    const text = [].concat(messages).join(" ");
    const target = errorTarget(name);
    if (!target) {
      unknown.push(text);
      continue;
    }
    const errorId = `error-${name}`;
    target.box.append(el("span", { class: "field__error", id: errorId, text }));
    target.control.setAttribute("aria-invalid", "true");
    addDescribedBy(target.control, errorId);
    firstInvalid ??= target.control;
  }

  // Focus the first wrong field in page order, not in error order.
  const invalid = [...form.querySelectorAll('[aria-invalid="true"]')];
  (invalid[0] ?? firstInvalid)?.focus();
  return unknown;
}

// Where the message goes and which element gets aria-invalid.
function errorTarget(name) {
  if (name === "slot_start") {
    const fieldset = document.getElementById("slots");
    const firstRadio = fieldset.querySelector("input[type=radio]:not(:disabled)");
    return { box: fieldset, control: firstRadio ?? fieldset };
  }
  const control = form.elements[name];
  if (!(control instanceof HTMLElement) || control.type === "hidden") {
    return null;
  }
  return { box: control.closest(".field, .checkbox") ?? control.parentElement, control };
}

function clearError(name) {
  if (!name) {
    return;
  }
  const errorName = name.startsWith("slot_") ? "slot_start" : name;
  document.getElementById(`error-${errorName}`)?.remove();
  const target = errorTarget(errorName);
  if (target) {
    target.control.removeAttribute("aria-invalid");
    removeDescribedBy(target.control, `error-${errorName}`);
  }
}

function clearAllErrors() {
  for (const error of form.querySelectorAll(".field__error")) {
    clearError(error.id.replace("error-", ""));
  }
}

function addDescribedBy(control, id) {
  const ids = (control.getAttribute("aria-describedby") ?? "").split(" ").filter(Boolean);
  control.setAttribute("aria-describedby", [...ids, id].join(" "));
}

function removeDescribedBy(control, id) {
  const ids = (control.getAttribute("aria-describedby") ?? "")
    .split(" ")
    .filter((existing) => existing && existing !== id);
  if (ids.length > 0) {
    control.setAttribute("aria-describedby", ids.join(" "));
  } else {
    control.removeAttribute("aria-describedby");
  }
}

function setStatus(text, kind = "") {
  status.textContent = text;
  status.className = `form__status${kind ? ` form__status--${kind}` : ""}`;
}

function setSending(sending) {
  submitButton.disabled = sending;
  submitButton.textContent = sending ? "Wysyłanie…" : "Wyślij zapytanie";
}
