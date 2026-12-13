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
  const controller = request = new AbortController();
  $("run").disabled = true;
  try {
    const response = await fetch("/api/solve", {method:"POST", signal:controller.signal,
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({...settings(), algorithm:$("algorithm").value, record:true})});
    if (!response.ok) throw new Error("Check the dimensions and limits, then try again.");
    const data = await response.json();
    if (controller.signal.aborted) return;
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
submit(true);
