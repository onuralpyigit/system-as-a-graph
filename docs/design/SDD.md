# Software Design Description (SDD): Digital System Model (DSM)

This document describes the design that satisfies the [SRS](../requirements/SRS.md):

* §1 states the CSCI-wide decisions.
* §2 gives the architecture: components, concept of execution, interfaces and data stores.
* §3 details the design of each component.
* §4 traces every SRS requirement to a design element.

The SRS defines what the system does; this SDD defines how. The [ADRs](ADR-ROADMAP.md) record why. Each section links to the ADR that governs it.

A Turkish translation with the same section numbers and IDs is in [SDD.tr.md](SDD.tr.md). This document is normative.

**Status markers:** ✅ **Built** means the element exists in the code at `8674af3`. 🔶 **Partial** means it is built with a mock adapter or with stated gaps. ⬜ **Planned** means it is designed in an ADR but not yet built. Per-requirement status is in [SRS-TRACE §3](../requirements/SRS-TRACE.md#3-implementation-status).

---

## 1. CSCI-Wide Design Decisions

1. **Static digital twin.** The CSCI never runs the target system's software units. It builds a node-relationship model of the architecture and analyzes that model (SRS MDG.1, SMM.1).
2. **Separable layers.** The Core System Model is the structural layer, built from Model Setup Data. The Analytical Evaluation Data is the behavioral layer, built from field records or synthetic data. SMM binds the second to the first without altering the first, and the two stay separable (SMM.15; [ADR-0012](adr/0012-analytical-evaluation-data.md)).
3. **Non-destructive experimentation.** What-if changes happen only on a Working Model, never on a Core System Model (DVE.13, DVE.20; [ADR-0011](adr/0011-graph-store-and-model-instances.md)).
4. **One validation and error-record pattern.** Every acquisition path (configuration data, source files, field records, synthetic data, Model Setup Data) runs format, integrity and mandatory-field checks. It records each failure with one shared error-record type: status, reason, source, context and time (MDG.21, FDM.5, ADM.5–6, SMM.3, SMM.9; [ADR-0009](adr/0009-model-data-file-and-error-records.md)).
5. **Ports and adapters per component.** Every component reaches external systems through ports. Tests inject fake adapters, and components hand persisted artifacts to one another by reference ([ADR-0003](adr/0003-ports-adapters-and-csc-integration.md)). ✅ in `mdg` and `dve`.
6. **One operation, one child process.** Every long-running operation runs in its own spawned child process. Its status, progress and log are visible to every client (DVE.8, DVE.53–54, SMM.20; [ADR-0006](adr/0006-operation-execution-and-concurrency.md)). ✅ for Model Setup Data production.
7. **Offline modular monolith.** A single `dsm` process tree is installed from CPython 3.9 wheelhouses on a host without containers ([ADR-0004](adr/0004-deployment-and-repository-layout.md)). ✅

---

## 2. Architecture

### 2.1 Components

| Component | ID | Package | Status | SRS | SDD | Main ADRs |
|---|---|---|---|---|---|---|
| Model Data Generator | MDG | `mdg/` | 🔶 Partial | §4 | §3.1 | 0008, 0009 |
| Scenario Generator | SCG | `scg/` | ⬜ Planned | §5 | §3.2 | 0013 |
| Field Data Manager | FDM | `fdm/` | ⬜ Planned | §6 | §3.3 | 0014 |
| Analytical Data Manager | ADM | `adm/` | ⬜ Planned | §7 | §3.4 | 0012 |
| System Model Manager | SMM | `smm/` | ⬜ Planned | §8 | §3.5 | 0010, 0011 |
| Design Verification Engine | DVE | `dve/` | 🔶 Partial | §9 | §3.6 | 0005, 0015, 0016–0018 |

MDG is a library that DVE calls. DVE is the only process that users and automation clients reach.

### 2.2 Concept of execution

1. **MDG** acquires and checks the data of one context and saves it as a Model Setup Data file. ✅
2. **SMM** checks the file and builds a Core System Model from it. ⬜
3. Independently, **SCG** produces synthetic data from a scenario, and **FDM** stores uploaded System Field Records. ⬜
4. **ADM** turns either field records or synthetic data, never both in one run, into Analytical Evaluation Data. ⬜
5. **SMM** binds the Analytical Evaluation Data to the Core System Model and records which source produced it. ⬜
6. **DVE** drives every step for users and automation clients, and runs verification, analysis and installation evaluation on the model. 🔶 (step 1 only)

**Figure 1. Concept of execution**

```mermaid
flowchart TD
    A["1. MDG: Model Setup Data file"] --> B["2. SMM: Core System Model"]
    C["3a. SCG: synthetic data"] --> F["4. ADM: Analytical Evaluation Data"]
    E["3b. FDM: System Field Records"] --> F
    F --> G["5. SMM: bind to the Core System Model"]
    B --> G
    G --> H["6. DVE"]
    H --> I["Structural verification (DVE.20–33)"]
    H --> J["Simulation and field analysis (DVE.34–44)"]
    H --> K["Installation evaluation (DVE.55–58)"]
```

### 2.3 Interfaces

**Table 1. External interfaces**

| ID | Interface | Direction | Component | SRS | As built / decided |
|---|---|---|---|---|---|
| EXT-IF-01 | Configuration management database | Query/response | MDG | MDG.2.1, 5–9, 18 | ✅ PyMySQL (`MysqlConfigManagementRepository`); ADR-0008 |
| EXT-IF-02 | Source code repository | Inbound | MDG | MDG.2.2, 13–15, 19 | ✅ `git` CLI over HTTPS (`GitSourceCodeRepository`); ADR-0008 |
| EXT-IF-03 | Software Units Package Repository | Inbound | MDG | MDG.2.3, 11 | ⬜ HTTPS REST `IPackageRepository`; ADR-0008 |
| EXT-IF-04 | Network topology data source | Inbound (automatic or manual) | MDG | MDG.2.4, 3 | 🔶 ansible repository cloned through EXT-IF-02, mock parser; manual entry planned; ADR-0008 |
| EXT-IF-05 | System field data recording mechanism | Inbound (upload) | FDM | FDM.2 | ⬜ export-file upload over HTTPS; ADR-0014 |
| EXT-IF-06 | LDAP directory service | Query/response | DVE | DVE.3 | 🔶 mock `LdapDirectoryService` (two fixed users); search-and-bind planned; ADR-0019 |
| EXT-IF-07 | Build automation tools / CLI | Bidirectional | DVE | DVE.52–54, 57–58 | 🔶 REST API ✅, CLI client ⬜; ADR-0005 |

**Table 2. Internal interfaces**

| ID | Interface | Direction | SRS | As built / decided |
|---|---|---|---|---|
| INT-IF-01 | Model Setup Data handoff | MDG → SMM | MDG.22, SMM.2 | 🔶 JSON file under the workspace (`FilesystemModelSetupDataStore`); SMM consumer ⬜; ADR-0003, ADR-0009 |
| INT-IF-02 | Synthetic data handoff | SCG → ADM | SCG.7, ADM.3 | ⬜ ADR-0003, ADR-0013 |
| INT-IF-03 | Field records handoff | FDM → ADM | FDM.4, ADM.2 | ⬜ ADR-0003, ADR-0014 |
| INT-IF-04 | Analytical Evaluation Data handoff | ADM → SMM | ADM.4, SMM.12 | ⬜ ADR-0003, ADR-0012 |
| INT-IF-05 | Core System Model access | SMM → DVE | SMM.17–18 | ⬜ `ModelReader` façade; ADR-0003, ADR-0011 |

Every acquisition interface reports its own missing-data, access, authorization, format and integrity errors (§1, decision 4). The [ADR Roadmap §6.1](ADR-ROADMAP.md#61-deferred-design-points--adr) holds the protocol decisions (DP-17…DP-28).

### 2.4 Data stores

**Table 3. Data stores**

| Store | Contents | Owner | SRS | Technology |
|---|---|---|---|---|
| Model Setup Data file | Context, inventory, file records, extracted graph and error records of one run | MDG | MDG.22 | ✅ JSON at `<workspace>/<project>/<platform>/<version>/<run_id>/<project>_<platform>_<version>.json`; versioned schema planned (ADR-0009) |
| Software Unit Version Inventory | Unit name and version per context, candidates marked | MDG | MDG.10, 12 | ✅ inside the Model Setup Data file; SQLite table planned (ADR-0007) |
| Operation records and task log | State, progress and log of each operation | DVE | DVE.8, 49, 53 | ✅ in memory for the process lifetime (`InMemoryTaskLog`); SQLite planned (ADR-0006, ADR-0007) |
| Field records store | Uploaded System Field Records | FDM | FDM.1–4 | ⬜ files and SQLite catalog (ADR-0014) |
| Core System Model | Structural graph and derived dependency view | SMM | SMM.4–8 | ⬜ native graph server behind `IGraphStore` (ADR-0010, ADR-0011) |
| Analytical Evaluation Data | Behavioral overlay bound to a Core System Model | SMM | SMM.13–15 | ⬜ JSON Lines and an overlay SQLite file (ADR-0012) |
| Working Model | Modifiable copy of a Core System Model | DVE | DVE.13 | ⬜ isolated graph instance (ADR-0011) |
| Findings, operations and reports | Findings, cause-effect links, reports | DVE | DVE.45–51 | ⬜ SQLite `dsm.db` (ADR-0007) |

Every store is keyed by context. The Analytical Evaluation Data and the findings keep the source (field or synthetic) they came from.

---

## 3. Detailed Design

### 3.1 MDG: Model Data Generator (`mdg/`) 🔶

**Structure.**
* `domain/` holds the value types: `DataSourceConfig`, `ProjectContext`, `SoftwareUnitVersionInventory`, `AcquiredFile`, `ErrorRecord`, `ModelSetupData`, `ModelSetupDataGraph`.
* `ports/` holds the interfaces.
* `adapters/` holds their implementations.
* `services/` holds the use cases.
* The façade `mdg/__init__.py` wires adapters from `mdg.ini` and exposes `produce_model_setup_data(...)`.

**Production run** (`services/produce_model_setup_data.py`, `ProduceModelSetupData.execute`):
1. acquire the context;
2. build the inventory and apply candidates;
3. clone and parse the system repository and the ansible repository;
4. clone every unit that the system repository names and record its files and errors;
5. optionally regenerate the code, then parse each unit;
6. parse type support and message files;
7. run the mandatory-field checks;
8. build the graph and save the file.

Progress is reported as a percentage plus the name of the current phase.

| Design element | Realized by | SRS | Status |
|---|---|---|---|
| **Data source configuration**: type, name, access method, address and credentials per source | `domain/data_source.py`; saved per session by DVE `DataSourceService` | MDG.2–4 | 🔶 not yet savable; package repository and manual topology are planned |
| **Configuration data acquisition**: projects, platforms, versions, effective mark, CMDB errors | `ports/config_management_repository.py`, `adapters/config_management/mysql_config_management_repository.py`, `services/acquire_project_context.py` | MDG.5–9, 18 | ✅ (format incompatibility is not a separate case) |
| **Inventory manager**: inventory, available candidate versions, candidates applied | `domain/inventory.py`, `services/build_software_unit_inventory.py`; versions from source code repository tags for now | MDG.10–12 | 🔶 Package Repository adapter planned (ADR-0008) |
| **Source acquisition**: clone at version, file records, mandatory files, repository errors | `ports/source_code_repository.py`, `adapters/source_code/{git_source_code_repository,mandatory_files,gmake_build_runner}.py`, `services/acquire_source_code.py` | MDG.13–15, 19 | ✅ |
| **Content extraction**: entities, relationships, attributes, QoS, content definitions, capacities | `ports/*_parser.py`, `adapters/source_data/{system_repo,ansible_repo,source_code,type_support,message_file}_parser.py` | MDG.16–17 | 🔶 four parsers are mocks, and some values are generated ([SRS-TRACE §4](../requirements/SRS-TRACE.md#4-model-setup-data-content-needed-downstream)) |
| **Validation and assembly**: mandatory fields, error records, graph, file | `services/check_mandatory_fields.py`, `domain/error_record.py`, `domain/model_setup_data_graph.py`, `domain/model_setup_data.py`, `adapters/model_setup_data/filesystem_model_setup_data_store.py` | MDG.1, 20–22 | 🔶 error records lack the system version |

**Next steps** ([ADR-0008](adr/0008-model-data-acquisition.md), [ADR-0009](adr/0009-model-data-file-and-error-records.md)):
* real parsers for the system repository, ansible repository, type support and message files;
* the `IPackageRepository` adapter;
* manual topology entry;
* missing-value markers in place of generated values;
* a versioned file schema with integrity hash;
* saved source configurations.

### 3.2 SCG: Scenario Generator ⬜

| Design element | SRS |
|---|---|
| **Scenario input manager**: scope, type, interval, density and data types, recorded with the output | SCG.1, 3, 6 |
| **Synthetic data generator**: seeded, schema-conformant data for the simulation processes | SCG.2, 4 |
| **Scenario output recorder**: output plus scenario name, time and context; handoff to ADM | SCG.5, 7 |

Design: [ADR-0013](adr/0013-simulation-and-synthetic-data.md).

### 3.3 FDM: Field Data Manager ⬜

| Design element | SRS |
|---|---|
| **Field record store**: central storage sized per DP-15 | FDM.1, 6 |
| **Record upload manager**: upload with context, upload-time validation | FDM.2, 5 |
| **Record catalog**: source, time and context per record; list, search and select | FDM.3–4 |

Design: [ADR-0014](adr/0014-field-records.md), [ADR-0020](adr/0020-performance-and-observability.md).

### 3.4 ADM: Analytical Data Manager ⬜

| Design element | SRS |
|---|---|
| **Field record ingestion**: obtain from FDM and validate | ADM.2, 5 |
| **Scenario data ingestion**: obtain from SCG and validate | ADM.3, 6 |
| **Analytical data assembler**: associate each record with its entity or relationship, tag the source and context, and hand off to SMM | ADM.1, 4 |

Design: [ADR-0012](adr/0012-analytical-evaluation-data.md) §1.

### 3.5 SMM: System Model Manager ⬜

The Core System Model has two views ([ADR-0010](adr/0010-system-model-graph-schema.md)):
* the **structural view**, built from Model Setup Data: the SMM.6 nodes, the SMM.7 relationships and the SMM.8 attributes;
* the **derived dependency view**: `DEPENDS_ON` edges with weights, recomputed from the structural view and never edited directly.

Each model is an isolated instance (baseline, working or candidate) in a graph store ([ADR-0011](adr/0011-graph-store-and-model-instances.md)).

The Model Setup Data graph that MDG builds already pre-models parts of SMM.6–7 ([SRS-TRACE §3.3](../requirements/SRS-TRACE.md#33-smm)).

| Design element | SRS |
|---|---|
| **Model construction engine**: check the file, build the model per context, report construction errors, keep the model record | SMM.1–5, 9–10 |
| **Schema manager**: node labels, relationships and queryable attributes per ADR-0010 | SMM.6–8 |
| **Candidate model builder**: a separate model per installation evaluation | SMM.11 |
| **Analytical data binder**: accept, match and bind the data, keep its source, keep the layers separate, report unmatched records | SMM.12–16 |
| **Model access provider**: read façade for DVE over nodes, relationships and bound data | SMM.17–18 |
| **Concurrency manager**: optimistic revisions and per-class operation limits | SMM.19–20 |

### 3.6 DVE: Design Verification Engine (`dve/`) 🔶

**Structure as built.**
* `dve/__init__.py` (`runtime()`) wires the runtime from `dve.ini`.
* `dve/api.py` is the Flask API: sessions, CSRF, data-source connection, selection, Model Setup Data files, production runs.
* The task layer: `services/task_service.py` over `ports/task_runner.py` and `adapters/multiprocessing_task_runner.py`, which spawns one child process per run and keeps a bounded number running at once, plus `adapters/in_memory_task_log.py`.
* `services/data_source_service.py` holds the per-session source connections.
* `adapters/ldap_directory_service.py` is a mock.
* The Operations Panel is a single Flask-served page: `templates/index.html`, `static/app.js`, and `static/graph.js` on vendored AntV G6 ([ADR-0015](adr/0015-operations-panel.md), [UXD](UXD.md)).
* `dsm` (`__main__.py`) starts the server.

#### 3.6.1 Operations and visualization

| Design element | Realized by | SRS | Status |
|---|---|---|---|
| **Session and authentication**: LDAP sign-in, roles, context selection with the effective version marked | `api.py` `/api/login`, `/api/session`, `/api/projects…`; `ldap_directory_service.py` | DVE.1–4 | 🔶 mock directory; roles not enforced (DP-31) |
| **Data source monitor**: status per source with time of last check | `/api/data-sources/connect/<source>`, source tiles | DVE.5 | 🔶 checked at connect only (DP-32) |
| **Model Setup Data workflow**: list, select and add files; start, cancel and monitor productions; show errors | `/api/…/mdg-files`, `/api/mdg/run`, `/api/mdg/tasks/<id>`, `…/cancel` | DVE.6–9 | ✅ |
| **Model workflow and navigation**: build the model; search, filter, zoom, pan, select, show attributes | `static/graph.js` (on the Model Setup Data graph for now) | DVE.10–12 | 🔶 build ⬜; navigation on the Model Setup Data graph |
| **Working Model editor**: explicit, validated, undoable edits | ⬜ ADR-0011, ADR-0015 §2 | DVE.13 | ⬜ |
| **Analytical data workflow**: choose source, select records or enter scenario inputs, track productions, show binding status | ⬜ ADR-0012–0015 | DVE.14–19 | ⬜ |
| **Findings and reports**: classification, finding fields, cause-effect, sort/filter, error and simulation records, reports | ⬜ ADR-0007, ADR-0016, ADR-0018 | DVE.45–51 | ⬜ |
| **Automation interface**: CLI and build-tool requests, shared status, concurrency | REST API ✅, `multiprocessing_task_runner.py` ✅, CLI ⬜ (ADR-0005) | DVE.52–54 | 🔶 |

#### 3.6.2 Structural verification ⬜

Each check is a rule: a YAML record plus a pure-Python `@check` function, kept in a Git-versioned catalog ([ADR-0016](adr/0016-verification-rules.md)). The rules run read-only against a Core System Model or a Working Model, without Analytical Evaluation Data.

| Design element | SRS |
|---|---|
| **Verification runner**: read-only, Core System Model only, dependency/communication/runtime analysis | DVE.20–22 |
| **Topic QoS verifier** (`qos.yaml`) | DVE.23 |
| **Publisher/consumer matcher** (`structural.yaml`) | DVE.24 |
| **Communication consistency verifier** (`communication.yaml`) | DVE.25 |
| **Resource allocation verifier** (`load_balancing`, `cpu_allocation`, `os_settings`, `memory`, `contention.yaml`) | DVE.26–30 |
| **Structural integrity verifier**: cycles, disconnected or unmatched relationships (`structural.yaml`) | DVE.31–32 |
| **Architectural rule verifier** (`architecture.yaml`) | DVE.33 |

#### 3.6.3 Behavioral analysis ⬜

| Design element | SRS |
|---|---|
| **Simulation analysis engine**: flow metrics, inactive element, traffic, propagation over $G_{\text{pre}}/G_{\text{post}}$, top entities ([ADR-0013](adr/0013-simulation-and-synthetic-data.md), [ADR-0017](adr/0017-propagation-and-drift.md)) | DVE.34–39 |
| **Field data analysis engine**: health, usage, errors, flows, latency and loss, pub/sub activity, events, top entities | DVE.40–41, 43–44 |
| **Drift detector**: Core System Model vs. the observed runtime topology ([ADR-0017](adr/0017-propagation-and-drift.md)) | DVE.42 |

#### 3.6.4 Installation suitability evaluation ⬜

| Design element | SRS |
|---|---|
| **Suitability evaluator**: four headings, run on the candidate model (SMM.11) | DVE.55 |
| **Rule scorer**: rule definition, weighted scoring, score class ([ADR-0018](adr/0018-installation-evaluation-and-reports.md)) | DVE.56 |
| **Blocking decision engine**: critical or blocking override; stop decision sent to the pipeline | DVE.57 |
| **Evaluation orchestrator**: one operation ID per unit; per-unit and aggregate machine-readable results ([ADR-0005](adr/0005-api-and-automation-contract.md) §3) | DVE.58 |

---

## 4. Requirements Traceability

Each SRS requirement appears in exactly one row.

| SRS | Design element (§) |
|---|---|
| MDG.1, 20–22 | Validation and assembly (§3.1) |
| MDG.2–4 | Data source configuration (§3.1) |
| MDG.5–9, 18 | Configuration data acquisition (§3.1) |
| MDG.10–12 | Inventory manager (§3.1) |
| MDG.13–15, 19 | Source acquisition (§3.1) |
| MDG.16–17 | Content extraction (§3.1) |
| SCG.1, 3, 6 | Scenario input manager (§3.2) |
| SCG.2, 4 | Synthetic data generator (§3.2) |
| SCG.5, 7 | Scenario output recorder (§3.2) |
| FDM.1, 6 | Field record store (§3.3) |
| FDM.2, 5 | Record upload manager (§3.3) |
| FDM.3–4 | Record catalog (§3.3) |
| ADM.1, 4 | Analytical data assembler (§3.4) |
| ADM.2, 5 | Field record ingestion (§3.4) |
| ADM.3, 6 | Scenario data ingestion (§3.4) |
| SMM.1–5, 9–10 | Model construction engine (§3.5) |
| SMM.6–8 | Schema manager (§3.5) |
| SMM.11 | Candidate model builder (§3.5) |
| SMM.12–16 | Analytical data binder (§3.5) |
| SMM.17–18 | Model access provider (§3.5) |
| SMM.19–20 | Concurrency manager (§3.5) |
| DVE.1–4 | Session and authentication (§3.6.1) |
| DVE.5 | Data source monitor (§3.6.1) |
| DVE.6–9 | Model Setup Data workflow (§3.6.1) |
| DVE.10–12 | Model workflow and navigation (§3.6.1) |
| DVE.13 | Working Model editor (§3.6.1) |
| DVE.14–19 | Analytical data workflow (§3.6.1) |
| DVE.20–22 | Verification runner (§3.6.2) |
| DVE.23 | Topic QoS verifier (§3.6.2) |
| DVE.24 | Publisher/consumer matcher (§3.6.2) |
| DVE.25 | Communication consistency verifier (§3.6.2) |
| DVE.26–30 | Resource allocation verifier (§3.6.2) |
| DVE.31–32 | Structural integrity verifier (§3.6.2) |
| DVE.33 | Architectural rule verifier (§3.6.2) |
| DVE.34–39 | Simulation analysis engine (§3.6.3) |
| DVE.40–41, 43–44 | Field data analysis engine (§3.6.3) |
| DVE.42 | Drift detector (§3.6.3) |
| DVE.45–51 | Findings and reports (§3.6.1) |
| DVE.52–54 | Automation interface (§3.6.1) |
| DVE.55 | Suitability evaluator (§3.6.4) |
| DVE.56 | Rule scorer (§3.6.4) |
| DVE.57 | Blocking decision engine (§3.6.4) |
| DVE.58 | Evaluation orchestrator (§3.6.4) |
