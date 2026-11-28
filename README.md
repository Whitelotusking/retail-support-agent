# 即时零售售后客服 Agent

这门实战课从一个订单查询开始，逐步完成一套运行在笔记本上的中文客服。顾客能询问退款资格、报告商品少错件、跨会话追踪退款。每个功能都有一笔示例工单、一份开发规格和可复查的验收记录。

## 运行自然语言查单

在仓库根目录使用 Python 3.12。第一次创建虚拟环境并安装依赖：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

启动 Ollama 本地服务，使用模型 `qwen3:1.7b`。`OLLAMA_HOST` 和 `OLLAMA_MODEL` 可覆盖默认地址 `http://127.0.0.1:11434` 和模型名。[Ollama Linux 指南](https://docs.ollama.com/linux)

```bash
ollama serve                     # 单独终端；已有服务时直接使用它
ollama pull qwen3:1.7b           # 在另一个终端执行
.venv/bin/python -m retail_agent --smoke-model
.venv/bin/python -m retail_agent --customer A --trace
```

在同一会话依次输入“我第二新的订单到哪了”“11 月 28 日的订单”“超市那单”。甲的面馆订单 T202 是第二新，11 月 28 日有两笔可选，选超市会定位 T203。甲直接查乙的 T204 会得到统一的查不到提示。用 `/quit` 退出。A、B 是演示顾客身份。数据保存在 `.runtime/orders.sqlite`，复跑保留已有履约记录。

后台验收可以设置 `RETAIL_CPU_THREADS=2`，让 Ollama 使用两个 CPU 线程推理，并在闲置 30 秒后卸载模型。

离线课堂演示和自动测试可以单独运行：

```bash
.venv/bin/python -m retail_agent --mode rules --today 2026-11-28 --trace '今天的单' '超市那单'
.venv/bin/python -m unittest discover -s tests -v
```

`--today` 固定相对日期及未写年份时参照的门店日期，默认使用上海当地日期。教学订单的日期为 2026 年 11 月 27–28 日。候选列表在当前会话内有效。

### 沿着一次请求读代码

[终端入口](retail_agent/__main__.py)绑定演示顾客，[Service](retail_agent/service.py)选择或校验工具、维护候选并组织答复，[Repository](retail_agent/repository.py)执行按顾客过滤的查询。顺位按下单时间和单号降序分页。日期使用左闭右开的整天或整分钟范围。

`--trace` 打印请求编号、模型实际提出的调用、执行方、参数和工具返回。`model` 表示模型选择通过校验，`validated-selector` 表示程序按用户的明确条件修正了模型选择，`service` 表示唯一命中后读取详情，`candidate` 表示从上一轮候选中选定，`rules` 表示显式离线模式。履约状态和时间以工具返回为准。

## 第 00 课的独立练习

用 Python 3 在仓库根目录执行下面三行。每次运行都会创建新的内存数据库，使用虚构订单。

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

第 03 课接入 FastAPI 网页。第 08 课发布可从空库启动的网页客服，第 11 课验收三类复杂工单，第 12–15 课完成评测、训练对照和演示。功能交付以 QA 实测记录为准。

## 参考项目

课程借鉴 Academy_paper_agent 用开发规格拆任务、用 Skill 执行开发与测试、用源码提问推进学习的方式。第 04 课还会作为 MCP 客户端调用原仓的检索服务。教材、教学订单和业务条款在本仓独立编写。[参考仓库](https://github.com/YifanJiang5/Academy_paper_agent/tree/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b)
