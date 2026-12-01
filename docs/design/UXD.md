# UI/UX Design Document (UXD): Digital System Model (DSM)

This document fixes how the **Operations Panel** looks and behaves. The Operations Panel is DVE's web interface and the only visual surface of the DSM. The [SDD §3.6](SDD.md#36-dve-design-verification-engine-dve-) fixes what each screen does. [ADR-0015](adr/0015-operations-panel.md) fixes the technology:

* one Flask-served page with no build step;
* vanilla JavaScript (`static/app.js`, `static/graph.js`) and AntV G6 5.1.1, both vendored;
* self-hosted fonts and icons;
* Firefox 90+ (91 ESR) and WCAG 2.1 AA.

DVE's CLI and REST automation interface (DVE.52–54) have no visual surface and are out of scope.

**Status markers:** ✅ built (`8674af3`). ⬜ planned.

---

## 1. Design Principles

1. **Instrument, not brochure.** Operators work in this panel for hours, so density and legibility beat whitespace.
2. **Trust through clarity.** Status and severity read unambiguously at a glance. One status scale (§2.2) is reused in the graph, tables and charts.
3. **Non-destructive editing is visually loud.** A Working Model (DVE.13) must never be mistaken for the read-only Core System Model, at any zoom level.
4. **Performance is a UX requirement.** Graph pan and zoom and long tables are the core interactions (§6).
5. **One guided path.** A stepper leads from data sources to the model. Each later group of work (analytical data, findings) adds stages to the same path rather than opening a new application.

---

## 2. Visual Identity

The page uses a dark "control room" HUD theme: translucent glass cards over a blurred background image, cyan line work, and light ink text. Tokens are CSS custom properties in `static/app.css`. The background images are pre-blurred, because Firefox 90 lacks `backdrop-filter`.

### 2.1 Color tokens (as built)

| Token | Value | Use |
|---|---|---|
| `--cyan` / `--cyan-dim` | `#22e6f5` / 45 % | Primary accent: focus, active stage, graph lines, primary actions |
| `--line`, `--glass-line` | cyan at 18 % / 42 % | Card and table borders |
| `--ink` / `--muted` | `#dfeef2` / 55 % | Primary and secondary text |
| `--ok` | `#35e07f` | Success, connected, conforming |
| `--warn` | `#ffc46b` | Warning, in progress, medium severity |
| `--danger` | `#ff6b7a` | Error, failed, critical or high severity |
| `--mark` | `#ffd166` | Search hits and highlighted graph elements |
| `--tint-*`, `--glow-*` | 6–20 % fills, glow shadows | Hover, selection and status backgrounds |
| `--t` | `0.2s` | The one transition duration |

### 2.2 Status and severity scale

Findings (DVE.46.7) map onto the existing tokens, so no new colors are needed:

| Meaning | Token | Pattern |
|---|---|---|
| Critical, blocking | `--danger` + `--glow-danger` | Solid dot and border, bold label |
| High | `--danger` | Dot and border |
| Medium | `--warn` | Dot and border |
| Low | `--muted` | Dot |
| Informational | `--cyan` | Dot |
| Conforming / successful | `--ok` | Dot and border |
| Non-conforming / failed | `--danger` | Dot and border |

Status colors appear only as dots, borders and fills. Text stays `--ink`, and every status is also spelled out in words, so color is never the only signal.

### 2.3 Typography and icons

| Role | Font |
|---|---|
| UI text | **Barlow 400** (self-hosted `fonts/barlow-400.woff2`) |
| Titles and stage headings | **Orbitron 600** (self-hosted `fonts/orbitron-600.woff2`) |
| IDs, paths, JSON | System monospace stack (`SFMono-Regular`, Menlo, Consolas, …) |
| Icons | Lucide subset (`fonts/lucide-subset.woff2`, ISC) |

Numeric columns use `tabular-nums`.

### 2.4 Spacing and elevation

Card padding and section gaps come from `--card-pad` and `--gap-*`. There are three layers: the canvas or background, then glass cards, then the modal (`#modal`, focus-trapped).

---

## 3. Shell and Navigation

After sign-in, the page shows a **stepper**: an ordered list of stages. Each stage is marked *todo*, *current* or *done* and can be revisited once it is reached. Only the active stage's view is shown. Shared dialogs open in one modal.

