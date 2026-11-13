// Review screen: drawing with coloured boxes + item list + item details.
// Every change is sent to the server and the screen is redrawn from the
// server's answer, so what is shown always matches what is stored (FR-16).

const drawingId = document.getElementById("review").dataset.id;
const svg = document.getElementById("boxes");
const SVG_NS = "http://www.w3.org/2000/svg";

let drawing = null;
let selectedId = null;
let filter = "all";
let zoom = 1; // 1 = fit the drawing to the panel width

// ---------- server calls ----------

async function api(method, url, body) {
  const response = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}

async function load() {
  drawing = await api("GET", `/api/drawings/${drawingId}`);
  render();
}

async function run(action) {
  showMessage("");
  try {
    await action();
  } catch (error) {
    showMessage(error.message);
  }
  await load();
}

// ---------- drawing ----------

function render() {
  const editable = drawing.state === "in_review";
  document.getElementById("state").textContent = drawing.state_label;
  document.getElementById("state").className = `state state-${drawing.state}`;
  const c = drawing.counts;
  document.getElementById("counts").textContent =
    `Include ${c.include} · Exclude ${c.exclude} · Review ${c.review} · Not equipment ${c.hidden}` +
    ` · Corrections ${c.corrections} (Exclude→Include ${c.exclude_to_include})`;
  const v = drawing.versions || {};
  document.getElementById("versions").textContent =
    `Model ${v.model || "-"} · prompt ${v.prompt || "-"} · rules ${v.rules || "-"} · settings ${v.settings || "-"}` +
    ` · ${drawing.seconds}s · $${drawing.cost_usd}`;

  renderBoxes();
  renderList();
  renderDetail(editable);

  document.getElementById("approve-box").hidden = drawing.state !== "in_review";
  document.getElementById("approved-box").hidden = drawing.state !== "approved";
  document.getElementById("downloads").hidden = !drawing.exported;
  document.getElementById("outdated").textContent = drawing.export_outdated
    ? "The last export is outdated: export again."
    : "";
  document.getElementById("approve").textContent =
    c.review > 0 ? `Approve drawing (${c.review} Review left)` : "Approve drawing";
}

function visibleInList(item) {
  if (filter === "hidden") return item.hidden;
  if (item.hidden) return false;
  return filter === "all" || item.status === filter;
}

function renderBoxes() {
  svg.replaceChildren();
  const stroke = Math.max(drawing.width, drawing.height) / 700; // readable at any page size
  for (const item of drawing.items) {
    if (item.hidden) continue;
    const [x0, y0, x1, y1] = item.box;
    const rect = document.createElementNS(SVG_NS, "rect");
    rect.setAttribute("x", x0);
    rect.setAttribute("y", y0);
    rect.setAttribute("width", x1 - x0);
    rect.setAttribute("height", y1 - y0);
    rect.setAttribute("stroke-width", item.id === selectedId ? stroke * 2.5 : stroke);
    rect.setAttribute("class", `box ${item.status}${item.id === selectedId ? " selected" : ""}`);
    rect.addEventListener("click", () => select(item.id, false));
    const title = document.createElementNS(SVG_NS, "title");
    title.textContent = `#${item.number} ${item.item_class} ${item.tag} – ${item.status}`;
    rect.appendChild(title);
    svg.appendChild(rect);
  }
}

function renderList() {
  const list = document.getElementById("items");
  list.replaceChildren();
  for (const item of drawing.items.filter(visibleInList)) {
    const row = document.createElement("button");
    row.className = `item-row${item.id === selectedId ? " selected" : ""}`;
    row.innerHTML = `<i class="sw ${item.status}"></i>`;
    const label = document.createElement("span");
    label.textContent = `#${item.number} ${item.item_class} ${item.tag || "(no tag)"}`;
    const status = document.createElement("span");
    status.className = "muted";
    status.textContent = item.changed_by_user ? `${item.status} (changed)` : item.status;
    row.append(label, status);
    row.addEventListener("click", () => select(item.id, true));
    list.appendChild(row);
  }
  if (!list.children.length) list.innerHTML = '<p class="muted">No items.</p>';
}

