// Text formatting helpers (Polish).

// "+48600000000" -> "+48 600 000 000", "600000000" -> "600 000 000".
// Anything else is shown as typed in the admin.
export function formatPhone(phone = "") {
  const digits = phone.replace(/\D/g, "");
  const polish = digits.match(/^48(\d{3})(\d{3})(\d{3})$/);
  if (phone.trim().startsWith("+") && polish) {
    return `+48 ${polish[1]} ${polish[2]} ${polish[3]}`;
  }
  const local = digits.match(/^(\d{3})(\d{3})(\d{3})$/);
  return local ? `${local[1]} ${local[2]} ${local[3]}` : phone;
}

// Polish plural forms: pluralize(1, "rok", "lata", "lat") -> "rok",
// 2-4 / 22-24 -> "lata", 5-21 / 25... -> "lat".
export function pluralize(count, one, few, many) {
  if (count === 1) {
    return one;
  }
  const lastDigit = count % 10;
  const lastTwoDigits = count % 100;
  if (lastDigit >= 2 && lastDigit <= 4 && (lastTwoDigits < 12 || lastTwoDigits > 14)) {
    return few;
  }
  return many;
}

// 4.9 -> "4,9" (Polish decimal comma, always one decimal place).
export function formatRating(value) {
  return Number(value).toLocaleString("pl-PL", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
}

// Link that opens WhatsApp with a ready message to the carpenter.
export function whatsappUrl(number, message = "") {
  const text = message ? `?text=${encodeURIComponent(message)}` : "";
  return `https://wa.me/${number}${text}`;
}
