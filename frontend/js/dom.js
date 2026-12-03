// Small DOM helpers. Data from the API always goes into the page as text
// (textContent) or attributes, never as HTML, so nothing typed in the admin
// can inject markup or scripts.

// el("p", { class: "note", text: "Hi" }, [child]) -> <p class="note">Hi</p>
export function el(tag, attributes = {}, children = []) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name === "text") {
      element.textContent = value;
    } else {
      element.setAttribute(name, value);
    }
  }
  element.append(...children);
  return element;
}

// Hides a section that has nothing to show, and every link pointing to it
// (menu, buttons), so no link leads to an empty or missing section.
export function hideSection(section) {
  section.hidden = true;
  for (const link of document.querySelectorAll(`a[href="#${section.id}"]`)) {
    (link.closest("li") ?? link).hidden = true;
  }
}

// Only http(s) links from the API end up in href/src (no "javascript:" etc.).
export function isHttpUrl(value) {
  if (!value) {
    return false;
  }
  try {
    const { protocol } = new URL(value, window.location.href);
    return protocol === "http:" || protocol === "https:";
  } catch {
    return false;
  }
}
