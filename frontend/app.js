import {buildBoard, frame} from "./board.js";

const $ = id => document.getElementById(id);
const names = {dfs:"Baseline DFS", greedy:"Greedy Warnsdorff", rwb:"Restricted Warnsdorff", full:"Full Warnsdorff DFS"};
const descriptions = {
  dfs:"Try every legal move in fixed order. Undo a move when its subtree fails.",
  greedy:"Take the first move with the fewest onward options. Stop at the first dead end.",
  rwb:"Try only moves with the fewest onward options. Backtrack among ties when a branch fails.",
  full:"Try every move, starting with the lowest onward degree. Higher degrees remain available."
};
const labels = {SOLVED:"Solved", EXHAUSTED:"Exhausted", BUDGET_EXCEEDED:"Limit reached"};
const number = value => value.toLocaleString("en-US");
const time = m => (m.elapsed_ns / 1e6).toFixed(3) + " ms";
let start = [3,3], rows = 8, cols = 8, result, draw;
let mode = "solution", step = 0, timer, request;
let comparing = false;

function explain(r) {
  if (r.status === "BUDGET_EXCEEDED") return "A search limit stopped this run. Existence remains open.";
  if (r.status === "SOLVED") return r.metrics.backtracks ? "Validated tour after backtracking." : "The first path covered the board.";
  if (r.algorithm === "greedy") return "Trapped on one path. Another choice could work.";
  if (r.algorithm === "rwb") return "All minimum-degree branches failed. Other branches may work.";
  return "Every legal path was tried. No tour exists from this start.";
}

function metrics(r) {
  const m = r?.metrics;
  $("status").textContent = r ? labels[r.status] : "Ready";
  $("status").dataset.state = r?.status || "";
  const data = [["Nodes visited", m && number(m.nodes)], ["Backtracks", m && number(m.backtracks)],
    ["Max depth", m?.max_depth], ["Runtime", m && time(m)], ["Candidates", m && number(m.candidates)],
    ["Max coverage", m && m.coverage_pct.toFixed(1) + "%"]];
  $("values").innerHTML = data.map(([key,v]) => `<div><dt>${key}</dt><dd>${v ?? "—"}</dd></div>`).join("");
  $("meaning").textContent = r ? explain(r) : "";
}

function stop() {
  clearTimeout(timer);
  timer = null;
  $("play").textContent = "▶";
  $("play").setAttribute("aria-label","Play");
}

function length() {
  return result ? (mode === "solution" ? result.path : result.events).length : 0;
}

function describe(event) {
  if (!event) return "Choose a start, then run a search.";
  switch (event.kind) {
    case "VISIT": return event.branch ? `Alternative ${event.branch} at (${event.square})` : `Visit (${event.square})`;
    case "BACKTRACK": return `Backtrack · Undo (${event.square})`;
    case "EVALUATE_CANDIDATES": return `Onward degrees · Keep ${event.kept.length} of ${event.scores.length} moves`;
    case "DEAD_END": return "Dead end · No unvisited moves";
    case "SOLUTION": return "Tour complete";
  }
}

function show(value) {
  const total = length();
  step = Math.max(0, Math.min(value, total));
  const searching = mode === "search";
  $("board").querySelector(".knight").style.transitionDuration = matchMedia("(prefers-reduced-motion: reduce)").matches ? "0s" : Math.min(160, 240 / parseFloat($("speed").value)) + "ms";
  const event = searching && result?.events[step - 1];
  const {path, branches} = searching && result ? frame(result.events, step)
    : {path: result?.path.slice(0,step) || []};
  draw(step ? path : [start], event, branches);
  $("depth").textContent = `Depth ${path.length} / ${rows*cols}`;
  $("seek").max = total;
  $("seek").value = step;
  $("counter").textContent = `${step} / ${total}`;
  $("back").disabled = !step;
  $("next").disabled = step === total;
  $("play").disabled = $("seek").disabled = !total;
  $("description").textContent = !result ? describe() :
    searching ? (step ? describe(event) : "Search start") + (result.truncated ? " · First 5,000 events only" : "") :
    !total ? "No solution path. Inspect Search steps." :
    !step ? "Tour start" : step === total ? "Tour complete" : `Visit ${step} · Square (${path.at(-1)})`;
  if (step === total) stop();
}

function setMode(next, position = 0) {
  stop();
  mode = next;
  for (const key of ["solution","search"]) $(key).setAttribute("aria-pressed", key === mode);
  $("legend").innerHTML = '<span><i class="now">♞</i>Current</span><span><i>1</i>Visited</span>' +
    (mode === "search" ? '<span><i class="min">2</i>Minimum</span><span><i class="drop">3</i>Discarded</span><span><i class="branch">↗</i>Alternative</span><span><i class="undo">↶</i>Undo</span>' : "");
  show(position);
}

function play() {
  if (timer) return stop();
  if (!length()) return;
  if (step === length()) show(0);
  $("play").textContent = "Ⅱ";
  $("play").setAttribute("aria-label","Pause");
  function tick() {
    show(step + 1);
    if (step < length()) timer = setTimeout(tick, 420 / parseFloat($("speed").value));
  }
  tick();
}

function reset() {
  request?.abort();
  $("run").disabled = false;
  $("error").textContent = "";
  result = null;
  document.querySelector("table").hidden = $("pair").hidden = $("pairToggle").hidden = true;
  $("context").textContent = "Select strategies below and run the comparison from the same start.";
  if ($("rows").validity.valid && $("cols").validity.valid) {
    rows = +$("rows").value;
    cols = +$("cols").value;
  }
  if (start[0] >= rows || start[1] >= cols) start = [0,0];
  $("start").textContent = `(${start.join(", ")})`;
  $("explain").textContent = descriptions[$("algorithm").value];
  draw = buildBoard($("board"), rows, cols, square => {start = square; reset();});
  metrics(null);
  setMode(mode);
}

