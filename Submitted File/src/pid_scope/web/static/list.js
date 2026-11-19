// Drawing list: poll the status while something is queued or processing (FR-03),
// and reload the page when a status changes. Retry a failed drawing (FR-21).

const BUSY = ["queued", "processing"];
const POLL_MS = 2000;

function shownStates() {
  const states = {};
  document.querySelectorAll("#drawing-list tr[data-id]").forEach((row) => {
    states[row.dataset.id] = row.dataset.state;
  });
  return states;
}

async function poll() {
  const shown = shownStates();
  if (!Object.values(shown).some((state) => BUSY.includes(state))) return;
  try {
    const response = await fetch("/api/drawings");
    if (response.ok) {
      const drawings = await response.json();
      if (drawings.some((d) => shown[d.id] !== d.state)) {
        window.location.reload();
        return;
      }
    }
  } catch (error) {
    // Network hiccup: try again on the next tick.
  }
  setTimeout(poll, POLL_MS);
}

document.querySelectorAll("button.retry").forEach((button) => {
  button.addEventListener("click", async () => {
    button.disabled = true;
    const response = await fetch(`/api/drawings/${button.dataset.id}/retry`, { method: "POST" });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      alert(body.error || "Retry failed.");
    }
    window.location.reload();
  });
});

setTimeout(poll, POLL_MS);
