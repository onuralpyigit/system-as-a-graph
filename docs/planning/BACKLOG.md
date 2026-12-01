# Backlog Plan (Releases / Epics / User Stories): Digital System Model (DSM)

This backlog derives **Releases → Epics → User Stories** from the [SDP](SDP.md):

* Every release maps 1:1 to an SDP increment.
* Every deliverable epic maps to one SDP WBS deliverable (D-01…D-17).
* Every traced story cites [SRS](../requirements/SRS.md) requirement IDs, and each requirement is owned by exactly one story (§4).

Requirement-level implementation status is kept in [SRS-TRACE §3](../requirements/SRS-TRACE.md#3-implementation-status).

---

## 0. Status and history

**Release status (2026-12-01):**

| Release | Status |
|---|---|
| R0 | Done |
| R1 | Mostly done (details below) |
| R2 | Not started. Its planned end (2026-11-06) has passed, so R3 waits on it. |
| R3–R10 | Planned |

**Open in R1:**
* the Package Repository adapter (MDG.2.3, 11);
* manual topology entry (MDG.3.2);
* real parsers in place of the four mocks, and complete content (MDG.16–17);
* saved source configuration (MDG.4);
* real LDAP and role enforcement (DVE.3);
* data-source status refresh (DVE.5).

**Resolved findings.** An evaluation of the SDP in 2026-10/11 raised seven findings. The 2026-12 document revision resolved them:
* **T1–T3, L3 (naming collisions):** one vocabulary and one ID scheme everywhere ([ADR-0002](../design/adr/0002-canonical-component-identifiers.md), [SRS §2–3](../requirements/SRS.md)). The Turkish SDP was removed; the SRS, SDD and STD have Turkish translations that use the same IDs.
* **T4 (infrastructure requirement untracked):** it is now FDM.6, owned by S5.1-06.
* **T5 (covered vs. satisfied):** release status is tracked separately (table above).
* **L1 (CSU vs. deliverable):** the deliverable tier D-01…D-17 sits below the CSU (§1).
* **L2 and L5 (decisions late or contradictory):** the ADR decision lane (§2) pulls each decision one release ahead.

The old CDR item numbers live on as DP-01…DP-30, and DP-31…DP-33 were added by the SRS revision ([ADR Roadmap §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)).

---

## 1. Decomposition model

| Backlog tier | Maps to | Cardinality | ID scheme |
|---|---|---|---|
| **Release** | SDP increment (§2), incl. R0 skeleton + R8–R10 closing increments | 11 releases, strictly serial, dates from Table 3 | `R0…R10` |
| **Epic** | WBS deliverable or a decision-lane group | 19 deliverable epics (D-01…D-17, D-16 split a/b/c) + 1 foundation + 7 decision/closure + 1 reconciliation | `E<release>.<n>`, cites `D-01…D-17` |
| **User Story** | INVEST-sized cluster of 1–5 requirements, same interface/domain | 108 stories (97 traced in R0–R7 + 11 closeout in R8–R10) | `S<epic>-<nn>` |

- **Roles:** `Operator` (web panel user), `Automation Client` (Jenkins/CI via CLI), `Platform Team`, `CDR Board / Security` (the board that accepts ADRs), `QA`.
- **Release DoD** = SDP §2 DoD: every story's requirements pass; cited ADRs Accepted or re-planned with reason; packaging + demo green.
- **Coverage claim:** the traced stories cover all **119** SRS requirements, and each requirement is owned by exactly one story; an enumerated requirement may be split across stories by item (e.g. DVE.14.1/14.2, SMM.6.1–6.6/6.7–6.13) (§4).

### Deliverable register (D-01…D-17)

| ID | Deliverable (Epic scope) | CSU | Requirement IDs | Release |
|---|---|---|---|---|
| D-01 | Model Setup Data Generation | MDG | MDG.1–22 | R1 |
| D-02 | Scenario Generator | SCG | SCG.1–7 | R4 |
| D-03 | Field Data Manager | FDM | FDM.1–6 | R5 |
| D-04 | Analytical Data Prep — Synthetic | ADM | ADM.1, 3–4, 6 | R4 |
| D-05 | Analytical Data Prep — Field | ADM | ADM.2, 5 | R5 |
| D-06 | Structural Model Construction | SMM | SMM.1–11, 17–20 | R2 |
| D-07 | Analytical Data Binding | SMM | SMM.12–16 | R5 |
| D-08 | Login & Model Setup Data Setup (UI) | DVE | DVE.1–9 | R1 |
| D-09 | Model Build & View (UI) | DVE | DVE.10–12 | R2 |
| D-10 | Model Editor & Findings (UI) | DVE | DVE.13, 45–49 | R3 |
| D-11 | Synthetic Data Config & Monitor (UI) | DVE | DVE.14.2, 16–18 | R4 |
| D-12 | Field Data Selection & Monitor (UI) | DVE | DVE.14.1, 15, 19 | R5 |
| D-13 | Simulation Scenario Recording (UI) | DVE | DVE.50 | R6 |
| D-14 | Reporting & CLI Automation | DVE | DVE.51–54 | R7 |
| D-15 | Structural Design Verification | DVE | DVE.20–33 | R3 |
| D-16 | Behavioral Simulation & Analysis | DVE | DVE.34–44 | R6 |
| D-17 | Installation Suitability Evaluation | DVE | DVE.55–58 | R7 |

---

## 2. Decision lane (ADR acceptance, pulled ≥1 release ahead)

| Design points ([§6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)) | ADRs | Decision | Currently gated at | Close by |
|---|---|---|---|---|
| DP-17–20, 22, 24 | 0003, 0008, 0019 | EXT/INT protocols for R1 data sources, LDAP, MDG→SMM | R1 DoD | R0 |
| DP-09, 10 | 0008 | Topology acquisition source/method; mandatory file list | R1 DoD | R0 |
| DP-29, 30, 16, 28 | 0003, 0006, 0007, 0009, 0010, 0011 | Storage tech/schemas; concurrency limits; SMM→DVE read protocol | R2 DoD | R1 |
| DP-01–08, 33 | 0016 (rule catalog) | All verification rule sets, contention criteria & classification metrics | R3 DoD | R2 |
| DP-31 | 0019 §3 | Role-based authorization matrix | R3 DoD | R2 |
| DP-32 | 0015 | Data-source status refresh interval | R1 follow-up | R1 |
| DP-11, 12, 25 | 0003, 0012, 0013 | Simulation definition; **AED format (feeds R4+R5)**; SCG→ADM | R4 DoD | R3 |
| DP-15, 21, 26, 27 | 0003, 0014, 0020 | Telemetry capacity; field source protocol; handoffs | R5 DoD | R4 |
| — | 0017 | Behavioral propagation and drift-detection semantics | R6 DoD | R5 |
| DP-13, 14, 23 | 0005, 0018 | Report format; scoring; CLI/result format | R7 DoD | R6 |

---

## 3. Releases, Epics, Stories

Size: S ≤ 2 days, M ≤ 4 days, L ≤ 8 days (one increment = 3–6 weeks). "Traces" = SRS.md requirement IDs; each requirement appears exactly once overall.

### R0 — Project Skeleton (2026-07-06 → 2026-07-17, 2 wk)
**Goal:** repo + shared infrastructure + docs skeleton. **Demo:** clean checkout builds, lints, boots Compose stack; docs placeholders present.

| Epic | Scope | Traces |
|---|---|---|
| E0.1 Foundation (no SRS trace) | SDP Inc 0 | — |
| E0.2 Naming reconciliation (fix T1–T3, L3) | canonical IDs, document renames | §0 |

| Story | Title | Size |
|---|---|---|
| S0.1-01 | As a developer, I get the repo skeleton (hexagonal layout per CSC, ADR-0003/0004) so every later story lands in a fixed place ✅ | M |
| S0.1-02 | As a developer, I get a shared error-record model so CSCs report failures alike (ADR-0009; `common/` when a second CSC needs it) ✅ in `mdg` | M |
| S0.1-03 | As a platform team, I get development mock data sources (`dev/`: MySQL, Gitea) and offline wheelhouses ✅ | M |
| S0.1-04 | As a QA, I get per-package pytest suites and the `docs/` skeleton ✅ (CI gates: ADR-0021) | S |
| S0.2-01 | As a maintainer, I get SRS IDs and terms applied everywhere (documents and code citations) so all cross-document traces resolve ✅ 2026-12-01 | L |
| S0.2-02 | As the CDR board, I get the decision-log workflow + pre-scheduled decision lane (§2) ✅ ADR-0001 | S |

### R1 — Model Setup Data Generation (2026-07-20 → 2026-09-04, 7 wk) — completes MDG
**Demo (SDP Inc 1):** LDAP login → pick project/platform/version → configure 4 sources → run MDG production → validated Model Setup Data file. **Status:** mostly done (§0).

| Epic | Deliverable | Traces |
|---|---|---|
| E1.1 Model Data Generator backend | D-01 | MDG.1–22 |
| E1.2 Login & Model Setup Data Setup (web) | D-08 | DVE.1–9 |
| E1.3 Decision gate: ADR-0003, 0008, 0019 (DP-09/10, 17–20, 22, 24) | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S1.1-01 | As an operator, I define/save per-source config (type, name, access method, address, credentials) 🔶 not yet saved | MDG.4 | M |
| S1.1-02 | As an operator, I acquire project/platform/version from the CMDB with the effective version marked and faults marked error-status ✅ | MDG.2.1, 5–9, 18 | L |
| S1.1-03 | As an operator, I pull sources/scripts/config files from the source repo with per-file metadata, missing-file and access/auth/integrity error states ✅ | MDG.2.2, 13–15, 19 | L |
| S1.1-04 | As an operator, I pull package metadata and the available unit versions from the Software Units Package Repository ⬜ | MDG.2.3, 11 | M |
| S1.1-05 | As an operator, I obtain network topology automatically or by manual entry 🔶 automatic via mock parser | MDG.2.4, 3 | M |
| S1.1-06 | As an operator, I record the Software Unit Version Inventory and apply candidate versions for evaluation ✅ | MDG.10, 12 | M |
| S1.1-07 | As the system, I validate mandatory fields, record failures with full attribution, and assemble the Model Setup Data file for handoff 🔶 error records lack system version | MDG.1, 20–22 | L |
| S1.1-08 | As the system, I extract every entity, relationship and attribute SMM needs (QoS incl. Lifespan, content definitions, capacities, core/OS/runtime configuration) and mark what is missing instead of generating it 🔶 | MDG.16–17 | L |
| S1.2-01 | As an operator, I authenticate via LDAP and get a signed session scoped to my role (ADR-0019) 🔶 mock directory | DVE.1–3 | M |
| S1.2-02 | As an operator, I select project/platform/version and see the effective version distinctly marked ✅ | DVE.4 | S |
| S1.2-03 | As an operator, I list, select and add Model Setup Data files for the selected context ✅ | DVE.6–7 | S |
| S1.2-04 | As an operator, I start or cancel Model Setup Data production and watch in-progress/successful/failed/cancelled status ✅ | DVE.8 | M |
| S1.2-05 | As an operator, I see the accessibility status of all data sources with the time of the last check 🔶 checked at connect only | DVE.5 | M |
| S1.2-06 | As an operator, I see missing-data/access/auth/format/integrity errors from production ✅ | DVE.9 | S |
| S1.3-01 | Decision: EXT-IF-01…04/06 + INT-IF-01 protocols; topology method; mandatory file list (decision pulled from R0) | — | M |

*(DVE.2 "interact with MDG, SCG, FDM, ADM and SMM" is owned here but fully satisfied only in R5.)*

### R2 — Structural Model Construction (2026-09-07 → 2026-11-06, 9 wk)
**Demo (SDP Inc 2):** build model from the R1 Model Setup Data file; navigate the graph under concurrent multi-session access. **Status:** not started.

| Epic | Deliverable | Traces |
|---|---|---|
| E2.1 Structural Model Construction | D-06 | SMM.1–11, 17–20 |
| E2.2 Model Build & View (web) | D-09 | DVE.10–12 |
| E2.3 Decision gate: ADR-0003, 0006, 0007, 0009, 0010, 0011 (DP-29/30, 16, 28) (+ ADR-0016 rule families start) | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S2.1-01 | As the system, I accept and validate (format/schema/integrity/mandatory) the Model Setup Data input | SMM.1–3 | M |
| S2.1-02 | As the system, I convert validated data into the node-relationship Core System Model bound to project/platform/version | SMM.4–5 | L |
| S2.1-03 | As the system, I represent System/Software Segment/CSCI/CSC/CSU/Role nodes | SMM.6.1–6.6 | M |
| S2.1-04 | As the system, I represent Topic/Message/Console/Processor/Network/Middleware/CommTech/Library nodes | SMM.6.7–6.13 | M |
| S2.1-05 | As the system, I represent running-on / using-services / publishing / consuming / dependency / role-assignment / containment / network-connection relationships | SMM.7 | M |
| S2.1-06 | As the system, I expose CPU/OS/runtime settings, topic QoS and unit capacities as queryable attributes | SMM.8 | M |
| S2.1-07 | As an operator, I get build-time missing-entity/invalid-relationship errors and full model metadata (file, time, scope, status) recorded | SMM.9–10 | S |
| S2.1-08 | As DVE, I read nodes/relationships/bound data via the agreed read-only protocol | SMM.17–18 | L |
| S2.1-09 | As the system, I keep integrity/consistency under concurrent multi-session read/write | SMM.19 | L |
| S2.1-10 | As the pipeline, I get process-specific isolated model copies (incl. candidate-version copy) executed concurrently and independently | SMM.11, 20 | L |
| S2.2-01 | As an operator, I start model build and see success/failure result | DVE.10 | S |
| S2.2-02 | As an operator, I search entities/relationships and filter by type/project/platform/version/unit | DVE.11 | M |
| S2.2-03 | As an operator, I zoom/pan/select and view node & relationship attributes | DVE.12 | M |
| S2.3-01 | Decision: storage tech + 7-store schemas, concurrency counts, SMM→DVE protocol (from R1) | — | L |
| S2.3-02 | Decision: verification rule sets DP-01–08 and DP-33 approved in the ADR-0016 catalog; authorization matrix DP-31 (for R3) | — | L |

### R3 — Structural Design Verification (2026-11-09 → 2027-01-22, 11 wk)
**Demo (SDP Inc 3):** edit a sandbox working model, run the six check engines, inspect classified findings.

| Epic | Deliverable | Traces |
|---|---|---|
| E3.1 Verification engines | D-15 | DVE.20–33 |
| E3.2 Working-model editor & findings (web) | D-10 | DVE.13, 45–49 |
| E3.3 Decision gate: ADR-0003, 0012, 0013 (DP-11/12/25) (for R4/R5) | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S3.1-01 | As the system, I run verification operations on the model without altering it | DVE.20 | M |
| S3.1-02 | As the system, I run model-only analyses with no Analytical Evaluation Data | DVE.21–22 | M |
| S3.1-03 | As an architect, I detect topic QoS (Durability/Reliability/Lifespan/Transport-Priority) non-conformances per the ADR-0016 `qos.yaml` rules | DVE.23 | L |
| S3.1-04 | As an architect, I detect publisher/consumer mismatches: no publisher, no consumer, same-name different-content topics | DVE.24 | M |
| S3.1-05 | As an architect, I verify external↔middleware source/destination/message/direction consistency | DVE.25 | M |
| S3.1-06 | As an architect, I detect load-balancing, core-allocation (over-commit/conflict/dedicated-core), OS-settings and runtime-memory non-conformances and contention/bottlenecks | DVE.26–30 | L |
| S3.1-07 | As an architect, I detect circular dependencies, broken/missing/unmatched relationships, and architectural-rule pattern violations | DVE.31–33 | M |
| S3.2-01 | As an operator, I edit a derived working model in a sandbox (add/remove nodes/relationships, update attributes) without breaking integrity or touching the real model | DVE.13 | L |
| S3.2-02 | As the system, I classify results conforming/non-conforming per the ADR-0016 `classification.yaml` metrics | DVE.45 | M |
| S3.2-03 | As an operator, I see each finding with id, type, description, affected entity, rule/criterion, evidence, severity | DVE.46 | M |
| S3.2-04 | As an operator, I see cause-effect links between related findings of one operation | DVE.47 | M |
| S3.2-05 | As an operator, I sort/filter findings by operation, result, type, severity, scope, affected node | DVE.48 | M |
| S3.2-06 | As the system, I record error cause/stage/time for any interrupted operation | DVE.49 | S |

### R4 — Synthetic Data Pipeline (2027-01-25 → 2027-03-12, 7 wk) — completes SCG
**Demo (SDP Inc 4):** define scenario inputs → produce traceable synthetic data → prepare AED → monitor production.

| Epic | Deliverable | Traces |
|---|---|---|
| E4.1 Scenario Generator | D-02 | SCG.1–7 |
| E4.2 ADM synthetic prep | D-04 | ADM.1, 3–4, 6 |
| E4.3 Synthetic data UI | D-11 | DVE.14.2, 16–18 |
| E4.4 Decision gate: ADR-0003, 0014, 0020 (DP-15/21/26/27) (for R5) | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S4.1-01 | As an operator, I define scope, type, time interval, density, data types | SCG.3 | M |
| S4.1-02 | As the system, I produce schema-conformant synthetic data without field records | SCG.1, 4 | L |
| S4.1-03 | As the system, I record synthetic data with scenario name/time/scope and traceable inputs | SCG.5–6 | M |
| S4.1-04 | As the system, I feed the defined simulation processes (contract per ADR-0013) | SCG.2 | S |
| S4.1-05 | As ADM, I receive synthetic data per the INT-IF-02 handoff | SCG.7 | M |
| S4.2-01 | As ADM, I ingest synthetic data from SCG | ADM.3 | M |
| S4.2-02 | As the system, I prepare controlled, traceable Analytical Evaluation Data per the ADR-0012 format and transfer it toward the model | ADM.1, 4 | L |
| S4.2-03 | As an operator, I get format/unreadable/missing-field errors on synthetic inputs | ADM.6 | S |
| S4.3-01 | As an operator, I choose synthetic data as the AED source | DVE.14.2 | S |
| S4.3-02 | As an operator, I enter scenario inputs in the panel | DVE.16 | S |
| S4.3-03 | As an operator, I start/track synthetic-data and AED production with error visibility | DVE.17–18 | M |

### R5 — Field Data Pipeline (2027-03-15 → 2027-05-14, 9 wk) — completes FDM, ADM, SMM
**Demo (SDP Inc 5):** bind synthetic AED without touching model; upload field records; bind field AED independently.

| Epic | Deliverable | Traces |
|---|---|---|
| E5.1 Field Data Manager | D-03 | FDM.1–5, FDM.6 |
| E5.2 ADM field prep | D-05 | ADM.2, 5 |
| E5.3 Analytical Data Binding | D-07 | SMM.12–16 |
| E5.4 Field data UI | D-12 | DVE.14.1, 15, 19 |
| E5.5 Decision gate: ADR-0017 accepted (for R6); start ADR-0005 §3, 0018 (DP-13/14/23, for R7) | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S5.1-01 | As the system, I centrally store and manage System Field Records from the recording mechanism | FDM.1 | M |
| S5.1-02 | As an operator, I upload telemetry/records with controlled traceability bound to project/platform/version | FDM.2 | M |
| S5.1-03 | As the system, I record provenance (source, upload time, scope) per record | FDM.3 | S |
| S5.1-04 | As an operator, I list/search/select records by project, platform, version, source, upload time | FDM.4 | M |
| S5.1-05 | As an operator, I get format/integrity/missing-field errors on upload | FDM.5 | S |
| S5.1-06 | As the platform team, I provision disk sizing per the ADR-0020 decision and the infra constraint | FDM.6 | S |
| S5.2-01 | As ADM, I obtain System Field Records from FDM | ADM.2 | M |
| S5.2-02 | As an operator, I get format/unreadable errors on field records | ADM.5 | S |
| S5.3-01 | As the system, I accept AED and match records/telemetry/synthetic data to nodes and relationships, bound to scope | SMM.12–13 | L |
| S5.3-02 | As the system, I preserve synthetic-vs-field provenance of bound data | SMM.14 | S |
| S5.3-03 | As the system, I bind without altering nodes/relationships and keep the layers separable | SMM.15 | L |
| S5.3-04 | As an operator, I get reports of AED records with no model counterpart and model elements with no AED record | SMM.16 | M |
| S5.4-01 | As an operator, I choose System Field Records as the AED source | DVE.14.1 | S |
| S5.4-02 | As an operator, I select which records to use | DVE.15 | S |
| S5.4-03 | As an operator, I see bound-data scope and matching status per node/relationship | DVE.19 | M |

### R6 — Behavioral Design Analysis (2027-05-17 → 2027-08-13, 13 wk)
**Demo (SDP Inc 6):** static analysis over synthetic and field AED; drift detection; scenario metadata recorded.

| Epic | Deliverable | Traces |
|---|---|---|
| E6.1 Synthetic analysis engines | D-16a | DVE.34–39 |
| E6.2 Field analysis engines | D-16b | DVE.40–41, 43–44 |
| E6.3 Drift detection | D-16c | DVE.42 |
| E6.4 Scenario recording (web) | D-13 | DVE.50 |
| E6.5 Decision gate: ADR-0005, 0018 accepted; verify ADRs for DP-28/29/30 carried | — | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S6.1-01 | As an analyst, I run analyses on synthetic-sourced AED | DVE.34 | M |
| S6.1-02 | As an analyst, I analyze synthetic message flow direction/count/volume/frequency and node/relationship inactivity effects | DVE.35–36 | L |
| S6.1-03 | As an analyst, I run traffic analysis for topic/message density increase and publish/consume behavior changes | DVE.37 | L |
| S6.1-04 | As an analyst, I trace fault/load/bandwidth propagation paths and affected nodes/relationships | DVE.38 | L |
| S6.1-05 | As an analyst, I see top-resource/most-messaging summary indicators from simulation | DVE.39 | M |
| S6.2-01 | As an analyst, I analyze field-based operational/health status and CPU/memory/storage/network usage | DVE.40, 41.1–41.2 | L |
| S6.2-02 | As an analyst, I analyze field error/warning/restart/timeout records | DVE.41.3 | M |
| S6.2-03 | As an analyst, I analyze field message flow, publish/consume activity, latency/loss/success rates | DVE.41.4–41.6 | L |
| S6.2-04 | As an analyst, I analyze bound event records and see field-based top-usage indicators | DVE.43–44 | M |
| S6.3-01 | As an analyst, I detect architectural drift: model-only, runtime-only, and mismatched entities/relationships | DVE.42 | L |
| S6.4-01 | As the system, I record simulation scenario name/inputs/production time/scope with results | DVE.50 | M |

### R7 — Installation Suitability Evaluation (2027-08-16 → 2027-10-08, 8 wk) — completes DVE
**Demo (SDP Inc 7):** Jenkins calls CLI → per-unit scored, concurrency-safe evaluation with blocking-decision and machine-readable results → consolidated report.

| Epic | Deliverable | Traces |
|---|---|---|
| E7.1 Installation Suitability Evaluation | D-17 | DVE.55–58 |
| E7.2 Reporting & CLI | D-14 | DVE.51–54 |
| E7.3 Release closure (full-stack acceptance) | — | regression of R1–R6 |

| Story | Title | Traces | Size |
|---|---|---|---|
| S7.1-01 | As the system, I run installation-suitability evaluations on the model with a rule model (rule id, heading, severity, weight, acceptance criterion, blocking status) scored per ADR-0018 | DVE.56 | L |
| S7.1-02 | As the system, I score structural/architectural conformance of a candidate unit | DVE.55.1 | M |
| S7.1-03 | As the system, I score interface/topic/communication conformance | DVE.55.2 | M |
| S7.1-04 | As the system, I score dependency/integration conformance | DVE.55.3 | M |
| S7.1-05 | As the system, I score resource/performance sufficiency | DVE.55.4 | M |
| S7.1-06 | As the pipeline, I receive a "non-conforming" blocking decision on critical findings, independent of total score | DVE.57 | M |
| S7.1-07 | As an automation client, I run multi-candidate evaluations concurrently with independent operation ids and machine-processable per-unit + aggregate results | DVE.58 | L |
| S7.2-01 | As an automation client, I start/query evaluations via CLI/build-tool integration with status streaming and concurrent independence | DVE.52–54 | L |
| S7.2-02 | As an operator, I export summary/detailed reports (per ADR-0018 format) covering all verification/analysis/evaluation results with mandatory content | DVE.51 | L |
| S7.3-01 | As QA, I run the full-stack acceptance demo across all six CSCs | — | L |

### R8 — Integration Hardening & Capacity Verification (2027-10-11 → 2028-01-28, 16 wk)
**Goal:** full-stack stabilization at ADR-0006/0020 targets. No new requirement traces. **Demo:** 72-hour soak under concurrent multi-session load.

| Epic | Scope | Traces |
|---|---|---|
| E8.1 Full-stack hardening (no SRS trace) | SDP Inc 8 | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S8.1-01 | As QA, I pass the complete STD regression suite on the full stack | — | L |
| S8.1-02 | As the platform team, I pass load/capacity tests at the ADR-0006/0020 targets | — | L |
| S8.1-03 | As the security owner, I pass the LDAP/session/API-token/authorization-matrix audit | — | M |
| S8.1-04 | As ops, I run a 72-hour soak plus approved defect burn-down | — | L |

### R9 — Pilot Operations, Training & Documentation (2028-01-31 → 2028-05-05, 14 wk)
**Goal:** institutional pilot without team support; enablement complete. No new requirement traces. **Demo:** pilot operators run end-to-end flows unassisted.

| Epic | Scope | Traces |
|---|---|---|
| E9.1 Pilot & enablement (no SRS trace) | SDP Inc 9 | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S9.1-01 | As a pilot operator, I run the full workflow suite unassisted | — | L |
| S9.1-02 | As UX, I burn down pilot feedback with full regression on each change | — | L |
| S9.1-03 | As the team, we publish user manual, runbooks, and training materials | — | M |
| S9.1-04 | As an operator, I validate ADR-0018 report output on real institutional data | — | M |

### R10 — Acceptance & Production Handover (2028-05-08 → 2028-06-30, 8 wk) — accepts the CSCI
**Goal:** formal CSCI acceptance and production handover; document baseline frozen. **Demo:** acceptance run of all six CSCs (per-increment demos re-performed).

| Epic | Scope | Traces |
|---|---|---|
| E10.1 Acceptance & handover (no SRS trace) | SDP Inc 10 | — |

| Story | Title | Traces | Size |
|---|---|---|---|
| S10.1-01 | As the acceptance board, I see the six-CSC acceptance run pass | — | L |
| S10.1-02 | As the CDR board, I close every deferred design point in ADR Roadmap §6.1 (ADR Accepted, or explicitly deferred) and freeze the document baseline | — | M |
| S10.1-03 | As ops, I receive the production handover with a rollback drill and closeout report | — | M |

---

## 4. Requirement → Release matrix (coverage proof)

| Component | Range | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|---|---|
| MDG | 1–22 | ●1–22 | | | | | | |
| SCG | 1–7 | | | | ●1–7 | | | |
| FDM | 1–6 | | | | | ●1–6 | | |
| ADM | 1–6 | | | | ●1, 3–4, 6 | ●2, 5 | | |
| SMM | 1–20 | | ●1–11, 17–20 | | | ●12–16 | | |
| DVE | 1–58 | ●1–9 | ●10–12 | ●13, 20–33, 45–49 | ●14.2, 16–18 | ●14.1, 15, 19 | ●34–44, 50 | ●51–58 |

**Totals:** 119/119 requirements, each owned by exactly one story or, for enumerated requirements, split by item across stories. 11 releases, 31 epics, 108 stories (97 traced and 11 closeout). Every traced story lands in R0–R7. The closing releases R8–R10 add hardening, pilot and acceptance work without new requirement traces.

ID scheme and vocabulary: [SRS §2–3](../requirements/SRS.md#2-conventions), [ADR-0002](../design/adr/0002-canonical-component-identifiers.md). Maps from earlier baselines: [SRS-TRACE §2](../requirements/SRS-TRACE.md#2-id-maps).
