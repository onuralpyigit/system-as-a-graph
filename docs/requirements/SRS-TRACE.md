# SRS Traceability and Implementation Status

This document tracks how far the code realizes [SRS.md](SRS.md). It contains:

1. the implementation status of every requirement, with the code that realizes it (§1);
2. the content that the Model Setup Data must carry for SMM and DVE (§2);
3. the details that the SRS defers to critical design, and the design point that settles each (§3).

**Baseline:** SRS.md, 119 requirements (MDG 22, SCG 7, FDM 6, ADM 6, SMM 20, DVE 58). Status as of 2026-12-02. Requirements are cited as defined in [SRS §2](SRS.md#2-conventions).

The other documents trace into the SRS directly:

* design: [SDD §4](../design/SDD.md#4-requirements-traceability) and the [ADR Roadmap §6.2](../design/ADR-ROADMAP.md#62-srs-requirements--adr);
* tests: [STD §7](../test/STD.md#7-requirements-traceability);
* plan: [BACKLOG §4](../planning/BACKLOG.md#4-requirement--release-matrix-coverage-proof).

The Turkish translations [SRS.tr.md](SRS.tr.md), [SDD.tr.md](../design/SDD.tr.md) and [STD.tr.md](../test/STD.tr.md) carry the same IDs, so this document applies to them unchanged.

---

## 1. Implementation status

**Legend:** **Done** = realized and covered by tests. **Partial** = some of it is realized, or it is realized by a mock adapter (the gap is noted). **—** = not started.

**Totals:** Done 17 (MDG 12, DVE 5). Partial 21 (MDG 10, SMM 2, DVE 9). Not started 81.

### 1.1 MDG (`mdg/`)

| Req | Status | Realized by | Gap / note |
|---|---|---|---|
| MDG.1 | Partial | `mdg/__init__.py` facade, `services/produce_model_setup_data.py` | Mock parsers (MDG.2.4) and synthesized attributes (§2.2) break "verifiable". |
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
| MDG.16 | Partial | `adapters/source_data/*`, `domain/model_setup_data_graph.py` | See §2.1. Items 3 and 5 are absent. Item 4 has no Lifespan. Item 6 has bandwidth only. |
| MDG.17 | Partial | `NOT_FOUND` markers in `model_setup_data_graph.py` | Several values are generated rather than marked as missing (§2.2). |
| MDG.18 | Partial | `services/acquire_project_context.py` | Missing data and access errors are detected. Format incompatibility is not detected as a separate case. |
| MDG.19 | Done | `SourceRepoAuthError`, `SourceRepoAccessError`, `SourceRepoIntegrityError` | |
| MDG.20 | Partial | `services/check_mandatory_fields.py`, `MANDATORY_FIELD_RULES` | Eight field rules exist. There is no manually entered data yet. |
| MDG.21 | Partial | `domain/error_record.py` | Records the project and platform (`project_platform`) but not the system version. |
| MDG.22 | Done | `adapters/model_setup_data/filesystem_model_setup_data_store.py`, `domain/model_setup_data.py` | |

### 1.2 SCG, FDM, ADM

| Req | Status | Design |
|---|---|---|
| SCG.1–7 | — | ADR-0013 |
| FDM.1–6 | — | ADR-0014, ADR-0020 (FDM.6) |
| ADM.1–6 | — | ADR-0012 |

### 1.3 SMM

The SMM component does not exist yet. The Model Setup Data graph (`mdg/domain/model_setup_data_graph.py`, shown by `dve/static/graph.js`) already pre-models parts of SMM.6–7.

| Req | Status | Present in the Model Setup Data graph |
|---|---|---|
| SMM.1–5 | — | |
| SMM.6 | Partial | Items 1–4 as `system_hierarchy` attributes (`csms_name`, `css_name`, `csci_name`, `csc_name`). Item 5 as `applications`. Item 6 as a `role` attribute. Items 7 and 8 as `topics` and `messages`. Item 9 as `nodes`, without a console/processor distinction. Item 10 as `networks`. Item 11 only as the `mw` string. Item 12 absent. Item 13 as `libraries`. |
| SMM.7 | Partial | Item 1 `runs_on`; items 3–4 `publishes_to`/`sends`, `subscribes_to`/`receives`; item 5 `uses`; item 6 the `role` attribute; item 8 `connects_to`. Items 2 and 7 are absent. |
| SMM.8–20 | — | ADR-0010, ADR-0011, ADR-0006 |

### 1.4 DVE (`dve/`)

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

## 2. Model Setup Data content needed downstream

MDG.16–17 define what the Model Setup Data must contain. This section records how far the code meets that today.

### 2.1 Required content and current state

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

### 2.2 Generated values that MDG.17 forbids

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

## 3. Details deferred to critical design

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

