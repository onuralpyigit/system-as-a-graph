# Digital System Model

A static, architectural digital twin: it models a system's software units,
middleware, hosts, networks, topics and messages as a node-relationship graph,
and verifies the architecture without running it.

- `mdg`: MDG, Model Data Generator. A library producing the Model
  Setup Data file of a selected project, platform and system version.
- `dve`: DVE, Design Verification Engine. A Flask API running
  mdg productions in child processes, and a browser UI over mdg.

The other components (SCG, FDM, ADM, SMM) are designed but not built yet.

## Documents

| Document | Contents |
|---|---|
| [SRS](docs/requirements/SRS.md) | Requirements (119, with explicit IDs such as `MDG.4`) |
| [SRS-TRACE](docs/requirements/SRS-TRACE.md) | Implementation status, Model Setup Data content contract, deferred details |
| [SDD](docs/design/SDD.md) | Design, as built and planned |
| [UXD](docs/design/UXD.md) | Operations Panel UI |
| [ADR Roadmap](docs/design/ADR-ROADMAP.md), [ADRs](docs/design/adr/) | Architecture decisions and deferred design points |
| [STD](docs/test/STD.md) | Qualification test cases |
| [SDP](docs/planning/SDP.md), [BACKLOG](docs/planning/BACKLOG.md) | Increments, schedule, releases and stories |
| [SRS.tr](docs/requirements/SRS.tr.md), [SDD.tr](docs/design/SDD.tr.md), [STD.tr](docs/test/STD.tr.md) | Turkish translations (same IDs; the English documents are normative) |

Code cites requirements as `SRS MDG.4`.

## Run

Settings: `mdg/src/mdg/mdg.ini`, `dve/src/dve/dve.ini`.

**1. Mock data sources** (MySQL and Gitea):

```bash
cd dev && docker compose up
```

**2. Packages** (into a venv):

```bash
python3 -m venv venv && source venv/bin/activate
pip install -e ./mdg -e ./dve
```

Without PyPI access, install from the vendored wheels instead:
`mdg/wheelhouse/README.md`, `dve/wheelhouse/README.md`.

**3. API** (Ctrl+C stops it and its runs):

```bash
dsm
```

**4. UI:** <http://127.0.0.1:8080>, sign in as `admin` / `admin`, connect both data sources as `dsm` / `dsm`.

## Test

```bash
cd mdg && python3 -m pytest
cd dve && python3 -m pytest
```
