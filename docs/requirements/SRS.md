# Software Requirements Specification (SRS): Digital System Model (DSM)

## 1. Introduction

### 1.1 Purpose

The Digital System Model (DSM) is a static, architectural digital twin of a software-intensive system. It models the system's structure and relationships as a node-relationship graph, without running the system's applications:

* **Nodes** are system entities: software units, middleware and communication services, processor and console units, network components, topics and messages.
* **Relationships** are the dependency, deployment, publishing and consuming links between them.

Behavioral analysis does not run the components either. It overlays Analytical Evaluation Data, derived from field records or from the Scenario Generator, onto the model.

The DSM's primary purpose is **architectural verification at design time**. It statically audits:

* structural and circular dependencies;
* publisher/consumer matches;
* topic quality-of-service (QoS) conformance;
* hardware capacity conformance (CPU cores, RAM, network bandwidth);
* design patterns that violate architectural rules;
* architectural drift between the designed architecture and the runtime structure observed in field data.

The DSM also supports **hypothetical scenarios**. On a Working Model the user adds or removes nodes and relationships, or changes attributes, without breaking structural integrity. The DSM then evaluates analytically how an inactive entity, rising message density or narrowing bandwidth propagates to dependent entities.

Finally, the DSM **evaluates candidate software units for installation** within a production deployment pipeline, before they reach the target environment.

### 1.2 Components

**Table 1. Components and requirement counts**

| § | Component | ID | Role | Requirements |
|---|---|---|---|---|
| 4 | Model Data Generator | MDG | Acquires source data and produces the Model Setup Data file | 22 |
| 5 | Scenario Generator | SCG | Produces synthetic data from user-defined scenarios | 7 |
| 6 | Field Data Manager | FDM | Stores and serves System Field Records | 6 |
| 7 | Analytical Data Manager | ADM | Produces Analytical Evaluation Data from field or synthetic data | 6 |
| 8 | System Model Manager | SMM | Builds the Core System Model and binds Analytical Evaluation Data to it | 20 |
| 9 | Design Verification Engine | DVE | User and automation interface; verification, analysis and evaluation | 58 |
| | **Total** | | | **119** |

Data flows as follows:

```
MDG ──Model Setup Data──▶ SMM ◀──Analytical Evaluation Data── ADM ◀── FDM (System Field Records)
                           │                                     ◀── SCG (synthetic data)
                           ▼
                          DVE  (drives MDG, SCG, FDM, ADM and SMM; reads the Core System Model)
```

---

## 2. Conventions

