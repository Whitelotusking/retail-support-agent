# 课程目录

从第 00 课开始，每课约 60–90 分钟。训练和评测的机器运行时间单独记录。第 00 课已有可运行的订单练习；后续讲义给出任务、操作方法、预期观察和复盘题，代码与实测证据在对应课补入。[当前学习位置](progress.md) · [总 Spec](../../DEV_SPEC.md)

| 课 | 讲义 | 任务 | 亲手验证 |
|---|---|---|---|
| 00 | [建仓与第一份 Spec](00-first-spec.md) | EDU-00 | 先查两行订单，再把推测写成可验收的要求 |
| 01 | [本地模型接入](01-local-model.md) | MODEL-01 | 从 Python 获得中文多轮响应和实测延迟 |
| 02 | [让模型查一笔订单](02-order-agent.md) | AG-01 | 让工具读库，验证归属和状态变化 |
| 03 | [把客服接到网页](03-chat-ui.md) | WEB-01 | 发送、刷新、恢复历史，观察服务断开 |
| 04 | [通过 MCP 查询参考项目](04-upstream-mcp.md) | MCP-01 | 独立连接原服务，读取自己的教学条款 |
| 05 | [查退款资格](05-policy.md) | POL-01 | 用订单事实、条款编号和版本解释结论 |
| 06 | [查少件和错件](06-item.md) | ITEM-01 | 核对实付数量、拣货调整和具体商品 |
| 07 | [退款确认和跨会话追踪](07-refund.md) | REF-01 | 从另一个会话找回同一工单与支付回执 |
| 08 | [基础版发布和人工接手](08-release.md) | REL-01 | 空库启动，从网页走通三条业务路径 |
| 09 | [规则的范围和时间](09-policy-time.md) | POL-02 | 原创本地检索，回放政策切换边界 |
| 10 | [排查冲突证据](10-conflicting-evidence.md) | ITEM-02 | 用不同证据决定解释、追问、退款或交接 |
| 11 | [支付超时、并发与恢复](11-recovery.md) | REF-02 | 复现受理后超时，证明只产生一笔流水 |
| 12 | [业务与公开基准评测](12-evaluation.md) | EVAL-01 | 冻结工单分组，分场景统计并回放失败 |
| 13 | [训练轨迹与监督微调](13-sft.md) | SFT-01 | 审查示范轨迹，比较基础模型与 SFT |
| 14 | [退款恢复的 Agentic RL](14-grpo.md) | RL-01 | 训练与比较 SFT 和 SFT＋GRPO |
| 15 | [作品演示与面试复盘](15-demo.md) | DEMO-01 | 用五分钟和可复查的数据讲清楚项目 |

## 每次上课

先看一笔工单并预测结果，写一条正常验收和一条反例。指定任务编号调用开发 Skill，按 API → Service → Repository 读代码，打开工具记录和数据库结果。调用 QA Skill 跑一次验收，再改一个条件解释变化。课后记录已掌握的问题和下一次从哪里继续。

第一次写 Spec 或 Skill，可以照着[从需求到开发、测试的实操讲义](spec-and-skills.md)做一遍。

## 阅读上游

本课使用的参考版本为 `8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b`。先看 Spec 如何把一个目标分解为任务 A1，再看开发 Skill 如何选择任务，测试 Skill 如何取实际输出，最后看教学 Skill 如何围绕具体源码提问。第 04 课另读 MCP 工具的输入与返回。

[参考 Spec](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/DEV_SPEC.md) · [上游开发 Skill](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/.agents/skills/auto-coder/SKILL.md) · [上游测试 Skill](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/.agents/skills/qa-tester/SKILL.md) · [上游学习 Skill](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/.github/skills/project-learner/SKILL.md)
