"use strict";
const select = (query, root = document) => root.querySelector(query);
select(".eye")?.addEventListener("click", function () {
  const input = select(".password input");
  input.type = input.type === "password" ? "text" : "password";
  this.setAttribute("aria-label", input.type === "text" ? "Hide password" : "Show password");
});
select("[data-back]")?.addEventListener("click", () => history.back());
const dialog = select("#confirm");
document.querySelectorAll("form[data-confirm]").forEach(form => {
  form.addEventListener("submit", event => {
    if (!dialog.showModal || form.elements.confirmed) return;
    event.preventDefault();
    select("#question").textContent = form.dataset.confirm;
    dialog.returnValue = "";
    dialog.onclose = () => {
      if (dialog.returnValue !== "yes") return;
      const flag = document.createElement("input");
      Object.assign(flag, {type:"hidden", name:"confirmed", value:"yes"});
      form.append(flag);
      form.requestSubmit();
    };
    dialog.showModal();
  });
});
document.querySelectorAll("[data-copy]").forEach(button => {
  button.addEventListener("click", async () => {
    const text = select(".share", button.closest("section")).innerText;
    try {
      await navigator.clipboard.writeText(text);
      button.textContent = "Copied";
    } catch { window.prompt("Copy these pass details", text); }
  });
});
document.querySelectorAll(".tile").forEach(tile => {
  tile.addEventListener("click", event => {
    event.preventDefault();
    select(".tile.selected")?.classList.remove("selected");
    tile.classList.add("selected");
    const form = select("#update");
    form.elements.space_id.value = tile.dataset.id;
    form.elements.status.value = tile.dataset.status;
    form.elements.status.focus();
  });
});
async function refresh() {
  const indicator = select(".live");
  try {
    const response = await fetch("/api/spaces/availability", {cache:"no-store"});
    if (response.status === 401) { location.assign("/"); return; }
    if (!response.ok) throw new Error();
    const {zones} = await response.json();
    const cards = [...document.querySelectorAll("[data-zone]")];
    if (zones.length !== cards.length) { location.reload(); return; }
    for (const zone of zones) {
      const card = cards.find(item => item.dataset.zone === zone.zone_id);
      select("[data-free]", card).textContent = zone.free;
      select("[data-total]", card).textContent = zone.total;
      select("[data-change]", card).textContent = zone.updated?.replace("T", " ").slice(0,16) || "—";
      select(".full", card).hidden = zone.free > 0;
      Object.assign(select("progress", card), {max:zone.total || 1, value:zone.free});
    }
    indicator.textContent = "Live · updated just now";
  } catch { indicator.textContent = "Offline · retrying"; }
}
if (select("[data-live]")) setInterval(refresh, 3500);

