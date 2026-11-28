# 即时零售售后客服 Agent

这门实战课从一个订单查询开始，逐步完成一套运行在笔记本上的中文客服。顾客能询问退款资格、报告商品少错件、跨会话追踪退款。每个功能都有一笔示例工单、一份开发规格和可复查的验收记录。

**当前可运行第 00 课的 SQLite 练习。** 用 Python 3 在仓库根目录执行下面三行。每次运行都会创建新的内存数据库，使用虚构订单。

```bash
python3 docs/course/lab00/inspect_order.py --customer A --order O1001
python3 docs/course/lab00/inspect_order.py --customer B --order O1001
python3 docs/course/lab00/inspect_order.py --customer A --order O1001 --delivered
```

先预测第 2 行和第 3 行各会改变什么，然后写下你会如何判断客服答对了。[第 00 课讲义](docs/course/00-first-spec.md) · [AG-01 学员工作页](docs/course/AG-01-workbook.md)

## 学习入口

| 想做的事 | 从哪里开始 |
|---|---|
| 看完整项目目标、数据和工具契约 | [开发规格与任务表](DEV_SPEC.md) |
| 学本地模型、网页、三个场景、评测、SFT 和 Agentic RL | [16 课目录](docs/course/README.md) |
| 接续上一次的学习 | [课程进度](docs/course/progress.md) |
| 亲手把一条需求写成 Spec，再驱动 AI 开发与测试 | [Spec 与 Skill 实操课](docs/course/spec-and-skills.md) |
| 用 Skill 实现一项任务、验收或读源码 | [开发](.agents/skills/spec-developer/SKILL.md) · [测试](.agents/skills/qa-tester/SKILL.md) · [教学](.agents/skills/project-tutor/SKILL.md) |
| 查如何判断通过，以及哪些测试实际跑过 | [QA 计划](docs/qa/QA_TEST_PLAN.md) · [实测记录](docs/qa/QA_TEST_PROGRESS.md) |
| 看项目工单、公开基准、人工和后训练怎样比较 | [评测协议](evals/README.md) |

## 最终的三条演示路径

1. 顾客问“还没发货，可以取消吗？” Agent 查询订单事实和有效条款，给出决定性条件，网页可以展开出处。
2. 顾客说“少了一盒酸奶”。Agent 定位商品行，核对实付和拣货调整，选择解释扣减、追问、提出退款或交给人工。
3. 顾客第二天问“昨天说退的六块呢？” Agent 找回工单，根据模拟支付回执解释承诺、受理、到账的差别。重复确认同一个操作只产生一笔流水。

前三课将接入 Ollama 和 FastAPI。第 08 课发布可从空库启动的网页客服，第 11 课验收三类复杂工单，第 12–15 课完成评测、训练对照和演示。功能交付以 QA 实测记录为准。

## 参考项目

课程借鉴 Academy_paper_agent 用开发规格拆任务、用 Skill 执行开发与测试、用源码提问推进学习的方式。第 04 课还会作为 MCP 客户端调用原仓的检索服务。教材、教学订单和业务条款在本仓独立编写。[参考仓库](https://github.com/YifanJiang5/Academy_paper_agent/tree/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b)
