// "Oferta": list of services from GET /api/services/ (already sorted and
// limited to active ones by the API).
import { el } from "../dom.js";

export function renderServices(services) {
  const list = document.getElementById("services");
  list.hidden = services.length === 0;
  list.replaceChildren(
    ...services.map((service) =>
      el("li", { class: "services__item" }, [
        el("h3", { class: "services__name", text: service.name }),
        el("p", { class: "services__description", text: service.description }),
        el("p", { class: "services__price", text: service.price_from }),
      ]),
    ),
  );
}