```mermaid
flowchart LR
    L[Sign in] --> S1[1 Sources] --> S2[2 Context] --> S3[3 Files] --> S4[4 Units] --> S5[5 Run] --> S6[6 Model] --> S7[7 Graph]
    S7 -.planned.-> A[Analytical Data] -.-> F[Findings: Verification · Analysis · Evaluation · Reports]
```

* **Context line.** Once a context is chosen, every later stage shows the project, platform and system version in a line under its title (DVE.4).
* **Operations strip ⬜.** A persistent strip lists queued and running operations, both those started in the UI and those started from the CLI or Jenkins (DVE.53, ADR-0015 §1).
* **State persistence.** The last stage and selection are kept in `localStorage` under `dsm:state:<username>`. Secrets are never stored there.

---

## 4. Screens

| Screen | SRS | Status | Behavior |
|---|---|---|---|
| **Sign in** | DVE.3 | ✅ | Single centered card with no shell. Username and password. An inline error on failure. Signs in against LDAP (mock as built). |
| **1 Sources** | DVE.5, MDG.4 | ✅ | One tile per data source showing connected or not connected. A form takes the address and credentials (password masked). Connecting verifies the source with one call. ⬜ Time of last check and 60 s refresh (DP-32); package repository and topology tiles; manual topology entry (MDG.3.2). |
| **2 Context** | DVE.4, MDG.6–9 | ✅ | Project, platform and system version pickers. The effective version is distinctly marked. |
| **3 Files** | DVE.6–7 | ✅ | The Model Setup Data files of the context, newest first, with time, producer, scale and candidates. Select, view, download, or add a file (checked against the context). |
| **4 Units** | MDG.10–12, DVE.8 | ✅ | The Software Unit Version Inventory. Each row's version picker selects a candidate version. |
| **5 Run** | DVE.8–9 | ✅ | Start or cancel a production. A progress bar shows the percentage and phase, and the log streams in; both are polled every 1 s. The final state is shown, and the error records appear grouped by status. |
| **6 Model** | DVE.6, MDG.22 | ✅ | The produced file read back one panel at a time: context, inventory, files, errors and graph scale. ⬜ "Build Core System Model" with a successful/failed result (DVE.10). |
| **7 Graph** | DVE.11–12 | ✅ on Model Setup Data | Two G6 views. The *software* view is the hierarchy tree System › Segment › CSCI › CSC › CSU, with one relation card per CSU. The *hardware* view shows networks as switches with bus lines and nodes in cabinets. A search panel finds, opens, centers and highlights elements. ⬜ The same views on the Core System Model; filter by type, unit and context; an inspector for every node and relationship. |
| **Working Model editor** ⬜ | DVE.13 | ⬜ | The Graph stage with a Browse/Edit toggle. In Edit, a persistent `--warn` banner and border mark the sandbox. Every edit (add or remove a node or relationship, change an attribute) is explicit, validated and undoable in the inspector, and is never written to the Core System Model. Switching context with unsaved edits asks for confirmation. |
| **Analytical Data** ⬜ | DVE.14–19, FDM.2–5 | ⬜ | A toggle chooses the source (DVE.14). *Field Records* shows a table filterable by project, platform, version, source and upload time, with upload and record selection. *Scenario* shows a form for scope, type, interval, density and data types, then produces synthetic data. Both then produce Analytical Evaluation Data and show its binding and matching status against the Core System Model (DVE.19). |
| **Findings: Verification** ⬜ | DVE.20–33, 45–49 | ⬜ | Table of findings with ID, severity, type, entity, rule and related findings. Sortable and filterable (DVE.48). The inspector shows evidence, rule and the cause-and-effect chain (DVE.46–47). No Analytical Evaluation Data is involved. |
| **Findings: Analysis** ⬜ | DVE.34–44, 50 | ⬜ | Same table, headed by KPI cards for top resource usage and top messaging intensity (DVE.39, 44). Simulation findings also show the scenario name, inputs and time (DVE.50). |
| **Findings: Evaluation** ⬜ | DVE.55–58 | ⬜ | One row per software unit: score, score class, decision and count of blocking findings. The inspector lists the blocking rules with heading, severity, weight and acceptance criterion. |
| **Findings: Reports** ⬜ | DVE.51 | ⬜ | Generated reports (summary or detailed) for the context, with a generate action and a scope selector. Formats per ADR-0018. |

