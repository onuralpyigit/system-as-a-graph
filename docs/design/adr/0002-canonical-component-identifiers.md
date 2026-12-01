# ADR-0002: Canonical component identifiers and domain vocabulary

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-12-01 |
| Deciders | CDR Board |
| Consulted | Development team |
| Kind | Ratify |
| Traces | All SRS requirements (citation form); SRS §2–3 |
| Resolves | — |
| Decide by | Wave A1 (2026-12-04) |
| Supersedes | — |

## Context and Problem Statement

*History note.* Before this revision, the document set used three naming schemes for the same components and artifacts:

* The 156-requirement SRS and the ADRs used `MDG / SCG / FDM / ADM / SMM / DVE`, "Model Data" and "System Model".
* The SDD and STD used `MSG / SCG / TDM / ADM / CSM / DVE` and test IDs `TC-MSG-*`, `TC-TDM-*`, `TC-CSM-*`.
* The Turkish documents used `MVU / SUR / SVY / AVY / SMY / TDM`. There `TDM` meant the Design Verification Engine, a homonym of the SDD's Telemetry Data Manager.

The code (`mdg/`, `dve/`) used "Model Setup Data" and "Core System Model" and cited requirements as `SRS DSM-MDG req N` or `(req N)`.

The SRS has since been revised twice. First it was consolidated to 112 requirements using the code's vocabulary. Then it was rewritten to 119 requirements with explicit IDs, a glossary and append-only numbering ([SRS §2–3](../../requirements/SRS.md)). The Turkish SRS and SDP were removed, and the SRS, SDD and STD were later re-issued in Turkish as translations that use the canonical IDs. Every trace in the SRS → SDD → STD → code chain needs one scheme.

## Decision Drivers

* Every citation must resolve to exactly one SRS requirement.
* Use the vocabulary the code already uses, so that no public API has to be renamed.
* Operational names already wired into deployment (`dsm`) should not change.

## Considered Options

* SRS IDs and SRS glossary terms everywhere
* Per-document names plus a mapping table

## Decision Outcome

Chosen option: "SRS IDs and SRS glossary terms everywhere". The SRS is the contractual baseline, and its vocabulary already matches the code.

1. **Product and component IDs.**
   * The product is the **Digital System Model (DSM)**.
   * The components are `MDG`, `SCG`, `FDM`, `ADM`, `SMM` and `DVE`.
   * Test cases are `TC-<component>-NN`.
   * The repository keeps its name, `system-as-a-graph`.
2. **Requirement citations.**
   * A requirement is cited `MDG.4`, an enumerated item `SMM.6.13`, and a range `DVE.23–33`.
   * Code cites `SRS MDG.4` in docstrings and comments.
   * Numbers are append-only (SRS §2).
3. **Artifact terms.** The terms are those of the SRS glossary (SRS §3): Model Setup Data (file), Core System Model, Working Model, Analytical Evaluation Data, System Field Records, Software Unit Version Inventory. The code identifiers `ModelSetupData` and `model_setup_data_store` stay as they are.
4. **Runtime prefix.** `dsm` names the whole product and is kept everywhere it already appears:
   * the console executable (`dsm`) and the systemd unit (`dsm.service`);
   * the host directories (`/opt/dsm`, `/etc/dsm`, `/var/lib/dsm`, `/var/log/dsm`);
   * the SQLite file (`dsm.db`) and the environment variables (`DSM_*`);
   * the frontend namespace (`window.Dsm`, `dsm:state:*`);
   * data-format and configuration names (`dsm-field-v1`, `dsm_*` ansible variables).
5. **Turkish translations.** `SRS.tr.md`, `SDD.tr.md` and `STD.tr.md` translate the English documents, which stay normative.
   * They keep the same section numbers, requirement IDs and test case IDs, and the English component IDs (`MDG` … `DVE`).
   * They use the Turkish component names: Model Veri Üreteci, Senaryo Üreteci, Saha Veri Yöneticisi, Analitik Veri Yöneticisi, Sistem Model Yöneticisi, Tasarım Doğrulama Motoru.
   * They use the Turkish artifact terms of their glossary (`SRS.tr.md` §3), such as Model Kurulum Verisi and Çekirdek Sistem Modeli.
   * A change to an English document updates its translation in the same pull request.
   * The retired Turkish abbreviations (`MVU`, `SUR`, `SVY`, `AVY`, `SMY`, `TDM`) are not used.
6. **Retired forms.** [SRS-TRACE §1](../../requirements/SRS-TRACE.md#1-citation-rules) lists them, and [SRS-TRACE §2](../../requirements/SRS-TRACE.md#2-id-maps) maps every earlier ID to the current one. Retired forms appear only in notes marked as history, like the one in this ADR's problem statement.

### Consequences

* Good, because every trace can be resolved mechanically across the SRS, SDD, STD, ADRs, BACKLOG, SDP and code.
* Good, because the code needs only comment-level citation updates, with no API rename.
* Good, because the Turkish translations use the English component IDs, so the `TDM` homonym cannot return.
* Bad, because three documents now have a Turkish twin that must be kept in sync.
* Bad, because pre-revision citations in external notes and old pull requests need the SRS-TRACE §2 maps to be read.

### Confirmation

* The check also compares the requirement and test case IDs of each `.tr.md` file with its English original.
* A check, run in CI once CI exists and until then by review, greps `docs/` (except `docs/research/`), `README.md`, `*/src/` and `*/tests/`:
  * It fails on the retired forms of SRS-TRACE §1 outside history notes.
  * It fails on any requirement citation whose ID is not defined in SRS.md.
* Pull-request review checks the citations in every touched file.

## Pros and Cons of the Options

### SRS IDs and SRS glossary terms everywhere

* Good, because there is a single source of truth, and it is the one the code already follows.
* Bad, because it needs a one-time re-key of the design set, which this revision does.

### Per-document names plus a mapping table

* Good, because existing files keep their names.
* Bad, because every reader and every script must translate every citation.

## More Information

* [SRS §2 Conventions, §3 Definitions](../../requirements/SRS.md)
* [SRS-TRACE §1–2](../../requirements/SRS-TRACE.md)
* [ADR Roadmap](../ADR-ROADMAP.md)
* Revisit only if a contractual SRS amendment renames or splits a component.