function renderDetail(editable) {
  const item = drawing.items.find((i) => i.id === selectedId);
  const detail = document.getElementById("detail");
  detail.hidden = !item;
  if (!item) return;
  document.getElementById("detail-title").textContent =
    `#${item.number} ${item.item_class}${item.kind ? " · " + item.kind : ""} — ${item.status}`;
  document.getElementById("detail-system").textContent =
    `System: ${item.initial_status} (${item.rule_ids}) — ${item.reason}`;
  document.querySelectorAll(".status-button").forEach((button) => {
    button.disabled = !editable || item.hidden;
    button.classList.toggle("active", button.dataset.status === item.status);
  });
  const tagInput = document.getElementById("tag-input");
  if (document.activeElement !== tagInput) tagInput.value = item.tag;
  tagInput.disabled = !editable;
  document.getElementById("tag-save").disabled = !editable;
  document.getElementById("tag-model").textContent = `Tag read by the model: ${item.tag_model || "(none)"}`;
  const hide = document.getElementById("hide-toggle");
  hide.textContent = item.hidden ? "Undo “Not equipment”" : "Mark as “Not equipment”";
  hide.disabled = !editable;
}

async function select(itemId, scrollDrawing) {
  selectedId = itemId;
  render();
  if (scrollDrawing) scrollToItem(itemId);
  else document.querySelector(".item-row.selected")?.scrollIntoView({ block: "nearest" });
  const changes = await api("GET", `/api/items/${itemId}/changes`).catch(() => []);
  const list = document.getElementById("history-list");
  list.replaceChildren();
  for (const change of changes) {
    const li = document.createElement("li");
    li.textContent = `${new Date(change.at).toLocaleString()}: ${change.field} ${change.old} → ${change.new}`;
    list.appendChild(li);
  }
  if (!changes.length) list.innerHTML = "<li class='muted'>No changes yet.</li>";
}

// ---------- zoom ----------

function applyZoom() {
  const canvas = document.getElementById("canvas");
  document.getElementById("sheet").style.width = `${canvas.clientWidth * zoom}px`;
}

function scrollToItem(itemId) {
  const item = drawing.items.find((i) => i.id === itemId);
  if (!item || item.hidden) return;
  if (zoom < 3) {
    zoom = 3;
    applyZoom();
  }
  const canvas = document.getElementById("canvas");
  const scale = document.getElementById("sheet").clientWidth / drawing.width;
  const [x0, y0, x1, y1] = item.box;
  canvas.scrollTo({
    left: ((x0 + x1) / 2) * scale - canvas.clientWidth / 2,
    top: ((y0 + y1) / 2) * scale - canvas.clientHeight / 2,
    behavior: "smooth",
  });
}

document.getElementById("zoom-in").onclick = () => { zoom = Math.min(zoom * 1.5, 12); applyZoom(); };
document.getElementById("zoom-out").onclick = () => { zoom = Math.max(zoom / 1.5, 1); applyZoom(); };
document.getElementById("zoom-fit").onclick = () => { zoom = 1; applyZoom(); };
window.addEventListener("resize", applyZoom);

// ---------- actions ----------

document.querySelectorAll("input[name=filter]").forEach((radio) => {
  radio.addEventListener("change", () => { filter = radio.value; renderList(); });
});

document.querySelectorAll(".status-button").forEach((button) => {
  button.addEventListener("click", () =>
    run(() => api("PATCH", `/api/items/${selectedId}`, { status: button.dataset.status })));
});

document.getElementById("tag-save").onclick = () =>
  run(() => api("PATCH", `/api/items/${selectedId}`, { tag: document.getElementById("tag-input").value }));

document.getElementById("hide-toggle").onclick = () => {
  const item = drawing.items.find((i) => i.id === selectedId);
  run(() => api("PATCH", `/api/items/${selectedId}`, { hidden: !item.hidden }));
};

document.getElementById("approve").onclick = () =>
  run(() => api("POST", `/api/drawings/${drawingId}/approve`,
    { missed_equipment_checked: document.getElementById("missed-checked").checked }));

document.getElementById("reopen").onclick = () => run(() => api("POST", `/api/drawings/${drawingId}/reopen`));
document.getElementById("export").onclick = () => run(() => api("POST", `/api/drawings/${drawingId}/export`));

function showMessage(text) {
  const message = document.getElementById("message");
  message.textContent = text;
  message.hidden = !text;
}

// Keyboard: I = Include, E = Exclude, N / P = next / previous item in the list.
document.addEventListener("keydown", (event) => {
  if (event.target.tagName === "INPUT" || !drawing) return;
  const rows = drawing.items.filter(visibleInList);
  const index = rows.findIndex((i) => i.id === selectedId);
  if (event.key === "n" && rows.length) select(rows[Math.min(index + 1, rows.length - 1)].id, true);
  if (event.key === "p" && rows.length) select(rows[Math.max(index - 1, 0)].id, true);
  if ((event.key === "i" || event.key === "e") && selectedId && drawing.state === "in_review") {
    const status = event.key === "i" ? "Include" : "Exclude";
    run(() => api("PATCH", `/api/items/${selectedId}`, { status }));
  }
});

applyZoom();
load().catch((error) => showMessage(error.message));