**Findings table layout** (shared by Verification, Analysis and Evaluation):

```text
┌ Findings ─ Verification · Analysis · Evaluation · Reports ───────────────────────────────┐
│ Filter: [Severity v] [Type v] [Unit v]  Search: [......]           │ Inspector          │
│ ID     Sev    Type          Entity            Rule    Related      │ F-08               │
│ F-08   CRIT   circular-dep  svc-gateway       AR-03   F-09         │ evidence, rule,    │
│ F-07   HIGH   qos-mismatch  topic/telemetry   QOS-02  —            │ cause/effect chain │
└────────────────────────────────────────────────────────────────────┴────────────────────┘
```

---

## 5. Interaction Patterns

| Pattern | As built / decided | Rule |
|---|---|---|
| Graph canvas | ✅ `graph.js` over vendored G6 (`window.DsmHierarchyGraph`) | Search highlights with `--mark`. Click selects and shows attributes. Large models are scoped on the server and drawn with level of detail (§6). |
| Tables | ✅ In-house markup; ⬜ server-side paging and sorting (ADR-0015) | Severity-colored rows, sortable headers, sticky header. Every finding table uses the same layout. |
| Forms | ✅ Inline, per-field validation | Required fields are marked. Credentials are always masked. Errors appear under the field. |
| Long-running operations | ✅ Child-process task runner and REST polling at 1 Hz; ⬜ an `X-Background-Poll` header so polls do not reset the idle timeout (ADR-0015) | State is *in progress*, *successful*, *failed* or *cancelled*, with the failure reason inline. After five failed polls in a row, the poll gives up and says so. |
| Errors | ✅ Error-record panels | Each error shows status, reason, source and time (SDD §1, decision 4). |
| Requests | ✅ CSRF-aware `fetch` | Every state-changing request carries `X-CSRFToken`. On a 403 with `csrf: true`, the page fetches a new token and retries once. |
| Charts | ⬜ Vendored Apache ECharts (ADR-0015) | KPI cards for low-cardinality numbers; ECharts for high-volume field traces (DVE.41). |

---

## 6. Performance Budget

| Target | Budget |
|---|---|
| First load (warm cache, LAN) | < 1 s to an interactive sign-in or stage |
| Graph pan and zoom | 60 fps up to the detail threshold |
| Graph level-of-detail threshold | Full detail below 1,000 visible elements; labels hidden and edges simplified above, until zoomed in |
| Tables | Server-side paging above 200 rows |
| Working Model edits | Applied optimistically, then reconciled with the server response; never block the canvas |
| Assets | All served from the `dve` wheel; no external request (no CDN fonts, scripts or images) |

The authoritative operation budgets are in [ADR-0020](adr/0020-performance-and-observability.md).

---

## 7. Accessibility and States

* **Baseline:** WCAG 2.1 AA on Firefox 90+ (91 ESR) ([ADR-0015](adr/0015-operations-panel.md) §3).
* **Contrast:** `--ink` on the glass cards meets 4.5:1. Status tokens are used for dots and borders (3:1), and every status is also written out in words.
* **Keyboard:** stepper, forms, tables, graph search and modal are all keyboard-operable. Enter opens, Esc closes, and focus is trapped in the modal.
* **Progress:** progress bars carry an `aria-label`.
* **States:** every data view has three states:
  * **empty**: says what to do next;
  * **loading**: a layout-matching placeholder;
  * **error**: inline, with the error record.

---

## 8. Requirements Traceability

| UXD section | SRS |
|---|---|
| §3 Shell, context line, operations strip | DVE.1–2, 4, 53 |
| §4 Sign in | DVE.3 |
| §4 Sources | DVE.5; MDG.3.2, 4 |
| §4 Context | DVE.4; MDG.6–9 |
| §4 Files, Units, Run, Model | DVE.6–10; MDG.10–12, 22 |
| §4 Graph | DVE.11–12 |
| §4 Working Model editor | DVE.13 |
| §4 Analytical Data | DVE.14–19; FDM.2–5 |
| §4 Findings: Verification, Analysis, Evaluation, Reports | DVE.20–51, 55–58 (presentation of results) |
| §5 Long-running operations | DVE.8, 17–18, 53–54 |
