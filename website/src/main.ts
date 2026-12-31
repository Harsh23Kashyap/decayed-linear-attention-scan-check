import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Metrics = Record<string, number>;
interface Row { seed: number; gamma: number; paper: Metrics; serial_matched: Metrics; corrected: Metrics }
interface BaseRow { seed: number; gamma: number; rel_err: Metrics }
interface Data extends StudyData {
  baseline: { seeds: number[]; tolerance: number; worst_rel_err: number; within_tolerance: boolean; rows: BaseRow[] };
  setup: { n: number; d: number; dv: number; seeds: number[]; primary_gamma: number; primary_verdict: string };
  gammas: Record<string, { verdict: string; rows: Row[] }>;
}

const VARIANTS: Record<string, string> = { paper: "Paper operator", serial_matched: "Single-token fix only", corrected: "Gamma-squared operator" };
const METRICS: Record<string, string> = {
  blelloch_vs_serial: "Blelloch scan vs serial",
  left_fold_vs_serial: "Left fold vs serial",
  chunked_w8_vs_blelloch: "Chunked scan vs Blelloch",
  serial_vs_dense_ref: "Serial vs our dense reference",
  blelloch_vs_dense_ref: "Blelloch vs our dense reference",
  assoc_residual: "Associativity residual on G",
};
const BASE_METRICS: Record<string, string> = {
  serial_vs_dense_theorem1: "Serial vs dense masked output (Theorem 1)",
  blelloch_vs_serial: "Blelloch scan vs serial (Theorem 2)",
  left_fold_vs_serial: "Left fold vs serial",
  chunked_w4_vs_serial: "Chunked scan, width 4, vs serial",
  chunked_w8_vs_serial: "Chunked scan, width 8, vs serial",
  chunked_w16_vs_serial: "Chunked scan, width 16, vs serial",
};
const PREFS_KEY = "study-092-prefs";
const TOL = 1e-10;
const FLOOR = 1e-3;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number) => (x === 0 ? "0" : x.toExponential(1));

function fillClaims(data: Data): void {
  const byId = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => { el.textContent = byId.get(el.dataset.claim!) ?? ""; });
  $("#hash").textContent = data.data_sha256;
}

function options(sel: HTMLSelectElement, items: [string, string][], value: string): void {
  sel.replaceChildren(...items.map(([v, label]) => new Option(label, v, false, v === value)));
}

let playback: Playback | undefined;

function render(data: Data): void {
  fillClaims(data);
  const gammas = Object.keys(data.gammas);
  const prefs = readPrefs(PREFS_KEY, { gamma: String(data.setup.primary_gamma), seed: String(data.setup.seeds[0]), va: "paper", vb: "corrected" });
  if (!gammas.includes(prefs.gamma)) prefs.gamma = String(data.setup.primary_gamma);
  if (!data.setup.seeds.map(String).includes(prefs.seed)) prefs.seed = String(data.setup.seeds[0]);
  if (!(prefs.va in VARIANTS)) prefs.va = "paper";
  if (!(prefs.vb in VARIANTS)) prefs.vb = "corrected";

  const g = $<HTMLSelectElement>("#gamma"), s = $<HTMLSelectElement>("#seed"), va = $<HTMLSelectElement>("#va"), vb = $<HTMLSelectElement>("#vb");
  options(g, gammas.map((x) => [x, x]), prefs.gamma);
  options(s, data.setup.seeds.map((x) => [String(x), String(x)]), prefs.seed);
  options(va, Object.entries(VARIANTS), prefs.va);
  options(vb, Object.entries(VARIANTS), prefs.vb);

  const base = data.baseline.rows.reduce((a, b) => (Math.max(...Object.values(b.rel_err)) > Math.max(...Object.values(a.rel_err)) ? b : a));
  $("#saved-meta").textContent = `Seed ${base.seed}, gamma ${base.gamma}, worst of the decay-off instances`;
  $("#saved-list").replaceChildren(...Object.entries(BASE_METRICS).flatMap(([k, label]) => {
    const dt = document.createElement("dt"); dt.textContent = label;
    const dd = document.createElement("dd"); dd.className = "num"; dd.textContent = fmt(base.rel_err[k]);
    return [dt, dd];
  }));
  $("#export-base").addEventListener("click", () => {
    downloadJson(`case-card-decay-off-seed${base.seed}.json`, {
      kind: "case card", setting: "decay off", gamma: base.gamma, seed: base.seed, rel_err: base.rel_err,
      protocol: { tolerance: data.baseline.tolerance, within_tolerance: Math.max(...Object.values(base.rel_err)) <= data.baseline.tolerance },
    }, data, ["C4", "C9"]);
  });

  const current = () => (data.gammas[g.value].rows.find((r) => String(r.seed) === s.value) ?? data.gammas[g.value].rows[0]);
  const update = () => {
    writePrefs(PREFS_KEY, { gamma: g.value, seed: s.value, va: va.value, vb: vb.value });
    const row = current() as unknown as Record<string, Metrics> & Row;
    $("#th-a").textContent = VARIANTS[va.value];
    $("#th-b").textContent = VARIANTS[vb.value];
    $("#metrics-cap").textContent = `Seed ${row.seed}, gamma ${row.gamma}: relative error, lower is closer`;
    $("#metrics tbody").replaceChildren(...Object.entries(METRICS).map(([m, label]) => {
      const tr = document.createElement("tr");
      const th = document.createElement("th"); th.scope = "row"; th.textContent = label;
      const a = document.createElement("td"); a.className = "num"; a.textContent = fmt(row[va.value][m]);
      const b = document.createElement("td"); b.className = "num"; b.textContent = fmt(row[vb.value][m]);
      tr.append(th, a, b);
      return tr;
    }));
    const p = row.paper.blelloch_vs_serial, c = row.corrected.blelloch_vs_serial;
    $("#verdict").textContent = `Protocol reading for seed ${row.seed}: paper operator ${p > FLOOR ? "above the mismatch floor" : "below the mismatch floor"}, gamma-squared operator ${c <= TOL ? "within tolerance" : "outside tolerance"}.`;
    drawChart(data, g.value, row.seed);
  };
  [g, s, va, vb].forEach((el) => el.addEventListener("change", update));

  const seeds = data.setup.seeds;
  playback = new Playback(seeds.length, 600, (i) => { s.value = String(seeds[i]); update(); }, (st) => { $("#playstate").textContent = st; });
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause");
  const motionUi = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; };
  motionUi();
  reducedMotion.addEventListener("change", motionUi);
  play.addEventListener("click", () => { playback!.jump(seeds.indexOf(Number(s.value))); playback!.play(); });
  pause.addEventListener("click", () => playback!.pause());

  $("#export").addEventListener("click", () => {
    const row = current() as unknown as Record<string, Metrics> & Row;
    downloadJson(`case-card-gamma${row.gamma}-seed${row.seed}.json`, {
      kind: "case card", gamma: g.value, seed: row.seed,
      variants: { [va.value]: row[va.value], [vb.value]: row[vb.value] },
      protocol: { mismatch_floor: FLOOR, tolerance: TOL, paper_above_floor: row.paper.blelloch_vs_serial > FLOOR, corrected_within_tolerance: row.corrected.blelloch_vs_serial <= TOL },
    }, data, ["C1", "C3", "C9"]);
  });
  update();
}