1. **Requirement IDs.** Each requirement carries an explicit ID `<component>.<n>`, e.g. `MDG.4`. Item *m* of an enumerated requirement is cited `<component>.<n>.<m>`, e.g. `SMM.6.13`. Ranges are written `DVE.23–33`. Code and documents cite requirements as `SRS MDG.4`.
2. **Stable numbering.** Requirement numbers are never reused or shifted. A new requirement takes the next free number in its component, and a new item is appended to its list. A withdrawn requirement keeps its number and is marked *Deleted*. Section placement may change; IDs do not.
3. **Normative words.** "Shall" marks a requirement. "At least" means that the listed items are mandatory and the design may add more.
4. **Deferred details.** `[TBD: DP-nn]` marks a detail to be settled during critical design. It is tracked as design point DP-nn in the [ADR Roadmap §6.1](../design/ADR-ROADMAP.md#61-deferred-design-points--adr).
5. **Context.** "Context" means the selected project, platform and system version (§3).
6. **Traceability.** [SRS-TRACE.md](SRS-TRACE.md) maps these IDs to earlier SRS baselines, to the design and test documents, and to the code.
7. **Translation.** [SRS.tr.md](SRS.tr.md) is the Turkish translation, with the same IDs. This document is normative.

---

## 3. Definitions

| Term | Definition |
|---|---|
| Analytical Evaluation Data | Data produced by ADM from System Field Records or from synthetic data, matched to the nodes and relationships of a Core System Model, and used for behavioral analysis. |
| Automation client | A non-interactive client, such as a build automation tool (e.g. Jenkins) or the CLI, that submits operations and reads their status and results. |
| Candidate version | A version of a software unit that is being evaluated for installation into the target environment and is not yet part of the selected system version. |
| Context | The project, platform and system version that an operation, data set or model belongs to. |
| Core System Model | The node-relationship model of one context that SMM builds from a Model Setup Data file. DVE operations do not alter it. |
| Effective system version | The system version that the configuration management database marks as currently in effect for a project and platform. |
| Evaluation profile | The set of control rules (DVE.56), with their weights and blocking statuses, applied in an installation suitability evaluation. |
| Finding | One detected result of a verification, analysis or evaluation operation, described by the fields in DVE.46. |
| Model Setup Data (file) | The validated source data of one context that MDG produces and SMM consumes, saved as one file. |
| Operation | One execution of a production, model construction, verification, analysis, simulation or evaluation. It has its own operation identifier. |
| Production deployment pipeline | The automated process that builds and installs software units into the target environment and calls DVE through an automation client. |
| Software Unit Version Inventory | The list of software units, with their versions, that run in the system for one context, including any candidate versions. |
| Synthetic data | Data that SCG generates from scenario inputs in place of field records. |
| System Field Records | Telemetry and system data records collected from installed platforms and stored by FDM. |
| Traceable | Recorded together with its source, its production or upload time, the user or operation that produced it, and its context. |
| Working Model | A modifiable copy of a Core System Model, used for hypothetical structural changes (DVE.13). |

---

## 4. Model Data Generator (MDG)

MDG acquires the data the Digital System Model is built from, checks it, and saves it as a Model Setup Data file for SMM. It runs as a library that DVE calls (DVE.2).

### 4.1 Data sources

**MDG.1** MDG shall produce the Model Setup Data in a traceable and verifiable manner and shall make it available to model construction (SMM).

**MDG.2** MDG shall access at least the following external data sources for Model Setup Data production, and shall keep the data obtained from them traceable:
1. System configuration management database,
2. Source code repository of the system's software units and installation scripts,
3. System Software Units Package Repository,
4. System Network Topology Data Source.

**MDG.3** MDG shall obtain the system network topology data by one of the following methods:
1. Automatically from an external data source (file, database, etc.) [TBD: DP-09],
2. From network topology parameters that the user enters manually.

**MDG.4** MDG shall manage the source type, source name, access method, connection address and connection credentials of each data source as configuration that the user can define and save. Credentials shall not be written into Model Setup Data files or error records.

### 4.2 Project context and inventory

**MDG.5** MDG shall carry out every data acquisition for one context (project, platform and system version).

**MDG.6** MDG shall obtain the current projects from the configuration management database.

**MDG.7** MDG shall obtain the platforms of the selected project from the configuration management database.

**MDG.8** MDG shall obtain the system versions of the selected project and platform from the configuration management database.

**MDG.9** MDG shall mark the effective system version among the system versions obtained.

**MDG.10** MDG shall record, as the Software Unit Version Inventory, the name and version of each software unit that runs in the selected context.

**MDG.11** MDG shall obtain from the System Software Units Package Repository the available versions of a software unit, from which the user selects candidate versions.

**MDG.12** MDG shall update and record the Software Unit Version Inventory with the selected candidate versions. Every other software unit stays at the version defined in the selected system version.

### 4.3 Source acquisition

**MDG.13** MDG shall acquire, from the source code repository, the source code, installation scripts and configuration files of the software units in the Software Unit Version Inventory.

**MDG.14** MDG shall record the file name, file path, package/version and update timestamp of each file acquired from the source code repository.

**MDG.15** MDG shall mark the acquisition with the "missing data" status when a file that is mandatory to acquire from the source code repository is missing [TBD: DP-10].

### 4.4 Content extraction

**MDG.16** MDG shall extract from the acquired data at least:
1. The system entities that SMM represents as nodes (SMM.6),
2. The relationships that SMM represents (SMM.7),
3. The processor core allocation, operating system settings and runtime environment configurations (SMM.8),
4. The Durability, Reliability, Lifespan and Transport Priority QoS parameters of each topic,
5. The content definition (data schema, field names and value ranges) of each topic and message,
6. The core count, memory size and network bandwidth of each Operator Console and Processor Unit.

**MDG.17** MDG shall mark each item of MDG.16 that cannot be obtained from a data source as missing, and shall not substitute a generated value for it.

### 4.5 Validation and errors

**MDG.18** MDG shall mark the acquisition with an error status when it detects missing data, an access error or a format incompatibility in the data obtained from the configuration management database.

**MDG.19** MDG shall report and record any access, authorization or integrity error in the files obtained from the source code repository.

**MDG.20** MDG shall check that the mandatory fields are present in all source data, whether acquired or entered manually.

**MDG.21** MDG shall record, for each failure detected by MDG.15 and MDG.18–20, the status (missing data or error), the reason, the source name, the source type, the context and the time.

### 4.6 Output

**MDG.22** MDG shall save the result of each acquisition as a Model Setup Data file that contains at least:
1. The context,
2. The Software Unit Version Inventory, with candidate versions marked,
3. The file records (MDG.14),
4. The extracted content (MDG.16),
5. The error records (MDG.21), through which data that failed a check can be identified.

---

## 5. Scenario Generator (SCG)

SCG produces synthetic data from user-defined scenarios, so that behavioral analysis can run without field records.

**SCG.1** SCG shall produce synthetic data from scenario inputs that the user determines, without requiring System Field Records.

**SCG.2** SCG shall be the data source of all system-wide simulation processes and shall produce the synthetic data they use [TBD: DP-11].

**SCG.3** SCG shall let the user determine, for each scenario, at least the scope, the type, the time interval, the data density and the data types to be produced.

**SCG.4** SCG shall produce synthetic data that conforms to the topic and message data schema, field naming and value ranges of the software units (MDG.16.5).

**SCG.5** SCG shall record the synthetic data it produces together with the scenario name, the production time and the context.

**SCG.6** SCG shall record, traceably, the user inputs used to produce the synthetic data.

**SCG.7** SCG shall make the synthetic data available to ADM.

---

## 6. Field Data Manager (FDM)

FDM stores, as System Field Records, the telemetry and system data records that the system's data recording mechanism collects on installed platforms.

**FDM.1** FDM shall store and manage System Field Records centrally.

**FDM.2** FDM shall let the user upload telemetry and system data records obtained from the field, and shall associate each upload with its context.

**FDM.3** FDM shall record each uploaded System Field Record traceably, with its record source, upload time and context.

**FDM.4** FDM shall let the user list, search and select System Field Records by at least project, platform, system version, record source and upload time.

**FDM.5** FDM shall report and record any format incompatibility, integrity error or missing field detected during upload.

**FDM.6** FDM shall run on storage hardware whose disk capacity is set during critical design [TBD: DP-15].

---

## 7. Analytical Data Manager (ADM)

ADM turns System Field Records or synthetic data into Analytical Evaluation Data that SMM can bind to a Core System Model.

**ADM.1** ADM shall prepare Analytical Evaluation Data in a traceable and verifiable manner and shall make it available to SMM.

**ADM.2** ADM shall obtain System Field Records from FDM.

**ADM.3** ADM shall obtain synthetic data from SCG.

**ADM.4** ADM shall produce Analytical Evaluation Data [TBD: DP-12] from System Field Records or from synthetic data. It shall associate each record with the system entity or relationship it describes, and tag the data with its data source type and its context.

**ADM.5** ADM shall report and record any format incompatibility or unreadable data detected in System Field Records.

**ADM.6** ADM shall report and record any format incompatibility, unreadable data or missing field detected in synthetic data.

---

## 8. System Model Manager (SMM)

SMM builds the Core System Model from a Model Setup Data file, binds Analytical Evaluation Data to it, and gives DVE access to both.

### 8.1 Model construction

**SMM.1** SMM shall build, from the Model Setup Data, a node-relationship representation of the system's structure and relationships that is usable for static analysis, verification and simulation.

**SMM.2** SMM shall accept, as input, the Model Setup Data files that MDG produces.

**SMM.3** SMM shall check the format, schema, integrity and mandatory fields of a Model Setup Data file before building a Core System Model from it.

**SMM.4** SMM shall convert Model Setup Data that passes the checks into a node-relationship Core System Model.

**SMM.5** SMM shall associate each Core System Model with its context.

**SMM.6** SMM shall represent at least the following system entities as nodes:
1. System,
2. Software Segment,
3. Computer Software Configuration Item (CSCI),
4. Computer Software Component (CSC),
5. Computer Software Unit (CSU),
6. Role,
7. Topic,
8. Message,
9. Operator Console and Processor Units,
10. Network components,
11. Middleware Services,
12. Services of Communication Technologies,
13. Library.

**SMM.7** SMM shall represent at least the following relationship types:
1. Running on an Operator Console or Processor Unit,
2. Using a Middleware or Communication Service,
3. Publishing data,
4. Consuming data,
5. Depending on a library or software unit,
6. Assignment of a software unit to a role,
7. Containment in the system hierarchy (System › Software Segment › CSCI › CSC › CSU),
8. Connection of an Operator Console or Processor Unit to a network component.

**SMM.8** SMM shall represent at least the following as queryable attributes:
1. The processor core allocation of each software unit,
2. The operating system settings of each Operator Console and Processor Unit,
3. The runtime environment configuration (JVM, etc.) of each software unit,
4. The QoS parameters of each topic (MDG.16.4),
5. The core count, memory size and network bandwidth of each Operator Console and Processor Unit.

**SMM.9** SMM shall report and record any missing entity or invalid relationship detected while building a Core System Model.

**SMM.10** SMM shall record, for each Core System Model, the Model Setup Data file used, the creation time, the context and the model status ("building", "ready" or "failed").

**SMM.11** SMM shall build a separate Core System Model for each installation suitability evaluation. It uses the candidate versions under evaluation together with the other software units of the target system version.

### 8.2 Analytical data binding

**SMM.12** SMM shall accept, as input, the Analytical Evaluation Data that ADM produces.

**SMM.13** SMM shall associate the Analytical Evaluation Data with its context and with a Core System Model. It shall match the record, telemetry and synthetic data to the corresponding nodes and relationships and bind it to them.

**SMM.14** SMM shall preserve whether the Analytical Evaluation Data was produced from System Field Records or from synthetic data.

**SMM.15** SMM shall bind Analytical Evaluation Data without altering the nodes and relationships of the Core System Model, and shall keep the two separable.

**SMM.16** SMM shall report and record the records of the Analytical Evaluation Data that match no node or relationship, and the nodes and relationships that no record matches.

### 8.3 Access and concurrency

**SMM.17** SMM shall make each Core System Model available to DVE.

**SMM.18** SMM shall let DVE access the nodes, the relationships and the Analytical Evaluation Data bound to them.

**SMM.19** SMM shall keep model integrity and query consistency when multiple user sessions read and write the same Core System Model concurrently.

**SMM.20** SMM shall run production deployment pipeline operations, and the analysis and simulation operations of multiple users [TBD: DP-16], concurrently and independently of one another.

---

## 9. Design Verification Engine (DVE)

DVE is the interface through which users and automation clients drive the other components. It also runs the verification, analysis and evaluation operations on the model.

### 9.1 Access and context

**DVE.1** DVE shall let the user interact with the DSM components to perform design verification, static analysis and evaluation operations, and shall present the results of those operations.

**DVE.2** DVE shall interact with MDG, SCG, FDM, ADM and SMM.

**DVE.3** DVE shall authenticate users by username and password against a defined LDAP directory service. It shall admit only authenticated users, each limited to the actions their role authorizes [TBD: DP-31].

**DVE.4** DVE shall let the user select the project, platform and system version to work on, and shall distinctly display the effective system version of the selected project and platform.

**DVE.5** DVE shall display the accessibility status of each data source in use, with the time of its last check, refreshed at an interval [TBD: DP-32].

### 9.2 Model Setup Data operations

**DVE.6** DVE shall list the Model Setup Data files of the selected context and let the user select the file to use.

**DVE.7** DVE shall let the user add a Model Setup Data file produced elsewhere to the selected context, after checking that the file is a Model Setup Data file of that context.

**DVE.8** DVE shall let the user start a Model Setup Data production, optionally with candidate versions (MDG.12), and cancel it. It shall show the production's status as "in progress", "successful", "failed" or "cancelled".

**DVE.9** DVE shall display the missing data, access, authorization, format and integrity errors detected during Model Setup Data production, with their error records (MDG.21).

### 9.3 Model operations

**DVE.10** DVE shall let the user start building a Core System Model from the selected Model Setup Data file, and shall show the result as "successful" or "failed".

**DVE.11** DVE shall let the user search the node-relationship structure for a system entity or relationship, and filter the results by type, project, platform, system version or software unit.

**DVE.12** DVE shall let the user zoom in, zoom out and pan the node-relationship structure, select nodes and relationships, and display their attributes.

**DVE.13** DVE shall let the user make structural changes on a Working Model derived from a Core System Model without breaking its structural integrity: at least adding and removing nodes, adding and removing relationships, and updating node and relationship attributes. It shall run design verification and analysis operations on the changed Working Model.

### 9.4 Analytical data operations

**DVE.14** DVE shall let the user choose the data source of the Analytical Evaluation Data as one of:
1. System Field Records,
2. Synthetic data from SCG.

**DVE.15** DVE shall let the user select the System Field Records to use when the source is System Field Records.

**DVE.16** DVE shall let the user enter the scenario inputs of SCG.3 when the source is synthetic data.

**DVE.17** DVE shall let the user start and track a synthetic data production and view the errors raised during it.

**DVE.18** DVE shall let the user start and track an Analytical Evaluation Data production and view the errors raised during it.

**DVE.19** DVE shall display the context of the Analytical Evaluation Data bound to a Core System Model, and the matching status of its records against the nodes and relationships (SMM.16).

### 9.5 Structural verification

**DVE.20** DVE shall perform design verification and analysis operations without altering the nodes and relationships of the Core System Model.

**DVE.21** DVE shall be able to perform analyses on the Core System Model alone, without Analytical Evaluation Data.

**DVE.22** DVE shall analyze, on the Core System Model, the structural dependencies, communication connections and runtime environment relationships between system entities.

**DVE.23** DVE shall verify the topic QoS parameters on the Core System Model against rules [TBD: DP-01], and shall detect incompatibilities in at least:
1. Durability,
2. Reliability,
3. Lifespan,
4. Transport Priority.

**DVE.24** DVE shall verify publisher and consumer matches of topics on the Core System Model, and shall detect at least:
1. A topic with no publisher,
2. A topic with no consumer,
3. Topics of the same name whose content definitions differ.

**DVE.25** DVE shall verify, on the Core System Model, that the source, destination, message and direction of each communication between external systems and the middleware are mutually consistent, for the communication services in scope [TBD: DP-02].

**DVE.26** DVE shall verify, on the Core System Model, the distribution of software units across Operator Console and Processor Units against load-balancing rules [TBD: DP-03].

**DVE.27** DVE shall verify the processor core allocation of software units on the Core System Model against rules [TBD: DP-04], and shall detect at least:
1. A Processor Unit whose total allocated cores exceed its core capacity,
2. The same cores allocated to multiple applications in conflict,
3. An application required to run with high performance that has no dedicated cores.

**DVE.28** DVE shall verify, on the Core System Model, the operating system settings of Operator Console and Processor Units against rules [TBD: DP-05] and against the processor core allocation.

**DVE.29** DVE shall verify, on the Core System Model, the memory allocation parameters in the runtime environment configurations of software units against rules [TBD: DP-06].

**DVE.30** DVE shall detect, on the Core System Model, inconsistencies among processor core allocation, operating system settings and runtime environment configurations that could cause resource contention or bottlenecks [TBD: DP-33].

**DVE.31** DVE shall detect circular dependencies between software units on the Core System Model.

**DVE.32** DVE shall detect disconnected, missing, invalid or unmatched structural relationships between nodes of the Core System Model.

**DVE.33** DVE shall detect, on the Core System Model, design patterns that violate architectural rules [TBD: DP-07].

### 9.6 Simulation analysis

**DVE.34** DVE shall be able to perform analyses using Analytical Evaluation Data produced from synthetic data.

**DVE.35** DVE shall analyze the message flow direction, message count, data volume and messaging frequency between nodes, using Analytical Evaluation Data produced from synthetic data.

**DVE.36** DVE shall evaluate the effects on the Core System Model of a node or relationship becoming inactive, using Analytical Evaluation Data produced from synthetic data.

**DVE.37** DVE shall perform design-time traffic analysis using Analytical Evaluation Data produced from synthetic data. It shall evaluate the effect of simulated load on system entities and relationships for at least:
1. An increase in topic or message density,
2. A change in topic or message publishing or consumption behavior.

**DVE.38** DVE shall determine, using Analytical Evaluation Data produced from synthetic data, how simulated fault, load, communication interruption or bandwidth narrowing propagates to dependent nodes. It shall identify the directly and indirectly affected nodes and relationships and the propagation path.

**DVE.39** DVE shall determine, from a simulation, the system entities with the highest resource usage or the most intensive messaging, and shall present them as summary evaluation indicators.

### 9.7 Field analysis

**DVE.40** DVE shall be able to perform analyses using Analytical Evaluation Data produced from System Field Records.

**DVE.41** DVE shall analyze on the Core System Model, using Analytical Evaluation Data produced from System Field Records, at least:
1. Operational and health status,
2. Processor, memory, storage and network usage,
3. Errors, warnings, restarts and timeouts,
4. Message flow direction, message count, data volume and messaging frequency,
5. Communication latency, message loss and successful transmission rates,
6. Topic publishing and consumption activity.

**DVE.42** DVE shall compare the nodes and relationships of the Core System Model with the runtime entities and relationships observed in Analytical Evaluation Data produced from System Field Records, and shall detect at least the following kinds of architectural drift:
1. Entities and relationships in the Core System Model that are not observed at runtime,
2. Entities and relationships observed at runtime that are not in the Core System Model,
3. Entities and relationships whose attributes differ between the Core System Model and the runtime data.

**DVE.43** DVE shall analyze the event records associated with nodes and relationships in Analytical Evaluation Data produced from System Field Records.

**DVE.44** DVE shall determine, from a field-data analysis, the system entities with the highest resource usage or the most intensive messaging, and shall present them as summary evaluation indicators.

### 9.8 Findings and reports

**DVE.45** DVE shall classify each design verification and analysis result as "conforming" or "non-conforming" according to rules and metrics [TBD: DP-08].

**DVE.46** DVE shall present each finding with at least:
1. Finding identifier,
2. Finding type,
3. Description,
4. Affected system entity or relationship,
5. Related verification rule or acceptance criterion,
6. Supporting data or evidence,
7. Severity level: informational, low, medium, high or critical.

**DVE.47** DVE shall record, and display to the user, the cause-and-effect relationships between related findings of the same operation.

**DVE.48** DVE shall let the user sort and filter findings by operation type, evaluation result, finding type, severity level, project, platform, system version or affected node.

**DVE.49** DVE shall record the error cause, the interrupted stage and the error time of any design verification, analysis or simulation operation that fails.

**DVE.50** DVE shall record, for each simulation operation, the scenario name, the scenario inputs, the data production time and the context.

**DVE.51** DVE shall generate a summary or detailed report of design verification, analysis and simulation results in an exportable file format [TBD: DP-13]. Each report shall contain at least:
1. Project,
2. Platform,
3. System version,
4. The Core System Model used,
5. The Analytical Evaluation Data used and its data source,
6. Operation identifier and operation type,
7. Operation start and end time,
8. Evaluation result,
9. Findings,
10. Affected nodes and relationships,
11. Severity levels,
12. Additional information on the findings.

### 9.9 Automation

**DVE.52** DVE shall accept the analysis requests available in its user interface also from build automation tools and from a command-line interface (CLI).

**DVE.53** DVE shall present the status of every ongoing operation both to interactive users and to automation clients (e.g. Jenkins), whichever client started it.

**DVE.54** DVE shall run analysis operations concurrently and independently of one another.

### 9.10 Installation suitability evaluation

**DVE.55** DVE shall evaluate, on the Core System Model built for the evaluation (SMM.11), whether a software unit is suitable for installation into the target environment, under at least the following headings:
1. Structural and architectural conformance,
2. Interface, topic and communication conformance,
3. Dependency and integration conformance,
4. Resource and performance sufficiency.

**DVE.56** DVE shall define each control rule of an installation suitability evaluation by rule identifier, evaluation heading, severity level, weight, acceptance criterion and blocking status. It shall classify and score the rule results [TBD: DP-14].

**DVE.57** DVE shall decide the installation result as "non-conforming", whatever the overall conformance score, when it detects a critical finding or a violation of a blocking rule in the evaluation profile. It shall send the automation client the decision that stops the production deployment pipeline.

**DVE.58** DVE shall run the installation suitability evaluations of one or more software units in a production deployment pipeline under independent operation identifiers. It shall report to the automation client, in a machine-processable format [TBD: DP-23]:
* for each software unit, its conformance score, score class, blocking findings and installation decision;
* the aggregate result of the operation.
