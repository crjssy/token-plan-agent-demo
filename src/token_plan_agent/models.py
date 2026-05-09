from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ProjectContext:
    goal: str
    repo_path: Path
    business_context: str = ""


@dataclass(frozen=True)
class FileSignal:
    path: str
    language: str
    lines: int
    todos: int
    risk_notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScanSummary:
    total_files: int
    total_lines: int
    languages: dict[str, int]
    files: tuple[FileSignal, ...]
    test_files: int


@dataclass(frozen=True)
class PlanItem:
    priority: str
    title: str
    action: str
    validation: str


@dataclass(frozen=True)
class AgentTrace:
    agent: str
    summary: str
    outputs: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentRunResult:
    context: ProjectContext
    scan: ScanSummary
    plan: tuple[PlanItem, ...]
    risks: tuple[str, ...]
    trace: tuple[AgentTrace, ...] = field(default_factory=tuple)
    report: str = ""