const SVGNS = "http://www.w3.org/2000/svg";
function el(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text) e.textContent = text;
  return e;
}

let lastChart: [Data, string, number] | null = null;

function drawChart(data: Data, gamma: string, selected: number): void {
  lastChart = [data, gamma, selected];
  const svg = $("#chart") as unknown as SVGSVGElement;
  const rows = data.gammas[gamma].rows;
  const box = svg.parentElement?.clientWidth || 720;
  const W = Math.max(320, Math.min(720, Math.round(box)));
  const narrow = W < 520;
  const H = narrow ? 400 : 320, L = 52, R = 12, T = 30, B = 40;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("width", String(W));
  svg.setAttribute("height", String(H));
  const lo = -17, hi = 1;
  const y = (v: number) => { const lv = Math.log10(Math.max(v, 1e-17)); return T + (hi - lv) / (hi - lo) * (H - T - B); };
  const x = (i: number) => L + (i + 0.5) * (W - L - R) / rows.length;
  const nodes: SVGElement[] = [];
  nodes.push(el("text", { x: 4, y: 14, class: "axis" }, "relative error, log scale"));
  for (let e = 0; e >= -15; e -= 3) {
    nodes.push(el("line", { x1: L, x2: W - R, y1: y(10 ** e), y2: y(10 ** e), class: "grid" }));
    nodes.push(el("text", { x: L - 6, y: y(10 ** e) + 4, class: "axis", "text-anchor": "end" }, `1e${e === 0 ? "0" : e}`));
  }
  nodes.push(el("line", { x1: L, x2: W - R, y1: y(TOL), y2: y(TOL), class: "tol" }));
  nodes.push(el("text", { x: W - R, y: y(TOL) - 6, class: "axis", "text-anchor": "end" }, "tolerance 1e-10"));
  nodes.push(el("line", { x1: L, x2: W - R, y1: y(FLOOR), y2: y(FLOOR), class: "floor" }));
  nodes.push(el("text", { x: W - R, y: y(FLOOR) - 6, class: "axis", "text-anchor": "end" }, "mismatch floor 1e-3"));
  const step = (W - L - R) / rows.length;
  const off = Math.min(5, step / 4);
  rows.forEach((r, i) => {
    if (r.seed === selected) nodes.push(el("rect", { x: x(i) - step / 2, y: T, width: step, height: H - T - B, class: "sel" }));
    nodes.push(el("circle", { cx: x(i) - off, cy: y(r.paper.blelloch_vs_serial), r: narrow ? 3 : 4, class: "m-paper" }));
    nodes.push(el("rect", { x: x(i) + off - 3, y: y(r.serial_matched.blelloch_vs_serial) - 3, width: 6, height: 6, class: "m-matched" }));
    nodes.push(el("circle", { cx: x(i), cy: y(r.corrected.blelloch_vs_serial), r: narrow ? 3 : 4, class: "m-corrected" }));
  });
  nodes.push(el("text", { x: 4, y: H - 12, class: "axis" }, narrow ? "seeds in order; selected shaded" : "evaluation seeds, in order; selected seed shaded"));
  svg.replaceChildren(...nodes);
  $("#chart-gamma").textContent = gamma;
  const maxC = Math.max(...rows.map((r) => r.corrected.blelloch_vs_serial));
  const minP = Math.min(...rows.map((r) => r.paper.blelloch_vs_serial));
  $("#chart-desc").textContent = `Log scale, gridlines every three decades. Across the seeds at gamma ${gamma}, the paper operator's smallest scan error is ${fmt(minP)} and the gamma-squared operator's largest is ${fmt(maxC)}.`;
}

let resizeTimer = 0;
window.addEventListener("resize", () => {
  window.clearTimeout(resizeTimer);
  resizeTimer = window.setTimeout(() => { if (lastChart) drawChart(...lastChart); }, 150);
});

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!data.gammas || !data.setup) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    if (lastChart) drawChart(...lastChart);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
