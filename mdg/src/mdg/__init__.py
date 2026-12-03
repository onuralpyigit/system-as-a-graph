"""MDG, Model Data Generator (SRS MDG.1): the library facade.

A run (`produce_model_setup_data`) acquires the project context and the
Software Unit Version Inventory from the configuration management database
(MDG.5–10, 12), clones the system repo and the ansible repo named in mdg.ini and
parses them (MDG.2.4, 3, 13), clones the software units the system repo names
and records their files and errors (MDG.13–15, 19), regenerates and parses each
unit's source data, parses type support once, checks mandatory fields
(MDG.20–21) and saves the Model Setup Data file under the workspace (MDG.22).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional, Sequence

from mdg.adapters.config_management.mysql_config_management_repository import MysqlConfigManagementRepository
from mdg.adapters.model_setup_data.filesystem_model_setup_data_store import FilesystemModelSetupDataStore
from mdg.adapters.source_code.git_source_code_repository import GitSourceCodeRepository
from mdg.adapters.source_code.gmake_build_runner import GmakeBuildRunner
from mdg.adapters.source_code.mandatory_files import MandatoryFiles
from mdg.adapters.source_data.ansible_repo_parser import AnsibleRepoParser
from mdg.adapters.source_data.message_file_parser import MessageFileParser
from mdg.adapters.source_data.source_code_parser import SourceCodeParser
from mdg.adapters.source_data.system_repo_parser import SystemRepoParser
from mdg.adapters.source_data.type_support_parser import TypeSupportParser
from mdg.config import Config, load
from mdg.domain.acquired_file import AcquiredFile
from mdg.domain.data_source import DataSourceConfig, SourceType
from mdg.domain.error_record import DataAcquisitionError, ErrorRecord, ErrorStatus
from mdg.domain.inventory import CandidateUnitVersion
from mdg.domain.model_setup_data import InvalidModelSetupData, ModelSetupDataRecord
from mdg.domain.source_data import ConnectsTo, Message, Topic, UnitRelation
from mdg.domain.workspace import Workspace
from mdg.ports.config_management_repository import ConfigManagementAccessError, IConfigManagementRepository
from mdg.ports.model_setup_data_store import IModelSetupDataStore
from mdg.ports.source_code_repository import (
    ISourceCodeRepository,
    SourceRepoAccessError,
    SourceRepoAuthError,
    SourceRepoIntegrityError,
)
from mdg.services.acquire_project_context import AcquireProjectContext
from mdg.services.acquire_source_code import AcquireSourceCode
from mdg.services.build_software_unit_inventory import BuildSoftwareUnitInventory
from mdg.services.check_mandatory_fields import CheckMandatoryFields, MandatoryFieldRule
from mdg.services.produce_model_setup_data import ProduceModelSetupData, ProductionResult

__all__ = [
    "CandidateUnitVersion",
    "ConfigManagementAccessError",
    "DataAcquisitionError",
    "DataSourceConfig",
    "ErrorRecord",
    "ErrorStatus",
    "IConfigManagementRepository",
    "IModelSetupDataStore",
    "ISourceCodeRepository",
    "InvalidModelSetupData",
    "Message",
    "ModelSetupDataRecord",
    "ProductionResult",
    "SourceRepoAccessError",
    "SourceRepoAuthError",
    "SourceRepoIntegrityError",
    "SourceType",
    "config_management_repository",
    "model_setup_data_store",
    "produce_model_setup_data",
    "source_code_repository",
]

MANDATORY_FIELD_RULES = [
    MandatoryFieldRule("file_name", AcquiredFile),
    MandatoryFieldRule("target", UnitRelation),
    MandatoryFieldRule("to_name", ConnectsTo),
    MandatoryFieldRule("name", Topic),
    MandatoryFieldRule("id", Message),
    MandatoryFieldRule("name", Message),
    MandatoryFieldRule("size", Message),
    MandatoryFieldRule("frequency", Message),
]


@lru_cache
def config() -> Config:
    """The mdg.ini configuration."""
    return load()


def config_management_repository(source: DataSourceConfig) -> IConfigManagementRepository:
    """The configuration management database of a data source (MDG.2.1, 4)."""
    return MysqlConfigManagementRepository.from_data_source_config(source)


def source_code_repository(source: DataSourceConfig) -> ISourceCodeRepository:
    """The source code repository of a data source (MDG.2.2, 4)."""
    return GitSourceCodeRepository.from_data_source_config(source, _mandatory_files(), config().workspace.system_repo)


def model_setup_data_store(workspace: Optional[Path] = None) -> IModelSetupDataStore:
    """The store of the Model Setup Data files under the workspace (MDG.22; DVE.6)."""
    return FilesystemModelSetupDataStore(_workspace(workspace))


def produce_model_setup_data(
    config_repo: IConfigManagementRepository,
    source_repo: ISourceCodeRepository,
    project_id: str,
    platform_id: str,
    version_id: str,
    run_id: str,
    produced_by: Optional[str] = None,
    candidates: Sequence[CandidateUnitVersion] = (),
    progress=None,
    workspace: Optional[Path] = None,
) -> ProductionResult:
    """Runs the Model Setup Data production process for one selection in the
    run directory keyed by run_id (MDG.5–10, 12–15, 18–22). `progress` receives the percent
    done and the phase name after each work unit."""
    settings = config()
    files = _mandatory_files()
    return ProduceModelSetupData(
        config_repo=config_repo,
        acquire_context=AcquireProjectContext(config_repo),
        build_inventory=BuildSoftwareUnitInventory(config_repo),
        acquire_source_code=AcquireSourceCode(source_repo),
        system_repo_parser=SystemRepoParser,
        ansible_repo_parser=AnsibleRepoParser,
        source_code_parser=SourceCodeParser(settings.source_parser, files),
        type_support_parser=TypeSupportParser,
        message_file_parser=MessageFileParser,
        build_runner=GmakeBuildRunner(files),
        check_mandatory_fields=CheckMandatoryFields(MANDATORY_FIELD_RULES),
        store=model_setup_data_store(workspace),
        workspace=_workspace(workspace),
        system_repo_name=settings.workspace.system_repo,
        ansible_repo_name=settings.workspace.ansible_repo,
        run_regenerate_code=settings.build.run_regenerate_code,
    ).execute(project_id, platform_id, version_id, run_id, produced_by, candidates, progress)


def _mandatory_files() -> MandatoryFiles:
    return MandatoryFiles(config().mandatory_files.makefile_include_patterns)


def _workspace(root: Optional[Path]) -> Workspace:
    return Workspace(root if root is not None else config().workspace.root())
