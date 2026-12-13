"use strict";
const $ = (s) => document.querySelector(s),
  labels = {
    recompute: "Recompute",
    "hash-cache": "Hash cache",
    prepared: "Prepared sender",
    "printed-order": "Printed-order diagnostic",
  };
let study,
  payload,
  currentArm = "prepared",
  position = 0,
  memberId = null,
  stage = 3,
  timer = null,
  requestId = 0,
  notes = {};
const fmt = (n) => Number(n).toLocaleString(),
  key = () => `${payload.input.id}:${currentArm}:${position}`;
try {
  notes = JSON.parse(localStorage.getItem("refresh-ledger-notes") || "{}");
} catch {}
let dark = false;
try {
  dark = localStorage.getItem("refresh-ledger-theme") === "dark";
} catch {}
function theme() {
  document.body.classList.toggle("dark", dark);
  $("#theme").textContent = dark ? "Light" : "Dark";
  $("#theme").setAttribute(
    "aria-label",
    `Switch to ${dark ? "light" : "dark"} theme`,
  );
}
theme();
$("#theme").onclick = () => {
  dark = !dark;
  theme();
  try {
    localStorage.setItem("refresh-ledger-theme", dark ? "dark" : "light");
  } catch {}
};
function stop() {
  clearInterval(timer);
  timer = null;
  $("#play").textContent = "Play flow";
}
async function json(url, compressed = false) {
  const r = await fetch(url, { cache: "no-cache" });
  if (!r.ok) throw Error(`Recorded file returned HTTP ${r.status}`);
  if (!compressed) return r.json();
  const bytes = new Uint8Array(await r.arrayBuffer());
  if (bytes[0] === 31 && bytes[1] === 139) {
    if (!window.DecompressionStream)
      throw Error(
        "This browser cannot open compressed cases. Use a current browser or the repository’s saved JSON evidence",
      );
    return JSON.parse(
      await new Response(
        new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
      ).text(),
    );
  }
  return JSON.parse(new TextDecoder().decode(bytes));
}
function fail(message, retry) {
  $("#status").replaceChildren();
  const p = document.createElement("p");
  p.textContent = message;
  const b = document.createElement("button");
  b.textContent = "Retry";
  b.onclick = retry;
  $("#status").append(p, b);
}
function caseOptions(id) {
  const size = $("#size").value;
  const items = study.cases.filter(
    (c) => size === "all" || String(c.size) === size,
  );
  $("#case").replaceChildren(
    ...items.map(
      (c) =>
        new Option(`${c.family} · ${c.size} members · seed ${c.seed}`, c.id),
    ),
  );
  if (items.some((c) => c.id === id)) $("#case").value = id;
  return $("#case").value;
}
async function loadCase(id, wantedArm = currentArm, wantedStep = 0) {
  const mine = ++requestId;
  stop();
  payload = null;
  $("#case-body").hidden = true;
  $("#status").textContent = "Loading recorded trace…";
  $("#failure").disabled = true;
  $("#policies").disabled = true;
  try {
    const data = await json(`cases/${encodeURIComponent(id)}.json.gz`, true);
    if (mine !== requestId) return;
    payload = data;
    currentArm = wantedArm;
    const radio = $(`input[name=arm][value="${currentArm}"]`);
    radio.checked = true;
    position = wantedStep;
    $("#case-body").hidden = false;
    $("#status").textContent = "";
    $("#failure").disabled = false;
    $("#policies").disabled = false;
    render();
  } catch (e) {
    if (mine !== requestId) return;
    $("#failure").disabled = true;
    fail(`${e.message}. No trace result is shown.`, () =>
      loadCase(id, wantedArm, wantedStep),
    );
  }
}
const row = () => payload.result.arms[currentArm].steps[position];
function before() {
  return position === 0
    ? payload.initial_state
    : payload.result.arms[currentArm].steps[position - 1].state;
}
function render() {
  stop();
  $(`input[name=arm][value="${currentArm}"]`).checked = true;
  const steps = payload.result.arms[currentArm].steps;
  position = Math.max(0, Math.min(position, steps.length - 1));
  const record = row(),
    op = payload.input.operations[position];
  $("#step").max = steps.length - 1;
  $("#step").value = position;
  $("#position").textContent = `${position + 1} / ${steps.length}`;
  $("#previous").disabled = position === 0;
  $("#next").disabled = position === steps.length - 1;
  $("#meta").textContent = `${payload.input.id} / ${labels[currentArm]}`;
  $("#step-title").textContent =
    `${op.kind === "refresh" ? "Refresh" : op.kind === "add" ? "Add member " + op.target : "Remove member " + op.target} · initiated by member ${op.initiator}`;
  $("#verdict").textContent = record.audit.consistent
    ? "State equations and member snapshots agree."
    : "Snapshot mismatch: this diagnostic stops here.";
  $("#boundary").textContent =
    currentArm === "printed-order"
      ? "Explicit interpretation of the printed assignment order. This is not an author-confirmed vulnerability; later states are not simulated."
      : "Saved output equals the recomputing reference at this operation. This is insecure algebraic conformance, not a cryptographic security test.";
  const old = before();
  const ids = [
    ...new Set([
      ...Object.keys(record.state.roster),
      ...Object.keys(old.roster),
    ]),
  ].sort((a, b) => Number(a) - Number(b));
  if (!ids.includes(memberId))
    memberId = ids.includes(op.initiator) ? op.initiator : ids[0];
  $("#member").replaceChildren(
    ...ids.map(
      (id) =>
        new Option(
          `Member ${id}${record.state.roster[id] ? "" : " · left"}`,
          id,
        ),
    ),
  );
  $("#member").value = memberId;
  renderMember();
  renderFlow();
  renderCosts();
  const url = new URL(location.href);
  url.searchParams.set("case", payload.input.id);
  url.searchParams.set("arm", currentArm);
  url.searchParams.set("step", position);
  history.replaceState(null, "", url);
}
function renderMember() {
  const record = row(),
    old = before(),
    id = memberId,
    user = record.state.users[id],
    prior = old.users[id],
    active = record.state.roster[id],
    wasActive = old.roster[id];
  const text = (v) =>
    v === null || v === undefined ? "Not active" : `[${v.join(", ")}]`;
  $("#member-state").innerHTML =
    `<div class="state-ledger"><div><small>Public key · before</small><strong>${wasActive ? text(prior.pk) : "Not active"}</strong></div><div><small>Public key · after</small><strong>${active ? text(user.pk) : "Not active"}</strong></div><div><small>Secret vector · before (fixture)</small><strong>${wasActive ? text(prior.r) : "Not active"}</strong></div><div><small>Secret vector · after (fixture)</small><strong>${active ? text(user.r) : "Not active"}</strong></div><div><small>Aggregate opening · before</small><strong>${wasActive ? text(prior.z) : "Not active"}</strong></div><div><small>Aggregate opening · after</small><strong>${active ? text(user.z) : "Not active"}</strong></div></div>`;
  const violations = record.audit.violations;
  $("#checks").textContent = violations.length
    ? violations.join(" · ")
    : "No invariant violations in this recorded state.";
  $("#raw-state").textContent = JSON.stringify(
    {
      member: id,
      before: prior,
      after: user,
      probe: record.audit.probes.find((p) => p.user === id) || null,
    },
    null,
    2,
  );
}
function renderFlow() {
  const op = payload.input.operations[position],
    n = Object.keys(before().roster).length;
  stage = 3;
  const captions =
    op.kind === "refresh"
      ? [
          "Old mapping · all recipients begin from this snapshot",
          `Sender preparation · next mapping for ${n} members`,
          currentArm === "prepared"
            ? "Sender reuses its preparation; other recipients read the old mapping"
            : "Recipients compute their updates from the supplied mapping",
          row().audit.consistent
            ? "Install · the resulting snapshots agree"
            : "Stop · mixed snapshots violate the state equations",
        ]
      : [
          "Before · current membership",
          "Apply · one membership change",
          "Recipients · update their openings",
          "Install · the resulting group state",
        ];
  $("#flow").innerHTML =
    `<svg viewBox="0 0 860 185" role="img" aria-label="Four-stage state flow: old snapshot, sender preparation, recipient updates and installed state.">${captions.map((caption, i) => `<g class="flow-stage" data-stage="${i}"><rect class="stage-box" x="${i * 215 + 3}" y="20" width="195" height="105" rx="3"/><text x="${i * 215 + 18}" y="48">${["01 · Old", "02 · Prepare", "03 · Update", "04 · Install"][i]}</text><text x="${i * 215 + 18}" y="77">${i === 0 ? `${n} members` : i === 1 ? (op.kind === "refresh" ? "Seed + next mapping" : "Membership delta") : i === 2 ? (currentArm === "prepared" ? "Reuse sender state" : "Read input snapshot") : row().audit.consistent ? "Equations agree" : "Mismatch; stop"}</text></g>${i < 3 ? `<path class="arrow" d="M${i * 215 + 199} 72h15m-6-5 6 5-6 5"/>` : ""}`).join("")}<path class="arrow" d="M93 158H738"/><circle id="flow-dot" class="dot" cx="93" cy="158" r="6"/></svg>`;
  $("#flow").dataset.captions = JSON.stringify(captions);
  showStage(false);
}
function showStage(motion) {
  $("#flow")
    .querySelectorAll(".flow-stage")
    .forEach((g, i) => g.classList.toggle("active", i === stage));
  const dot = $("#flow-dot");
  dot.style.transition =
    motion && !matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "transform 220ms ease-out"
      : "none";
  dot.style.transform = `translateX(${stage * 215}px)`;
  $("#stage").textContent =
    `${stage + 1} / 4 · ${JSON.parse($("#flow").dataset.captions)[stage]}`;
}
function renderCosts() {
  if (!payload) return;
  const metric = $("#metric").value,
    correct = ["recompute", "hash-cache", "prepared"],
    values = correct.map(
      (a) => payload.result.arms[a].steps[position].costs[metric],
    ),
    maximum = Math.max(...values, 1);
  $("#costs").innerHTML = correct
    .map(
      (a, i) =>
        `<div class="cost-row ${a === "prepared" ? "prepared" : ""}"><span>${labels[a]}</span><span class="track"><span class="bar" style="display:block;width:${(100 * values[i]) / maximum}%"></span></span><strong>${fmt(values[i])}</strong></div>`,
    )
    .join("");
  const cached = values[1],
    prepared = values[2];
  $("#cost-note").textContent =
    cached === prepared
      ? "No change versus hash caching for this API in this operation."
      : `${fmt(cached - prepared)} fewer ${$("#metric option:checked").textContent.toLowerCase()} calls than hash caching in this operation.`;
  $("#count-table").innerHTML = correct
    .map((a) => {
      const c = payload.result.arms[a].steps[position].costs;
      return `<tr><th scope="row">${labels[a]}</th>${["H", "B_shift", "Dec", "Open", "Com", "Enc"].map((f) => `<td>${fmt(c[f])}</td>`).join("")}</tr>`;
    })
    .join("");
}
$("#size").onchange = () => {
  if (study) loadCase(caseOptions(null));
};
$("#case").onchange = () => loadCase($("#case").value);
document.querySelectorAll("input[name=arm]").forEach(
  (r) =>
    (r.onchange = () => {
      if (payload) {
        currentArm = r.value;
        render();
      }
    }),
);
$("#step").oninput = () => {
  if (payload) {
    position = Number($("#step").value);
    render();
  }
};
$("#previous").onclick = () => {
  position--;
  render();
};
$("#next").onclick = () => {
  position++;
  render();
};
$("#member").onchange = () => {
  memberId = $("#member").value;
  renderMember();
};
$("#metric").onchange = renderCosts;
$("#failure").onclick = () => {
  if (!payload) return;
  currentArm = "printed-order";
  position = payload.result.arms["printed-order"].steps.length - 1;
  render();
};
$("#play").onclick = (e) => {
  if (!payload) return;
  if (timer) {
    stop();
    return;
  }
  if (
    e.detail === 0 ||
    matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    stage = (stage + 1) % 4;
    showStage(false);
    return;
  }
  stage = 0;
  showStage(false);
  $("#play").textContent = "Stop flow";
  timer = setInterval(() => {
    stage++;
    showStage(true);
    if (stage === 3) stop();
  }, 850);
};
$("#advance").onclick = (e) => {
  stop();
  stage = (stage + 1) % 4;
  showStage(e.detail !== 0);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stop();
}).observe($(".flow"));
matchMedia("(prefers-reduced-motion: reduce)").addEventListener(
  "change",
  () => {
    stop();
    stage = 3;
    if (payload) showStage(false);
  },
);
$("#notes").onclick = () => {
  $("#note-key").textContent = key();
  $("#note-text").value = notes[key()] || "";
  $("#note-dialog").showModal();
};
$("#save-note").onclick = () => {
  notes[key()] = $("#note-text").value;
  try {
    localStorage.setItem("refresh-ledger-notes", JSON.stringify(notes));
  } catch {
    $("#export-status").textContent =
      "Notes kept for this visit only; browser storage unavailable.";
  }
};
$("#export").onclick = () => {
  const data = {
    project: "Refresh Ledger",
    scope: study.scope,
    source_revision: study.source_revision,
    input: payload.input,
    arm: currentArm,
    operation: row(),
    before: before(),
    correct_controls: Object.fromEntries(
      ["recompute", "hash-cache", "prepared"].map((a) => [
        a,
        payload.result.arms[a].steps[position],
      ]),
    ),
    notes: notes[key()] || "",
  };
  const object = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2) + "\n"], {
      type: "application/json",
    }),
  );
  const a = document.createElement("a");
  a.href = object;
  a.download = `refresh-ledger-${payload.input.id}-${currentArm}-step${position}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(object), 1000);
  $("#export-status").textContent =
    "Export requested. Check browser downloads.";
};
async function init() {
  try {
    study = await json("study.json");
    $("#totals").innerHTML =
      `<div class="table-wrap" tabindex="0" role="region" aria-label="Full census API counts"><table><caption>All operations in the three complete correct arms</caption><thead><tr><th scope="col">API</th><th scope="col">Recompute</th><th scope="col">Hash cache</th><th scope="col">Prepared</th></tr></thead><tbody>${["H", "B_shift", "Dec", "Open"].map((f) => `<tr><th scope="row">${f}</th>${["recompute", "hash-cache", "prepared"].map((a) => `<td>${fmt(study.summary.totals[a][f])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
    const query = new URL(location.href).searchParams,
      id = study.cases.some((c) => c.id === query.get("case"))
        ? query.get("case")
        : study.cases[0].id,
      arm = Object.hasOwn(labels, query.get("arm"))
        ? query.get("arm")
        : "prepared",
      step = Number(query.get("step") || 0);
    $("#app").hidden = false;
    caseOptions(id);
    await loadCase(id, arm, Number.isInteger(step) ? step : 0);
  } catch (e) {
    fail(`${e.message}. The study index has not loaded.`, init);
  }
}
init();
