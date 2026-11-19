// Review screen: drawing with coloured boxes + item list + item details.
// Every change is sent to the server and the screen is redrawn from the
// server's answer, so what is shown always matches what is stored (FR-16).

const drawingId = document.getElementById("review").dataset.id;
const svg = document.getElementById("boxes");
// Boxes are coloured by class, as in the exported PDF; Exclude items are grey and dashed.
const reviewElement = document.getElementById("review");
const classColours = JSON.parse(reviewElement.dataset.colours || "{}");
const defaultColour = reviewElement.dataset.defaultColour;

function itemColour(item) {
  return item.status === "Exclude" ? "var(--exclude)" : classColours[item.item_class] || defaultColour;
}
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
    `Include ${c.include} · Exclude ${c.exclude} · Not a tag ${c.hidden} · Excluded by user ${c.corrections}`;
  const v = drawing.versions || {};
  document.getElementById("versions").textContent =
    `Model ${v.model || "-"} · settings ${v.settings || "-"} · ${drawing.seconds}s`;

  renderBoxes();
  renderList();
  renderDetail(editable);

  document.getElementById("approve-box").hidden = drawing.state !== "in_review";
  document.getElementById("approved-box").hidden = drawing.state !== "approved";
  document.getElementById("downloads").hidden = !drawing.exported;
  document.getElementById("outdated").textContent = drawing.export_outdated
    ? "The last export is outdated: export again."
    : "";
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
    if (item.id !== selectedId) rect.style.stroke = itemColour(item);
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
    const swatch = document.createElement("i");
    swatch.className = "sw";
    swatch.style.background = itemColour(item);
    row.appendChild(swatch);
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
    `#${item.number} ${item.item_class} — ${item.status}`;
  document.getElementById("detail-system").textContent =
    `Found by the detector (confidence ${item.confidence.toFixed(2)})`;
  document.querySelectorAll(".status-button").forEach((button) => {
    button.disabled = !editable || item.hidden;
    button.classList.toggle("active", button.dataset.status === item.status);
  });
  const tagInput = document.getElementById("tag-input");
  if (document.activeElement !== tagInput) tagInput.value = item.tag;
  tagInput.disabled = !editable;
  document.getElementById("tag-save").disabled = !editable;
  document.getElementById("tag-model").textContent = `Tag read by the system: ${item.tag_model || "(none; type it above)"}`;
  const hide = document.getElementById("hide-toggle");
  hide.textContent = item.hidden ? "Undo “Not a tag”" : "Mark as “Not a tag”";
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
// The sheet (image + SVG boxes) is resized by changing its width; the boxes
// use the image's own pixel coordinates, so they stay on their tags at
// every zoom. After each resize the scroll position is moved so that one
// chosen point (the cursor, or the centre of the view) stays where it was.

const canvas = document.getElementById("canvas");
const sheet = document.getElementById("sheet");
const MIN_ZOOM = 1;   // fit the drawing to the panel width
const MAX_ZOOM = 12;

function applyZoom() {
  sheet.style.width = `${canvas.clientWidth * zoom}px`;
}

// Zoom by `factor`, keeping the drawing point under (x, y) in place.
// x, y are measured from the top-left corner of the visible drawing area.
function zoomAt(factor, x, y) {
  const next = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoom * factor));
  if (next === zoom) return;
  const ratio = next / zoom;
  const left = (canvas.scrollLeft + x) * ratio - x;
  const top = (canvas.scrollTop + y) * ratio - y;
  zoom = next;
  applyZoom();
  canvas.scrollLeft = left;
  canvas.scrollTop = top;
}

function zoomAtCentre(factor) {
  zoomAt(factor, canvas.clientWidth / 2, canvas.clientHeight / 2);
}

// Mouse wheel and trackpad. Both send `wheel` events, so tell them apart:
//  - pinch on a trackpad: ctrlKey is true (set by the browser) → zoom;
//  - two-finger swipe: small or sideways or fractional steps → leave it to
//    the browser, which scrolls (pans) the drawing;
//  - mouse wheel: whole steps straight up/down → zoom.
// A swipe keeps sending events for a moment (inertia), so once a swipe is
// seen, the next events are treated as part of it.
let lastSwipeAt = -Infinity;

function isMouseWheel(event) {
  if (event.deltaMode !== 0) return true; // steps in lines/pages: a mouse
  const looksLikeSwipe = event.deltaX !== 0 || !Number.isInteger(event.deltaY) || Math.abs(event.deltaY) < 40;
  if (looksLikeSwipe) {
    lastSwipeAt = event.timeStamp;
    return false;
  }
  return event.timeStamp - lastSwipeAt > 400;
}

// The zoom step follows deltaY, so a small pinch or a slow wheel zooms a
// little and a fast one zooms more. Wheel events are added up and applied
// once per screen frame, which keeps zooming smooth.
let pendingFactor = 1;
let anchor = null;
let frame = null;

canvas.addEventListener("wheel", (event) => {
  const pinch = event.ctrlKey;
  if (!pinch && !isMouseWheel(event)) return; // trackpad swipe: normal panning
  event.preventDefault(); // stop the browser zooming or scrolling the page
  const lines = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? canvas.clientHeight : 1;
  const speed = pinch ? 0.01 : 0.0025;
  pendingFactor *= Math.exp(-event.deltaY * lines * speed);
  const rect = canvas.getBoundingClientRect();
  anchor = { x: event.clientX - rect.left, y: event.clientY - rect.top };
  if (!frame) {
    frame = requestAnimationFrame(() => {
      zoomAt(pendingFactor, anchor.x, anchor.y);
      pendingFactor = 1;
      frame = null;
    });
  }
}, { passive: false });

// Safari sends a trackpad pinch as gesture events instead of wheel events.
let gestureScale = 1;
canvas.addEventListener("gesturestart", (event) => { event.preventDefault(); gestureScale = 1; });
canvas.addEventListener("gesturechange", (event) => {
  event.preventDefault();
  const rect = canvas.getBoundingClientRect();
  zoomAt(event.scale / gestureScale, event.clientX - rect.left, event.clientY - rect.top);
  gestureScale = event.scale;
});

function scrollToItem(itemId) {
  const item = drawing.items.find((i) => i.id === itemId);
  if (!item || item.hidden) return;
  if (zoom < 3) zoomAtCentre(3 / zoom);
  // Put the centre of the box in the centre of the view. scrollTo stops at
  // the edges, so an item near an edge is shown as close to the centre as possible.
  const scale = sheet.clientWidth / drawing.width;
  const [x0, y0, x1, y1] = item.box;
  canvas.scrollTo({
    left: ((x0 + x1) / 2) * scale - canvas.clientWidth / 2,
    top: ((y0 + y1) / 2) * scale - canvas.clientHeight / 2,
    behavior: "smooth",
  });
}

document.getElementById("zoom-in").onclick = () => zoomAtCentre(1.5);
document.getElementById("zoom-out").onclick = () => zoomAtCentre(1 / 1.5);
document.getElementById("zoom-fit").onclick = () => zoomAtCentre(MIN_ZOOM / zoom);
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
