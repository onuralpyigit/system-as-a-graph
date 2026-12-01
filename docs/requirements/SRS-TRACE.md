# SRS Traceability and Implementation Status

This document connects [SRS.md](SRS.md) to the rest of the repository. It contains:

1. the citation rules and the retired forms (§1);
2. maps from the two earlier SRS baselines to the current IDs (§2);
3. the implementation status of every requirement, with the code that realizes it (§3);
4. the content that the Model Setup Data must carry for SMM and DVE (§4);
5. the register of details deferred to critical design (§5);
6. the changes made in this SRS revision (§6).

**Baseline:** SRS.md, 119 requirements (MDG 22, SCG 7, FDM 6, ADM 6, SMM 20, DVE 58). Code at `8674af3`.

The other documents trace into this baseline:

* design: [SDD §4](../design/SDD.md#4-requirements-traceability) and the [ADR Roadmap §6.2](../design/ADR-ROADMAP.md#62-srs-requirements--adr);
* tests: [STD §7](../test/STD.md#7-requirements-traceability);
* plan: [BACKLOG §4](../planning/BACKLOG.md#4-requirement--release-matrix-coverage-proof).

The Turkish translations [SRS.tr.md](SRS.tr.md), [SDD.tr.md](../design/SDD.tr.md) and [STD.tr.md](../test/STD.tr.md) carry the same IDs, so every trace here applies to them unchanged.

---

## 1. Citation rules

The rules are in [SRS §2](SRS.md#2-conventions) and are summarized here:

* Cite `MDG.4`, an item as `SMM.6.13`, and a range as `DVE.23–33`. In code, write `SRS MDG.4`.
* Requirement numbers are append-only.

The following forms are **retired**. They may appear only in history notes that are marked as such:

| Retired form | Use instead |
|---|---|
| `SaaG`, "System as a Graph" (as product name) | Digital System Model (DSM) |
| `MSG`, `MVU`, `SaaG-MSG`, `TC-MSG-*` | `MDG`, `TC-MDG-*` |
| `TDM` (Telemetry Data Manager), `SVY`, `SaaG-TDM`, `TC-TDM-*`, `FDM-INF.1` | `FDM`, `TC-FDM-*`, `FDM.6` |
| `CSM` (as component), `SMY`, `SaaG-CSM`, `TC-CSM-*` | `SMM`, `TC-SMM-*` |
| `SUR`, `AVY`, `TDM` (Turkish meaning: DVE) | `SCG`, `ADM`, `DVE` |
| `SRS DSM-MDG req N`, `(req N)` | `SRS MDG.n` |
| "Model Data" (without "Setup"), "Model Setup Generator" | Model Setup Data, Model Data Generator |
| "System Model" (without "Core") for the built model | Core System Model |

---

## 2. ID maps

The maps were generated mechanically, and every old ID has a target. No requirement was merged away. Where an old requirement now spans several requirements, all of them are listed.

#### 156 + 1 baseline (cited by the design set before this revision) → current

| Old | New | Old | New | Old | New |
|---|---|---|---|---|---|
| MDG.1 | MDG.1 | MDG.2 | MDG.2.1 | MDG.3 | MDG.2.2 |
| MDG.4 | MDG.2.3 | MDG.5 | MDG.2.4 | MDG.6 | MDG.3.1 |
| MDG.7 | MDG.3.2 | MDG.8 | MDG.4 | MDG.9 | MDG.5 |
| MDG.10 | MDG.6 | MDG.11 | MDG.7 | MDG.12 | MDG.8 |
| MDG.13 | MDG.9 | MDG.14 | MDG.10 | MDG.15 | MDG.12 |
| MDG.16 | MDG.18 | MDG.17 | MDG.13 | MDG.18 | MDG.14 |
| MDG.19 | MDG.15 | MDG.20 | MDG.19 | MDG.21 | MDG.20 |
| MDG.22 | MDG.21 | MDG.23 | MDG.22 |  |  |
| SCG.1 | SCG.1 | SCG.2 | SCG.2 | SCG.3 | SCG.3 |
| SCG.4 | SCG.4 | SCG.5 | SCG.5 | SCG.6 | SCG.6 |
| SCG.7 | SCG.7 |  |  |  |  |
| FDM.1 | FDM.1 | FDM.2 | FDM.2 | FDM.3 | FDM.3 |
| FDM.4 | FDM.4 | FDM.5 | FDM.5 | FDM-INF.1 | FDM.6 |
| ADM.1 | ADM.1 | ADM.2 | ADM.2 | ADM.3 | ADM.3 |
| ADM.4 | ADM.4 | ADM.5 | ADM.5 | ADM.6 | ADM.6 |
| SMM.1 | SMM.1 | SMM.2 | SMM.2 | SMM.3 | SMM.3 |
| SMM.4 | SMM.4 | SMM.5 | SMM.5 | SMM.6 | SMM.6.1 |
| SMM.7 | SMM.6.2 | SMM.8 | SMM.6.3 | SMM.9 | SMM.6.4 |
| SMM.10 | SMM.6.5 | SMM.11 | SMM.6.6 | SMM.12 | SMM.6.7 |
| SMM.13 | SMM.6.8 | SMM.14 | SMM.6.9 | SMM.15 | SMM.6.10 |
| SMM.16 | SMM.6.11 | SMM.17 | SMM.6.12 | SMM.18 | SMM.7.1 |
| SMM.19 | SMM.7.2 | SMM.20 | SMM.7.3 | SMM.21 | SMM.7.4 |
| SMM.22 | SMM.7.5 | SMM.23 | SMM.7.6 | SMM.24 | SMM.8 |
| SMM.25 | SMM.9 | SMM.26 | SMM.10 | SMM.27 | SMM.17 |
| SMM.28 | SMM.18 | SMM.29 | SMM.19 | SMM.30 | SMM.20 |
| SMM.31 | SMM.11 | SMM.32 | SMM.13 | SMM.33 | SMM.12 |
| SMM.34 | SMM.13 | SMM.35 | SMM.14 | SMM.36 | SMM.15 |
| SMM.37 | SMM.16 |  |  |  |  |
| DVE.1 | DVE.1 | DVE.2 | DVE.2 | DVE.3 | DVE.3 |
| DVE.4 | DVE.4 | DVE.5 | DVE.6 | DVE.6 | DVE.8 |
| DVE.7 | DVE.5 | DVE.8 | DVE.9 | DVE.9 | DVE.10 |
| DVE.10 | DVE.14.1 | DVE.11 | DVE.14.2 | DVE.12 | DVE.15 |
| DVE.13 | DVE.16 | DVE.14 | DVE.17 | DVE.15 | DVE.18 |
| DVE.16 | DVE.19 | DVE.17 | DVE.13 | DVE.18 | DVE.45 |
| DVE.19 | DVE.11 | DVE.20 | DVE.12 | DVE.21 | DVE.46 |
| DVE.22 | DVE.47 | DVE.23 | DVE.48 | DVE.24 | DVE.49 |
| DVE.25 | DVE.50 | DVE.26 | DVE.51 | DVE.27 | DVE.52–54 |
| DVE.28 | DVE.20 | DVE.29 | DVE.20 | DVE.30 | DVE.21 |
| DVE.31 | DVE.22 | DVE.32 | DVE.23.1 | DVE.33 | DVE.23.2 |
| DVE.34 | DVE.23.3 | DVE.35 | DVE.23.4 | DVE.36 | DVE.24.1 |
| DVE.37 | DVE.24.2 | DVE.38 | DVE.24.3 | DVE.39 | DVE.25 |
| DVE.40 | DVE.26 | DVE.41 | DVE.27.1 | DVE.42 | DVE.27.2 |
| DVE.43 | DVE.27.3 | DVE.44 | DVE.28 | DVE.45 | DVE.29 |
| DVE.46 | DVE.30 | DVE.47 | DVE.31 | DVE.48 | DVE.32 |
| DVE.49 | DVE.33 | DVE.50 | DVE.22 | DVE.51 | DVE.20 |
| DVE.52 | DVE.34 | DVE.53 | DVE.35 | DVE.54 | DVE.36 |
| DVE.55 | DVE.37.1 | DVE.56 | DVE.37.2 | DVE.57 | DVE.38 |
| DVE.58 | DVE.39 | DVE.59 | DVE.40 | DVE.60 | DVE.41.1 |
| DVE.61 | DVE.41.2 | DVE.62 | DVE.41.3 | DVE.63 | DVE.41.4 |
| DVE.64 | DVE.41.5 | DVE.65 | DVE.41.6 | DVE.66 | DVE.42.1 |
| DVE.67 | DVE.42.2 | DVE.68 | DVE.42.3 | DVE.69 | DVE.43 |
| DVE.70 | DVE.44 | DVE.71 | DVE.55 | DVE.72 | DVE.55.1 |
| DVE.73 | DVE.55.2 | DVE.74 | DVE.55.3 | DVE.75 | DVE.55.4 |
| DVE.76 | DVE.56 | DVE.77 | DVE.57 | DVE.78 | DVE.58 |

#### 112 baseline (cited by the code before this revision) → current

| Old | New | Old | New | Old | New |
|---|---|---|---|---|---|
| MDG.1 | MDG.1 | MDG.2 | MDG.2 | MDG.3 | MDG.3 |
| MDG.4 | MDG.4 | MDG.5 | MDG.5 | MDG.6 | MDG.6 |
| MDG.7 | MDG.7 | MDG.8 | MDG.8 | MDG.9 | MDG.9 |
| MDG.10 | MDG.10 | MDG.11 | MDG.12 | MDG.12 | MDG.18 |
| MDG.13 | MDG.13 | MDG.14 | MDG.14 | MDG.15 | MDG.15 |
| MDG.16 | MDG.19 | MDG.17 | MDG.20 | MDG.18 | MDG.21 |
| MDG.19 | MDG.22 |  |  |  |  |
| SCG.1 | SCG.1 | SCG.2 | SCG.2 | SCG.3 | SCG.3 |
| SCG.4 | SCG.4 | SCG.5 | SCG.5 | SCG.6 | SCG.6 |
| SCG.7 | SCG.7 |  |  |  |  |
| FDM.1 | FDM.1 | FDM.2 | FDM.2 | FDM.3 | FDM.3 |
| FDM.4 | FDM.4 | FDM.5 | FDM.5 | FDM.6 | FDM.6 |
| ADM.1 | ADM.1 | ADM.2 | ADM.2 | ADM.3 | ADM.3 |
| ADM.4 | ADM.4 | ADM.5 | ADM.5 | ADM.6 | ADM.6 |
| SMM.1 | SMM.1 | SMM.2 | SMM.2 | SMM.3 | SMM.3 |
| SMM.4 | SMM.4 | SMM.5 | SMM.5 | SMM.6 | SMM.6 |
| SMM.7 | SMM.7 | SMM.8 | SMM.8 | SMM.9 | SMM.9 |
| SMM.10 | SMM.12 | SMM.11 | SMM.13 | SMM.12 | SMM.14 |
| SMM.13 | SMM.15 | SMM.14 | SMM.16 | SMM.15 | SMM.10 |
| SMM.16 | SMM.17 | SMM.17 | SMM.18 | SMM.18 | SMM.19 |
| SMM.19 | SMM.20 | SMM.20 | SMM.11 |  |  |
| DVE.1 | DVE.1 | DVE.2 | DVE.2 | DVE.3 | DVE.3 |
| DVE.4 | DVE.4 | DVE.5 | DVE.6 | DVE.6 | DVE.8 |
| DVE.7 | DVE.5 | DVE.8 | DVE.9 | DVE.9 | DVE.10 |
| DVE.10 | DVE.14 | DVE.11 | DVE.15 | DVE.12 | DVE.16 |
| DVE.13 | DVE.17 | DVE.14 | DVE.18 | DVE.15 | DVE.20 |
| DVE.16 | DVE.19 | DVE.17 | DVE.13 | DVE.18 | DVE.21 |
| DVE.19 | DVE.22 | DVE.20 | DVE.23 | DVE.21 | DVE.24 |
| DVE.22 | DVE.25 | DVE.23 | DVE.26 | DVE.24 | DVE.27 |
| DVE.25 | DVE.28 | DVE.26 | DVE.29 | DVE.27 | DVE.30 |
| DVE.28 | DVE.31 | DVE.29 | DVE.32 | DVE.30 | DVE.33 |
| DVE.31 | DVE.34 | DVE.32 | DVE.35 | DVE.33 | DVE.36 |
| DVE.34 | DVE.37 | DVE.35 | DVE.38 | DVE.36 | DVE.39 |
| DVE.37 | DVE.40 | DVE.38 | DVE.41 | DVE.39 | DVE.42 |
| DVE.40 | DVE.43 | DVE.41 | DVE.44 | DVE.42 | DVE.45 |
| DVE.43 | DVE.11–12 | DVE.44 | DVE.46 | DVE.45 | DVE.47 |
| DVE.46 | DVE.48 | DVE.47 | DVE.49 | DVE.48 | DVE.50 |
| DVE.49 | DVE.51 | DVE.50 | DVE.52–54 | DVE.51 | DVE.55 |
| DVE.52 | DVE.56 | DVE.53 | DVE.57 | DVE.54 | DVE.58 |

The deferred design points of the [ADR Roadmap §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr) are re-traced in §5.

---

## 3. Implementation status

**Legend:** **Done** = realized and covered by tests. **Partial** = some of it is realized, or it is realized by a mock adapter (the gap is noted). **—** = not started.

**Totals:** Done 17 (MDG 12, DVE 5). Partial 21 (MDG 10, SMM 2, DVE 9). Not started 81.

### 3.1 MDG (`mdg/`)

| Req | Status | Realized by | Gap / note |
|---|---|---|---|
| MDG.1 | Partial | `mdg/__init__.py` facade, `services/produce_model_setup_data.py` | Mock parsers (MDG.2.4) and synthesized attributes (§4.2) break "verifiable". |
| MDG.2 | Partial | Items 1 and 2: `adapters/config_management/mysql_config_management_repository.py`, `adapters/source_code/git_source_code_repository.py` | Item 3: no package repository adapter. Item 4: topology comes from the ansible repo through the source code repository (`adapters/source_data/ansible_repo_parser.py`, a mock). |
| MDG.3 | Partial | Item 1: ansible repo parser (mock) | DP-09 is open. Item 2 (manual entry) is not started. |
| MDG.4 | Partial | `domain/data_source.py`, `dve/services/data_source_service.py`, `dve.ini` | Configuration is kept in memory per session and cannot be saved. Credentials stay out of the file and the error records, as required. |
| MDG.5 | Done | `domain/project_context.py`, `domain/workspace.py` | |
| MDG.6–8 | Done | `ports/config_management_repository.py`, `services/acquire_project_context.py` | |
| MDG.9 | Done | `VersionRecord.is_effective` | |
| MDG.10 | Done | `services/build_software_unit_inventory.py`, `domain/inventory.py` | |
| MDG.11 | Partial | `GET /api/units/<unit>/versions` | For now this lists source code repository tags. The Package Repository adapter is missing. |
| MDG.12 | Done | `domain/inventory.py`, `POST /api/mdg/run` `candidates` | |
| MDG.13 | Done | `services/acquire_source_code.py` | |
| MDG.14 | Done | `domain/acquired_file.py` | |
| MDG.15 | Done | `adapters/source_code/mandatory_files.py` | The file list is a placeholder (`mdg.ini [mandatory_files]`) until DP-10 is decided. |
| MDG.16 | Partial | `adapters/source_data/*`, `domain/model_setup_data_graph.py` | See §4.1. Items 3 and 5 are absent. Item 4 has no Lifespan. Item 6 has bandwidth only. |
| MDG.17 | Partial | `NOT_FOUND` markers in `model_setup_data_graph.py` | Several values are generated rather than marked as missing (§4.2). |
| MDG.18 | Partial | `services/acquire_project_context.py` | Missing data and access errors are detected. Format incompatibility is not detected as a separate case. |
| MDG.19 | Done | `SourceRepoAuthError`, `SourceRepoAccessError`, `SourceRepoIntegrityError` | |
| MDG.20 | Partial | `services/check_mandatory_fields.py`, `MANDATORY_FIELD_RULES` | Eight field rules exist. There is no manually entered data yet. |
| MDG.21 | Partial | `domain/error_record.py` | Records the project and platform (`project_platform`) but not the system version. |
| MDG.22 | Done | `adapters/model_setup_data/filesystem_model_setup_data_store.py`, `domain/model_setup_data.py` | |

### 3.2 SCG, FDM, ADM

| Req | Status | Design |
|---|---|---|
| SCG.1–7 | — | ADR-0013 |
| FDM.1–6 | — | ADR-0014, ADR-0020 (FDM.6) |
| ADM.1–6 | — | ADR-0012 |

### 3.3 SMM

The SMM component does not exist yet. The Model Setup Data graph (`mdg/domain/model_setup_data_graph.py`, shown by `dve/static/graph.js`) already pre-models parts of SMM.6–7.

| Req | Status | Present in the Model Setup Data graph |
|---|---|---|
| SMM.1–5 | — | |
| SMM.6 | Partial | Items 1–4 as `system_hierarchy` attributes (`csms_name`, `css_name`, `csci_name`, `csc_name`). Item 5 as `applications`. Item 6 as a `role` attribute. Items 7 and 8 as `topics` and `messages`. Item 9 as `nodes`, without a console/processor distinction. Item 10 as `networks`. Item 11 only as the `mw` string. Item 12 absent. Item 13 as `libraries`. |
| SMM.7 | Partial | Item 1 `runs_on`; items 3–4 `publishes_to`/`sends`, `subscribes_to`/`receives`; item 5 `uses`; item 6 the `role` attribute; item 8 `connects_to`. Items 2 and 7 are absent. |
| SMM.8–20 | — | ADR-0010, ADR-0011, ADR-0006 |

### 3.4 DVE (`dve/`)

| Req | Status | Realized by | Gap / note |
|---|---|---|---|
| DVE.1 | Partial | `dve/api.py`, `templates/index.html`, `static/app.js` | MDG operations only. |
| DVE.2 | Partial | `dve/__init__.py` runtime, `adapters/multiprocessing_task_runner.py` | MDG only. |
| DVE.3 | Partial | `adapters/ldap_directory_service.py` (mock), `domain/user.py` | Two fixed users. Roles are stored but not enforced. DP-31 is open. |
| DVE.4 | Done | `/api/projects…/versions`, selector in the UI | |
| DVE.5 | Partial | `POST /api/data-sources/connect/<source>`, source tiles in `app.js` | The check runs once, at connect. There is no time of last check and no refresh (DP-32). Two of the four sources are shown. |
| DVE.6 | Done | `GET …/mdg-files`, `…/model`, `…/download` | |
| DVE.7 | Done | `POST …/mdg-files`, `mdg.domain.model_setup_data.check_payload` | |
| DVE.8 | Done | `POST /api/mdg/run`, `GET /api/mdg/tasks/<id>`, `POST …/cancel`, `domain/task_status.py` | `PENDING`/`STARTED` → in progress, `SUCCESS` → successful, `FAILURE` → failed, `REVOKED` → cancelled. |
| DVE.9 | Done | Task log lines and the error panel (`app.js`) | |
| DVE.10 | — | | Needs SMM. |
| DVE.11 | Partial | Search panel in `app.js`/`graph.js` | Works on the Model Setup Data graph. Filters are partial. |
| DVE.12 | Partial | `static/graph.js` (AntV G6) | Works on the Model Setup Data graph, not the Core System Model. |
| DVE.13–51 | — | | Needs SMM and ADM. |
| DVE.52 | Partial | REST API (`dve/api.py`) | Automation clients can call the API. There is no CLI client: `dsm` only starts the server. |
| DVE.53 | Partial | `GET /api/mdg/tasks/<id>` | Any client can poll by task ID. The UI shows only the task it started itself. |
| DVE.54 | Partial | `adapters/multiprocessing_task_runner.py` | Productions run concurrently. No analysis operations exist yet. |
| DVE.55–58 | — | | ADR-0018 |

---

## 4. Model Setup Data content needed downstream

MDG.16–17 define what the Model Setup Data must contain. This section records how far the code meets that today.

### 4.1 Required content and current state

| Content | SRS | Needed by | In Model Setup Data today |
|---|---|---|---|
| CSU name, version, candidate flag | MDG.10, 12 | SMM.6.5, SMM.11, DVE.55–58 | Yes |
| System hierarchy (System, Segment, CSCI, CSC) | MDG.16.1 | SMM.6.1–6.4, SMM.7.7 | As attributes, not nodes |
| Role assignment | MDG.16.1–16.2 | SMM.6.6, SMM.7.6 | As an attribute (mock parser) |
| Processor/console units and their type | MDG.16.1 | SMM.6.9, DVE.26 | Nodes without a type (mock) |
| Core count and memory size per unit | MDG.16.6 | SMM.8.5, DVE.27.1 | **No** (`hw` string only) |
| Network components, links and bandwidth | MDG.16.1, 16.6 | SMM.6.10, SMM.7.8, DVE.38 | Yes (mock) |
| Middleware services | MDG.16.1 | SMM.6.11, SMM.7.2 | `mw` string only |
| Communication technology services, endpoints, direction | MDG.16.1 | SMM.6.12, DVE.25 | **No** |
| QoS: Durability, Reliability, Transport Priority | MDG.16.4 | SMM.8.4, DVE.23 | Yes (mock) |
| QoS: Lifespan | MDG.16.4 | DVE.23.3 | **No** |
| Topic and message content definitions | MDG.16.5 | DVE.24.3, SCG.4 | **No** |
| Publish/subscribe per unit | MDG.16.2 | SMM.7.3–7.4, DVE.24 | Yes |
| Library and unit dependencies | MDG.16.2 | SMM.7.5, DVE.31 | Yes |
| CPU core allocation per unit | MDG.16.3 | SMM.8.1, DVE.27 | **No** |
| OS settings per unit host | MDG.16.3 | SMM.8.2, DVE.28 | **No** (`os` name only) |
| Runtime environment configuration (JVM memory, etc.) | MDG.16.3 | SMM.8.3, DVE.29 | **No** |
| "High performance" designation per unit | MDG.16.3 | DVE.27.3 | **No** (DP-04) |

### 4.2 Generated values that MDG.17 forbids

These values are generated rather than acquired from a source. Each must be replaced by acquired data or by a missing marker. Until then, no verification rule may use it as evidence (DVE.46.6).

| Attribute | Where | How it is produced |
|---|---|---|
| `applications[].priority`, `applications[].hotstandby` | `model_setup_data_graph.py` `_application` | `random.Random(name).choice(...)` |
| `topics[].frequency` | `source_data.py` `Topic.frequency` | Derived from reliability and transport priority |
| `topics[].criticality` | `source_data.py` `Topic.criticality` | A weighted score of the three QoS values |
| Topic QoS values and sizes | `adapters/source_data/type_support_parser.py` | Fixed mock data |
| Nodes, roles, criticality, networks, links | `system_repo_parser.py`, `ansible_repo_parser.py` | Fixed mock data |
| Messages | `message_file_parser.py` | Fixed mock data |

The graph builder also drops links whose ends are unknown, and relations whose source unit is unknown, without recording an error (`model_setup_data_graph.py`). MDG.20–21 require it to record them.

---

## 5. Details deferred to critical design

| Req | Deferred detail | DP | ADR |
|---|---|---|---|
| MDG.3.1 | Automatic topology source | DP-09 | ADR-0008 |
| MDG.15 | Mandatory file list | DP-10 | ADR-0008 |
| SCG.2 | Simulation processes | DP-11 | ADR-0013 |
| FDM.6 | Disk capacity | DP-15 | ADR-0020 |
| ADM.4 | Analytical Evaluation Data format | DP-12 | ADR-0012 |
| SMM.20 | Number of concurrent users | DP-16 | ADR-0006 |
| DVE.3 | Role-based authorizations | DP-31 | ADR-0019 |
| DVE.5 | Data source status refresh interval | DP-32 | ADR-0015 |
| DVE.23 | QoS rules | DP-01 | ADR-0016 |
| DVE.25 | Communication services in scope | DP-02 | ADR-0016 |
| DVE.26 | Load-balancing rules | DP-03 | ADR-0016 |
| DVE.27 | Core allocation rules | DP-04 | ADR-0016 |
| DVE.28 | OS settings rules | DP-05 | ADR-0016 |
| DVE.29 | Memory allocation rules | DP-06 | ADR-0016 |
| DVE.30 | Resource contention criteria | DP-33 | ADR-0016 |
| DVE.33 | Architectural rules | DP-07 | ADR-0016 |
| DVE.45 | Conforming/non-conforming rules | DP-08 | ADR-0016 |
| DVE.51 | Report file format | DP-13 | ADR-0018 |
| DVE.56 | Scoring method | DP-14 | ADR-0018 |
| DVE.58 | Machine-processable result format | DP-23 | ADR-0005 |

The legacy design-point traces in the ADR Roadmap were re-keyed with the §2 maps.

---

## 6. What this SRS revision changed

Compared with the 112-requirement baseline:

* **Structure.**
  * IDs are now explicit and requirements are grouped into subsections.
  * The "DSM shall have a … component" boilerplate became component descriptions.
  * A glossary (SRS §3) defines every artifact, plus *traceable*, *context* and *evaluation profile*.
* **New requirements.**
  * MDG.11: candidate versions come from the Package Repository.
  * MDG.16–17: the content of the Model Setup Data, with no generated values.
  * DVE.7: adding an externally produced file, as built.
* **Splits.** DVE.43 became DVE.11–12. DVE.50 became DVE.52–54.
* **Extended lists.**
  * SMM.6 gained item 13, Library. SMM.7 gained item 7 (containment) and item 8 (network connection).
  * SMM.8 is now an enumerated list.
  * MDG.22 lists the contents of the file.
  * DVE.8 adds cancellation and the "cancelled" state.
* **Clarified wording.**
  * "Display" moved from MDG into DVE (MDG.19).
  * The error record now includes the system version (MDG.21).
  * Drift is compared against the Core System Model (DVE.42).
  * Installation evaluation runs on the evaluation's own model (DVE.55 ↔ SMM.11).
  * Unmatched records are reported in both directions (SMM.16).
  * Model status values are defined (SMM.10).
  * DVE now interacts with FDM too (DVE.2).
  * Credentials are kept out of output files (MDG.4).
* **Hidden TBDs made explicit.** DP-31 (DVE.3), DP-32 (DVE.5), DP-33 (DVE.30).
