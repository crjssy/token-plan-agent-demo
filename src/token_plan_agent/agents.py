from __future__ import annotations

from collections import Counter
from pathlib import Path

from .models import AgentRunResult, AgentTrace, FileSignal, PlanItem, ProjectContext, ScanSummary


LANGUAGE_BY_SUFFIX = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".jsx": "JavaScript",
    ".java": "Java",
    ".go": "Go",
    ".rs": "Rust",
    ".md": "Markdown",
    ".toml": "TOML",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".json": "JSON",
}

EXCLUDED_DIRS = {".git", ".venv", "node_modules", "__pycache__", "dist", "build", "outputs"}


class IntakeAgent:
    name = "IntakeAgent"

    def run(self, goal: str, repo: str, business_context: str = "") -> tuple[ProjectContext, AgentTrace]:
        repo_path = Path(repo).resolve()
        context = ProjectContext(goal=goal.strip(), repo_path=repo_path, business_context=business_context.strip())
        trace = AgentTrace(
            agent=self.name,
            summary="统一任务目标、代码库路径和业务背景，作为后续 Agent 的共享上下文。",
            outputs=(f"goal={context.goal}", f"repo={context.repo_path}"),
        )
        return context, trace


class CodeScannerAgent:
    name = "CodeScannerAgent"

    def run(self, context: ProjectContext) -> tuple[ScanSummary, AgentTrace]:
        files: list[FileSignal] = []
        languages: Counter[str] = Counter()
        total_lines = 0
        test_files = 0

        for path in sorted(context.repo_path.rglob("*")):
            if not path.is_file() or self._is_excluded(path):
                continue
            language = LANGUAGE_BY_SUFFIX.get(path.suffix.lower())
            if language is None:
                continue

            text = self._read_text(path)
            lines = text.splitlines()
            todos = sum(1 for line in lines if "TODO" in line or "FIXME" in line)
            notes = self._risk_notes(path, lines)
            relative = path.relative_to(context.repo_path).as_posix()

            files.append(FileSignal(relative, language, len(lines), todos, tuple(notes)))
            languages[language] += 1
            total_lines += len(lines)
            if "test" in path.name.lower() or "tests" in path.parts:
                test_files += 1

        scan = ScanSummary(
            total_files=len(files),
            total_lines=total_lines,
            languages=dict(languages),
            files=tuple(files),
            test_files=test_files,
        )
        trace = AgentTrace(
            agent=self.name,
            summary="扫描代码文件并提取技术债、复杂度和测试覆盖线索。",
            outputs=(
                f"files={scan.total_files}",
                f"lines={scan.total_lines}",
                f"test_files={scan.test_files}",
            ),
        )
        return scan, trace

    def _is_excluded(self, path: Path) -> bool:
        return any(part in EXCLUDED_DIRS for part in path.parts)

    def _read_text(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return path.read_text(encoding="utf-8", errors="replace")

    def _risk_notes(self, path: Path, lines: list[str]) -> list[str]:
        notes: list[str] = []
        if len(lines) > 250:
            notes.append("文件较长，建议拆分职责。")
        if any("except Exception" in line for line in lines):
            notes.append("存在宽泛异常捕获，可能掩盖失败原因。")
        if any("TODO" in line or "FIXME" in line for line in lines):
            notes.append("存在未完成任务标记。")
        if path.suffix == ".py" and not any("def test_" in line for line in lines) and "test" in path.name.lower():
            notes.append("测试文件中未发现标准 test_ 函数。")
        return notes


class PlanningAgent:
    name = "PlanningAgent"

    def run(self, context: ProjectContext, scan: ScanSummary) -> tuple[tuple[PlanItem, ...], AgentTrace]:
        plan: list[PlanItem] = []
        risky_files = [file for file in scan.files if file.risk_notes]

        if risky_files:
            plan.append(
                PlanItem(
                    priority="P0",
                    title="收敛明确的技术债信号",
                    action="优先处理 TODO、宽泛异常捕获和超长文件，避免问题继续扩散。",
                    validation="为每个修改点补充最小单元测试或命令行回归验证。",
                )
            )

        if scan.test_files == 0:
            plan.append(
                PlanItem(
                    priority="P1",
                    title="建立基础测试护栏",
                    action="为核心业务函数补充 happy path 和异常路径测试。",
                    validation="运行 pytest，确保新增测试覆盖主要分支。",
                )
            )

        plan.append(
            PlanItem(
                priority="P2",
                title="沉淀 Agent 化评估报告",
                action="将扫描结果、风险复核和改造计划写入 Markdown，方便 PR 或周报复用。",
                validation="检查报告是否包含问题、原因、行动和验证方式四类信息。",
            )
        )

        trace = AgentTrace(
            agent=self.name,
            summary="根据扫描信号生成分阶段改造计划，保留优先级和验证方式。",
            outputs=tuple(f"{item.priority}: {item.title}" for item in plan),
        )
        return tuple(plan), trace


class RiskReviewAgent:
    name = "RiskReviewAgent"

    def run(self, scan: ScanSummary, plan: tuple[PlanItem, ...]) -> tuple[tuple[str, ...], AgentTrace]:
        risks: list[str] = []
        if scan.total_files == 0:
            risks.append("目标目录未扫描到可识别代码文件，报告可能缺少依据。")
        if scan.test_files == 0:
            risks.append("当前未发现测试文件，执行重构前需要先补充回归验证。")
        if not any(item.priority == "P0" for item in plan):
            risks.append("未发现 P0 风险，但仍建议人工复核关键业务路径。")

        trace = AgentTrace(
            agent=self.name,
            summary="复核计划的可执行性和验证缺口，避免只生成建议而没有闭环。",
            outputs=tuple(risks) if risks else ("未发现阻塞性风险。",),
        )
        return tuple(risks), trace


class ReportAgent:
    name = "ReportAgent"

    def run(
        self,
        context: ProjectContext,
        scan: ScanSummary,
        plan: tuple[PlanItem, ...],
        risks: tuple[str, ...],
        trace: tuple[AgentTrace, ...],
    ) -> tuple[str, AgentTrace]:
        report = self._build_report(context, scan, plan, risks, trace)
        agent_trace = AgentTrace(
            agent=self.name,
            summary="整合前序 Agent 的中间结果，生成可提交、可复核的 Markdown 报告。",
            outputs=("report=markdown",),
        )
        return report, agent_trace

    def _build_report(
        self,
        context: ProjectContext,
        scan: ScanSummary,
        plan: tuple[PlanItem, ...],
        risks: tuple[str, ...],
        trace: tuple[AgentTrace, ...],
    ) -> str:
        language_lines = "\n".join(f"- {name}: {count}" for name, count in sorted(scan.languages.items()))
        risk_file_lines = "\n".join(
            f"- `{file.path}`: {'; '.join(file.risk_notes)}" for file in scan.files if file.risk_notes
        ) or "- 未发现明显文件级风险。"
        plan_lines = "\n".join(
            f"- **{item.priority} {item.title}**：{item.action} 验证方式：{item.validation}" for item in plan
        )
        risk_lines = "\n".join(f"- {risk}" for risk in risks) or "- 未发现阻塞性风险。"
        trace_lines = "\n".join(f"- **{item.agent}**：{item.summary}" for item in trace)

        return f"""# Token Plan Agent Report

## 目标

{context.goal}

## 代码库概览

- 路径：`{context.repo_path}`
- 文件数：{scan.total_files}
- 总行数：{scan.total_lines}
- 测试文件数：{scan.test_files}

## 语言分布

{language_lines or "- 未识别到代码语言。"}

## 技术债信号

{risk_file_lines}

## 多 Agent 协作轨迹

{trace_lines}

## 改造计划

{plan_lines}

## 风险复核

{risk_lines}

## 申请材料摘要

我构建了一个多 Agent 代码库评估项目，用于自动扫描项目结构、识别技术债、生成重构计划并输出复核报告。它解决的核心痛点是人工代码质量评估效率低、标准不一致、难以形成闭环。核心逻辑流包含 IntakeAgent、CodeScannerAgent、PlanningAgent、RiskReviewAgent 和 ReportAgent，多 Agent 之间传递结构化状态，先理解目标，再扫描上下文，再生成计划，最后复核风险并输出报告。该流程适合接入真实 LLM 后处理长上下文代码库分析，因此需要稳定的 Token 额度支持。
"""


def run_agent_pipeline(
    goal: str,
    repo: str,
    business_context: str = "",
) -> AgentRunResult:
    context, intake_trace = IntakeAgent().run(goal, repo, business_context)
    scan, scan_trace = CodeScannerAgent().run(context)
    plan, plan_trace = PlanningAgent().run(context, scan)
    risks, risk_trace = RiskReviewAgent().run(scan, plan)
    partial_trace = (intake_trace, scan_trace, plan_trace, risk_trace)
    report, report_trace = ReportAgent().run(context, scan, plan, risks, partial_trace)
    trace = partial_trace + (report_trace,)
    return AgentRunResult(context=context, scan=scan, plan=plan, risks=risks, trace=trace, report=report)

