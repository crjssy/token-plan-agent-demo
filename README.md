# Token Plan Agent Demo

一个用于申请 Token 权限展示的轻量级多 Agent 项目。它把“代码库诊断、技术债识别、重构计划生成、风险复核、报告输出”拆成多个协作 Agent，适合作为 AI 驱动工程自动化能力的最小可运行样例。

## 核心痛点

中小团队在申请和评估 AI 编程能力时，经常缺少一个可复现的项目来证明真实使用场景。这个项目解决三个问题：

- 没有清晰示例说明 Token 会被如何消耗。
- 代码库质量评估依赖人工扫文件，容易遗漏风险点。
- AI Agent 的价值难以被非技术评审快速理解。

## Agent 流程

项目包含一个串行但可扩展的多 Agent 工作流：

1. `IntakeAgent`：接收目标、仓库路径和业务背景，生成统一任务上下文。
2. `CodeScannerAgent`：扫描代码文件、TODO、复杂度信号和测试覆盖线索。
3. `PlanningAgent`：基于扫描结果生成分阶段改造计划。
4. `RiskReviewAgent`：复核计划中的风险、缺口和验证方式。
5. `ReportAgent`：输出 Markdown 报告和申请材料摘要。

这条链路体现了长链任务拆解：先收集上下文，再归纳问题，再规划行动，最后复核和输出，而不是一次性生成答案。

## 快速运行

```bash
python -m token_plan_agent --goal "评估示例项目的技术债并生成重构计划" --repo examples/sample_project --output outputs/report.md
```

或安装为本地命令：

```bash
pip install -e .
token-plan-agent --goal "生成申请 Token 权限的 Agent 项目报告" --repo examples/sample_project
```

运行后会在终端输出报告。如果传入 `--output`，也会写入 Markdown 文件。

## 示例输出

报告会包含：

- 代码库概览
- 检测到的技术债信号
- 多 Agent 推理流程摘要
- 分阶段改造计划
- 风险复核清单
- 可直接用于申请表的项目描述

## 为什么适合申请 Token 权限

这个项目展示了一个真实的 Agent 应用雏形：它需要读取多文件上下文，跨步骤保留中间状态，进行长链任务拆解，并把多个 Agent 的结果整合成可执行报告。随着接入真实 LLM API 后，每次代码库扫描都可能消耗较多上下文 Token，适合说明更高 Token 额度的合理性。

## 项目结构

```text
token-plan-agent-demo/
  src/token_plan_agent/
    agents.py
    cli.py
    models.py
  examples/sample_project/
    app.py
    service.py
  tests/
    test_pipeline.py
  APPLICATION.md
```

