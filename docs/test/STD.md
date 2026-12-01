# Software Test Description (STD): Digital System Model (DSM)

This document specifies the qualification test cases that show the CSCI meets the [SRS](../requirements/SRS.md):

* Each test case exercises one design element of the [SDD §3](../design/SDD.md#3-detailed-design), or one part of it.
* Each test case states its procedure and expected result.
* Each test case lists the automated tests that already cover it.

Where an acceptance threshold depends on a design point still open, the test case checks only the behavior that can be verified mechanically and names the deferring design point ([ADR Roadmap §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)). It does not invent the threshold.

A Turkish translation with the same test case and requirement IDs is in [STD.tr.md](STD.tr.md). This document is normative.

**Conventions:**
* Test case IDs are `TC-<component>-NN`. They are stable, and a new test case takes the next free number.
* **Automated by** names the pytest modules that already cover the test case. The paths are relative to `mdg/tests/` or `dve/tests/`, as their prefix says. ⬜ means no automated coverage yet.
* The test strategy, fakes and quality gates are in [ADR-0021](../design/adr/0021-test-strategy-and-quality-gates.md).

**Table 1. Test case distribution**

| Component | Test cases | Automated (at least partly) |
|---|---|---|
| MDG | 6 | 6 |
| SCG | 3 | 0 |
| FDM | 3 | 0 |
| ADM | 3 | 0 |
| SMM | 8 | 0 |
| DVE | 19 | 3 |
| **Total** | **42** | **9** |

---

## 1. MDG: Model Data Generator

**TC-MDG-01: Data source configuration** (MDG.2–4)
1. Define and save a configuration for each of the four source types (CMDB, source code repository, package repository, network topology): type, name, access method, address, credentials.
2. Reload: each configuration is retrieved and can be edited. No credential appears in a Model Setup Data file or an error record.
3. Network topology: acquire automatically from the configured source, then by manual entry.

*Expected:* all four source types persist; both topology methods work.
*Automated by:* `mdg/test_config.py`, `dve/services/test_data_source_service.py`, `dve/test_api.py` (connect, refused credentials). Gaps: saving across sessions, package repository, manual topology.

**TC-MDG-02: Configuration data acquisition** (MDG.5–9, 18)
1. Acquire the projects, the platforms of one project, and the versions of one platform. The effective version is marked.
2. Inject, one at a time: missing data, an access error, a format incompatibility. Each marks the acquisition with an error status.

*Expected:* context data is retrieved with the effective version marked, and each fault yields an error status.
*Automated by:* `mdg/services/test_acquire_project_context.py`, `mdg/adapters/test_mysql_config_management_repository.py`, `dve/test_api.py` (projects, platforms, versions). Gap: format incompatibility as a separate case.

**TC-MDG-03: Inventory and candidate versions** (MDG.10–12)
1. Record the Software Unit Version Inventory of a context.
2. List the available versions of a unit from the Package Repository, and choose one as the candidate.
3. Apply the candidate. The candidate replaces or adds only its own unit, and every other unit keeps its version.

*Expected:* the inventory is correct, and candidates are applied without disturbing other units.
*Automated by:* `mdg/domain/test_inventory.py`, `mdg/services/test_build_software_unit_inventory.py`, `dve/test_api.py` (units, unit versions, candidates). Gap: versions currently come from source code repository tags.

**TC-MDG-04: Source acquisition** (MDG.13–15, 19)
1. Acquire the source code, installation scripts and configuration files of the inventory units. Name, path, package/version and timestamp are recorded per file.
2. Remove a mandatory file: the acquisition reports "missing data".
3. Inject, one at a time: an access, an authorization and an integrity error. Each is reported and recorded.

*Expected:* files are acquired with their metadata, and each fault is reported.
*Automated by:* `mdg/services/test_acquire_source_code.py`, `mdg/adapters/test_git_source_code_repository.py`, `mdg/adapters/test_mandatory_files.py`, `mdg/adapters/test_gmake_build_runner.py`.

**TC-MDG-05: Validation and assembly** (MDG.1, 20–22)
1. Submit source data that has every mandatory field: the check passes.
2. Remove a mandatory field: an error record is written with status, reason, source name and type, context (including the system version) and time.
3. Save the file. It contains the context, the inventory with candidates marked, the file records, the extracted content and the error records. Data that failed a check can be identified through its error record.

*Expected:* one complete, traceable Model Setup Data file per run.
*Automated by:* `mdg/services/test_check_mandatory_fields.py`, `mdg/services/test_produce_model_setup_data.py`, `mdg/domain/test_model_setup_data.py`, `mdg/adapters/test_filesystem_model_setup_data_store.py`, `mdg/test_mdg.py`. Gap: the system version in error records.

**TC-MDG-06: Content extraction** (MDG.16–17)
1. Run a production over a seed that declares every item of MDG.16:
   * entities and relationships;
   * core allocation, OS settings and runtime configuration;
   * the four QoS parameters, including Lifespan;
   * topic content definitions;
   * unit capacities.
2. Each item appears in the file.
3. Remove one item from the seed: it is marked missing, and no generated value takes its place.

*Expected:* the content is complete, and missing items are marked.
*Automated by:* `mdg/domain/test_model_setup_data_graph.py` and `mdg/adapters/test_{system_repo,ansible_repo,source_code,type_support,message_file}_parser.py`, which cover entities, relationships, QoS without Lifespan, and bandwidth. Gaps are listed in [SRS-TRACE §2](../requirements/SRS-TRACE.md#2-model-setup-data-content-needed-downstream).

---

## 2. SCG: Scenario Generator

**TC-SCG-01: Scenario inputs** (SCG.1, 3, 6): enter the scope, type, interval, density and data types, with no field records present. The inputs are recorded traceably with the output. *Automated by:* ⬜

**TC-SCG-02: Synthetic data generation** (SCG.2, 4): produce data from TC-SCG-01. The data conforms to the topic and message schema, field naming and value ranges of the Model Setup Data (MDG.16.5), and a simulation process can use it ([DP-11](../design/ADR-ROADMAP.md#61-deferred-design-points--adr)). *Automated by:* ⬜

**TC-SCG-03: Output recording and handoff** (SCG.5, 7): the output carries the scenario name, production time and context, and ADM can retrieve it. *Automated by:* ⬜

---

## 3. FDM: Field Data Manager

**TC-FDM-01: Upload** (FDM.2, 5): upload a valid record with its context, and it is accepted. Then upload three records, each with a single fault: incompatible format, integrity error, missing field. Each is rejected and reported. *Automated by:* ⬜

**TC-FDM-02: Catalog** (FDM.3–4): every record carries its source, upload time and context. Records can be listed, searched and selected by each of the five criteria. *Automated by:* ⬜

**TC-FDM-03: Store and capacity** (FDM.1, 6): records from several platforms are held in one store. The store's disk capacity meets the sizing of DP-15 ([ADR-0020](../design/adr/0020-performance-and-observability.md)). *Automated by:* ⬜

---

## 4. ADM: Analytical Data Manager

**TC-ADM-01: Field record ingestion** (ADM.2, 5): obtain records from FDM. Inject an incompatible-format record and an unreadable record: both are reported, and ingestion continues. *Automated by:* ⬜

**TC-ADM-02: Synthetic data ingestion** (ADM.3, 6): obtain data from SCG. Inject an incompatible format, unreadable data and a missing field: each is reported. *Automated by:* ⬜

**TC-ADM-03: Assembly and handoff** (ADM.1, 4)
1. Produce Analytical Evaluation Data from field records and, separately, from synthetic data.
2. Each record is associated with its entity or relationship and tagged with its source type and context.
3. The two sources never mix in one data set, and SMM receives both.

The format is set by DP-12 / ADR-0012 §1. *Automated by:* ⬜

---

## 5. SMM: System Model Manager

**TC-SMM-01: Model construction** (SMM.1–5, 9–10)
1. Submit a valid file from TC-MDG-05. The checks run first, then the model is built for its context.
2. Submit a file with a missing entity, then one with an invalid relationship: each is reported.
3. The model record holds the file, creation time, context and status (`building` → `ready` or `failed`).

*Automated by:* ⬜

**TC-SMM-02: Schema** (SMM.6–8): all 13 node types, all 8 relationship types and the 5 attribute groups can be represented and queried. *Automated by:* ⬜

**TC-SMM-03: Model access** (SMM.17–18): DVE reads the nodes, the relationships and the bound data through INT-IF-05, and cannot write through it. *Automated by:* ⬜

**TC-SMM-04: Concurrency** (SMM.19–20)
1. Two sessions read and write the same model at the same time; integrity and query consistency hold.
2. A pipeline operation and a user analysis run at the same time without interfering.

The load target is set by DP-16 / ADR-0006. *Automated by:* ⬜

**TC-SMM-05: Candidate model** (SMM.11): each installation evaluation gets its own model, made of the candidate plus the other units. Two concurrent evaluations stay isolated. *Automated by:* ⬜

**TC-SMM-06: Analytical data input** (SMM.12): data from TC-ADM-03 is accepted. *Automated by:* ⬜

**TC-SMM-07: Matching and binding** (SMM.13–15)
1. Bind the data to the model of TC-SMM-01, with its context.
2. Records match their nodes and relationships, and the data source is preserved.
3. The model's own nodes and relationships are unchanged afterwards.

*Automated by:* ⬜

**TC-SMM-08: Unmatched records** (SMM.16): include a record with no matching node, and leave one node with no record. Both are reported. *Automated by:* ⬜

---

## 6. DVE: Design Verification Engine

### 6.1 Operations and visualization

**TC-DVE-01: Session and authentication** (DVE.1–4)
1. Sign in with valid LDAP credentials: access is granted within the user's role. Sign in with invalid credentials: access is denied.
2. Try an action that the role does not authorize: it is refused (DP-31).
3. Select a context: the effective version is distinctly displayed.

*Automated by:* `dve/test_api.py` (login, session, CSRF, guards), `dve/adapters/test_ldap_directory_service.py`. Gap: role enforcement.

**TC-DVE-02: Data sources and Model Setup Data workflow** (DVE.5–9)
1. Each source shows its accessibility status and the time of its last check. Make a source unreachable: within the refresh interval (DP-32), the status changes.
2. List the files of the context and select one. Add an external file of the context: it is accepted. Add one for another context: it is refused.
3. Start a production, with and without candidates. Watch it through in progress → successful, and through a failure that you inject. Cancel one run: it ends "cancelled".
4. Inject a missing-data, access, authorization, format and integrity error. Each is displayed with its error record.

*Automated by:* `dve/test_api.py` (connect, files, upload, run, task state, cancel), `dve/services/test_task_service.py`, `dve/adapters/test_multiprocessing_task_runner.py`, `dve/adapters/test_in_memory_task_log.py`, `dve/domain/test_task_status.py`. Gap: last-check time and refresh.

**TC-DVE-03: Analytical data workflow** (DVE.14–19): choose field records and select records, then choose synthetic data and enter scenario inputs. Start and track both productions, and their errors are visible. The context and matching status of the bound data are shown. *Automated by:* ⬜

**TC-DVE-04: Working Model** (DVE.13): derive a Working Model. Add a node, remove a relationship and change an attribute: the Core System Model is unchanged. An edit that would break integrity is refused. Verification runs on the Working Model. *Automated by:* ⬜

**TC-DVE-05: Model build and navigation** (DVE.10–12)
1. Build a model from the selected file, and the result shows as successful or failed.
2. Search for an entity and filter by each of type, project, platform, version and unit.
3. Zoom, pan, select, and show attributes.

*Automated by:* ⬜ (manual check of `graph.js` on the Model Setup Data graph)

**TC-DVE-06: Findings and reports** (DVE.45–51)
1. Each finding is classified (DP-08) and carries the seven fields of DVE.46.
2. Cause-and-effect links are shown. Sort and filter work on every listed dimension.
3. An interrupted operation records its cause, stage and time. A simulation records its scenario metadata.
4. The summary and detailed reports contain the twelve DVE.51 fields. The report format is set by DP-13.

*Automated by:* ⬜

**TC-DVE-07: Automation interface** (DVE.52–54): submit a request from the CLI and one from a build tool. Both clients see the status, and an interactive user sees it too. Two concurrent requests do not interfere. *Automated by:* `dve/test_api.py` (REST task routes), `dve/adapters/test_multiprocessing_task_runner.py` (concurrent runs). Gap: no CLI yet.

### 6.2 Structural verification

The rule families come from ADR-0016. Until a family is `approved`, a test checks the detection mechanics against the configured rules, not the thresholds.

**TC-DVE-08: Verification runner and structural integrity** (DVE.20–22, 31–32): run on a model and check that it is unchanged afterwards and that no Analytical Evaluation Data was needed. Dependencies, communication and runtime relationships are analyzed. Inject a cycle and a disconnected, a missing, an invalid and an unmatched relationship: each is detected. *Automated by:* ⬜

**TC-DVE-09: Topic QoS** (DVE.23, DP-01): one non-conformant value for each of Durability, Reliability, Lifespan and Transport Priority. Each is flagged. *Automated by:* ⬜

**TC-DVE-10: Publisher/consumer matching** (DVE.24): a topic with no publisher, a topic with no consumer, and same-named topics with different content definitions. Each is detected. *Automated by:* ⬜

**TC-DVE-11: Communication consistency** (DVE.25, DP-02): a consistent external communication passes. With one attribute made inconsistent, it is flagged. *Automated by:* ⬜

**TC-DVE-12: Resource allocation** (DVE.26–30; DP-03–06, DP-33)
1. Check load balancing.
2. Cause, each separately, and check that it is detected: core overflow, conflicting cores, a high-performance unit without dedicated cores, an OS-settings mismatch, a memory misallocation, and a contention between core, OS and runtime settings.

*Automated by:* ⬜

**TC-DVE-13: Architectural rules** (DVE.33, DP-07): a model containing a known violating pattern. The violation is detected. *Automated by:* ⬜

### 6.3 Behavioral analysis

**TC-DVE-14: Simulation analysis** (DVE.34–39), using synthetic data:
1. Check flow metrics.
2. Deactivate an element and check the effect.
3. Raise the density and change the publish behavior, and check the effects.
4. Inject a fault, load, interruption and bandwidth narrowing. For each, the affected elements and the propagation path are found.
5. Top entities are shown as indicators.

*Automated by:* ⬜

**TC-DVE-15: Field analysis** (DVE.40–41, 43–44), using field data: each of the six DVE.41 topics, then events, then the top-entity indicators. *Automated by:* ⬜

**TC-DVE-16: Drift** (DVE.42): build three cases against the Core System Model: an entity not observed at runtime, an entity observed but not modeled, and an entity whose attributes differ. Each is detected. *Automated by:* ⬜

### 6.4 Installation suitability evaluation

**TC-DVE-17: Suitability evaluation and scoring** (DVE.55–56, DP-14): a candidate is evaluated on its own model (SMM.11) under the four headings. Each rule result carries its ID, heading, severity, weight, acceptance criterion and blocking status, and a score and score class are produced. *Automated by:* ⬜

**TC-DVE-18: Blocking decision** (DVE.57)
1. A critical finding forces "non-conforming", even with a high score.
2. A blocking-rule violation does the same.
3. The stop decision reaches the automation client.

*Automated by:* ⬜

**TC-DVE-19: Multi-unit evaluation** (DVE.58, DP-23): three units under independent operation IDs. Each gets its own score, class, blocking findings and decision, an aggregate result is produced, and all of it is machine-readable. *Automated by:* ⬜

---

## 7. Requirements Traceability

Every SRS requirement is covered by at least one test case.

| Test case | SDD element (§) | SRS |
|---|---|---|
| TC-MDG-01 | Data source configuration (3.1) | MDG.2–4 |
| TC-MDG-02 | Configuration data acquisition (3.1) | MDG.5–9, 18 |
| TC-MDG-03 | Inventory manager (3.1) | MDG.10–12 |
| TC-MDG-04 | Source acquisition (3.1) | MDG.13–15, 19 |
| TC-MDG-05 | Validation and assembly (3.1) | MDG.1, 20–22 |
| TC-MDG-06 | Content extraction (3.1) | MDG.16–17 |
| TC-SCG-01 | Scenario input manager (3.2) | SCG.1, 3, 6 |
| TC-SCG-02 | Synthetic data generator (3.2) | SCG.2, 4 |
| TC-SCG-03 | Scenario output recorder (3.2) | SCG.5, 7 |
| TC-FDM-01 | Record upload manager (3.3) | FDM.2, 5 |
| TC-FDM-02 | Record catalog (3.3) | FDM.3–4 |
| TC-FDM-03 | Field record store (3.3) | FDM.1, 6 |
| TC-ADM-01 | Field record ingestion (3.4) | ADM.2, 5 |
| TC-ADM-02 | Scenario data ingestion (3.4) | ADM.3, 6 |
| TC-ADM-03 | Analytical data assembler (3.4) | ADM.1, 4 |
| TC-SMM-01 | Model construction engine (3.5) | SMM.1–5, 9–10 |
| TC-SMM-02 | Schema manager (3.5) | SMM.6–8 |
| TC-SMM-03 | Model access provider (3.5) | SMM.17–18 |
| TC-SMM-04 | Concurrency manager (3.5) | SMM.19–20 |
| TC-SMM-05 | Candidate model builder (3.5) | SMM.11 |
| TC-SMM-06 | Analytical data binder (3.5) | SMM.12 |
| TC-SMM-07 | Analytical data binder (3.5) | SMM.13–15 |
| TC-SMM-08 | Analytical data binder (3.5) | SMM.16 |
| TC-DVE-01 | Session and authentication (3.6.1) | DVE.1–4 |
| TC-DVE-02 | Data source monitor; Model Setup Data workflow (3.6.1) | DVE.5–9 |
| TC-DVE-03 | Analytical data workflow (3.6.1) | DVE.14–19 |
| TC-DVE-04 | Working Model editor (3.6.1) | DVE.13 |
| TC-DVE-05 | Model workflow and navigation (3.6.1) | DVE.10–12 |
| TC-DVE-06 | Findings and reports (3.6.1) | DVE.45–51 |
| TC-DVE-07 | Automation interface (3.6.1) | DVE.52–54 |
| TC-DVE-08 | Verification runner; structural integrity verifier (3.6.2) | DVE.20–22, 31–32 |
| TC-DVE-09 | Topic QoS verifier (3.6.2) | DVE.23 |
| TC-DVE-10 | Publisher/consumer matcher (3.6.2) | DVE.24 |
| TC-DVE-11 | Communication consistency verifier (3.6.2) | DVE.25 |
| TC-DVE-12 | Resource allocation verifier (3.6.2) | DVE.26–30 |
| TC-DVE-13 | Architectural rule verifier (3.6.2) | DVE.33 |
| TC-DVE-14 | Simulation analysis engine (3.6.3) | DVE.34–39 |
| TC-DVE-15 | Field data analysis engine (3.6.3) | DVE.40–41, 43–44 |
| TC-DVE-16 | Drift detector (3.6.3) | DVE.42 |
| TC-DVE-17 | Suitability evaluator; rule scorer (3.6.4) | DVE.55–56 |
| TC-DVE-18 | Blocking decision engine (3.6.4) | DVE.57 |
| TC-DVE-19 | Evaluation orchestrator (3.6.4) | DVE.58 |

These test cases carry acceptance criteria that wait on an open design point:
* TC-SCG-02 (DP-11);
* TC-FDM-03 (DP-15);
* TC-ADM-03 (DP-12);
* TC-SMM-04 (DP-16);
* TC-DVE-01 (DP-31) and TC-DVE-02 (DP-32);
* TC-DVE-06 (DP-08, DP-13);
* TC-DVE-09, 11–13 (DP-01–07, DP-33);
* TC-DVE-17 (DP-14) and TC-DVE-19 (DP-23).