function settings() {
  return {rows, cols, start, node_limit:+$("nodes").value, time_limit:+$("seconds").value,
    seed:$("seed").value === "" ? null : +$("seed").value};
}

async function submit(preview = false) {
  reset();
  const algorithms = [...$("choices").querySelectorAll(":checked")].map(box => box.value);
  if (comparing && algorithms.length < 2) {
    $("error").textContent = "Select at least two strategies.";
    return;
  }
  const controller = request = new AbortController();
  $("run").disabled = true;
  try {
    const selection = comparing ? {algorithms} : {algorithm:$("algorithm").value};
    const response = await fetch(comparing ? "/api/compare" : "/api/solve", {method:"POST", signal:controller.signal,
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({...settings(), ...selection, record:true})});
    if (!response.ok) throw new Error("Check the dimensions and limits, then try again.");
    const data = await response.json();
    if (controller.signal.aborted) return;
    if (comparing) {
      displayComparison(data);
      return;
    }
    result = data;
    metrics(result);
    setMode(result.path.length ? mode : "search", preview ? 18 : 0);
    if (!preview) play();
  } catch (error) {
    if (!controller.signal.aborted) $("error").textContent = error.message;
  } finally {
    if (request === controller) $("run").disabled = false;
  }
}

$("config").onsubmit = e => {e.preventDefault(); submit();};
$("config").onchange = reset;
$("config").addEventListener("invalid", () => $("config").querySelector("details").open = true, true);
$("reset").onclick = reset;
$("play").onclick = play;
$("next").onclick = () => {stop(); show(step+1);};
$("back").onclick = () => {stop(); show(step-1);};
$("seek").oninput = () => {stop(); show(+$("seek").value);};
for (const key of ["solution","search"]) $(key).onclick = () => setMode(key);
$("help").onclick = () => $("guide").showModal();
$("guide").querySelector("button").onclick = () => $("guide").close();
for (const [key, name] of Object.entries(names)) {
  $("choices").insertAdjacentHTML("beforeend",
    `<label><input type="checkbox" checked value="${key}"> ${name}</label>`);
}

function switchView(compare) {
  comparing = compare;
  $("visual").setAttribute("aria-pressed", !compare);
  $("compare").setAttribute("aria-pressed", compare);
  $("comparison").hidden = $("choices").hidden = !compare;
  $("strategy").hidden = compare;
  $("run").textContent = compare ? "Run comparison" : "Run search";
  if (compare && $("config").reportValidity()) submit();
  else reset();
}

function displayComparison(data) {
  const body = document.querySelector("tbody");
  body.replaceChildren();
  document.querySelector("table").hidden = $("pairToggle").hidden = false;
  $("context").textContent = `${rows} × ${cols} from (${start}) · ${number(settings().node_limit)} nodes or ${settings().time_limit} s each. Select a name to inspect its run below. Times include recording.`;
  for (const run of data) {
    const tr = body.insertRow();
    const m = run.metrics;
    tr.innerHTML = `<td><button>${names[run.algorithm]}</button></td>
      <td><span class="badge" data-state="${run.status}">${labels[run.status]}</span></td>
      <td>${time(m)}</td><td>${number(m.nodes)}</td><td>${number(m.backtracks)}</td>
      <td>${m.max_depth}</td><td>${m.coverage_pct.toFixed(1)}%</td>`;
    tr.querySelector("button").onclick = () => {
      for (const row of body.rows) row.classList.toggle("selected", row === tr);
      result = run;
      $("algorithm").value = run.algorithm;
      metrics(run);
      setMode(run.path.length ? "solution" : "search", run.path.length || 1);
    };
  }
  const buttons = body.querySelectorAll("button");
  const selected = data.findIndex(run => run.algorithm === $("algorithm").value);
  buttons[Math.max(0,selected)].click();
  setupPair(data);
}

function setupPair(data) {
  const a = buildBoard($("boardA"), rows, cols);
  const b = buildBoard($("boardB"), rows, cols);
  const slider = $("pairStep");
  const selectors = [$("left"), $("right")];
  const render = () => {
    const runs = selectors.map(select => data[+select.value]);
    slider.max = Math.max(...runs.map(run => run.events.length));
    const n = +slider.value;
    $("pairCount").textContent = `${n} / ${slider.max}`;
    runs.forEach((run,i) => {
      const count = Math.min(n,run.events.length);
      const {path,branches} = frame(run.events,count);
      (i ? b : a)(count ? path : [start],run.events[count-1],branches);
    });
  };
  selectors.forEach((select,i) => {
    select.replaceChildren(...data.map((r,j) => new Option(names[r.algorithm] + (r.truncated ? " (partial)" : ""),j)));
    select.value = data.length - 2 + i;
    select.onchange = () => {
      const other = selectors[1-i];
      if (select.value === other.value) other.value = (+select.value+1) % data.length;
      render();
    };
  });
  slider.value = 1;
  slider.oninput = render;
  $("pairToggle").textContent = "Side by side";
  $("pairToggle").onclick = () => {
    stop();
    $("pair").hidden = !$("pair").hidden;
    $("pairToggle").textContent = $("pair").hidden ? "Side by side" : "Hide boards";
    render();
  };
}

$("compare").onclick = () => switchView(true);
$("visual").onclick = () => switchView(false);
submit(true);
