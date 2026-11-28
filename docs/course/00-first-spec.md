# 第 00 课 · 从两行数据写出第一份 Spec

今天你会把“客服能查订单”写成开发者可以实现、测试者可以裁决的一条要求。最后要留下你自己写的两句话，一条正常验收和一条反例。[学员工作页](AG-01-workbook.md)

## 先观察订单，再想用户会看到什么

| 订单号 | 顾客 | 配送状态 |
|---|---|---|
| O1001 | A（甲） | 配送中 |
| O1002 | B（乙） | 已送达 |

工单只有一句话：“我的 O1001 到哪了？”先用纸或工作页写下两个预测。甲发这句话会看到什么？乙发完全相同的话时，客服手里少了哪个条件？

## 在 VS Code 中找到实际数据

在左侧 Explorer 打开 `docs/course/lab00/orders.sql`。如果要从 Windows PowerShell 重新打开整个仓库，可以使用下面的命令。接着在 VS Code 的 WSL 终端运行 `pwd`，应位于 `/home/enterprise/projects/retail-support-agent`。

```powershell
code --new-window --folder-uri "vscode-remote://wsl+enterprise-ubuntu/home/enterprise/projects/retail-support-agent"
```

从仓库根目录逐行执行，每次对照自己的预测。

```bash
python3 docs/course/lab00/inspect_order.py --customer A --order O1001
python3 docs/course/lab00/inspect_order.py --customer B --order O1001
python3 docs/course/lab00/inspect_order.py --customer A --order O1001 --delivered
```

第一条选甲与 O1001，第二条只换顾客，第三条在这次内存数据库里执行一次 UPDATE，保持顾客和订单号与第一条相同。每次运行都会从同一份 [SQL 样本](lab00/orders.sql)开始。要检查乙有自己的订单，可以自行将第二条的订单号换成 O1002。

打开 [inspect_order.py](lab00/inspect_order.py)，找 `SELECT id, delivery_status`。一条记录同时满足订单号和顾客号才会被取回。把你实际看见的一行输出写到工作页里。

## 读参考项目的一小段

打开参考 Spec，用页面内搜索找“初始化目录树与最小可运行入口”。在任务 A1 的详细段落，分别找目标、产出、验收和验证方法。回到我们的工单，试着把“查订单”拆成同样可观察的东西。再打开参考开发 Skill，找它如何根据任务号选中一项工作。这样你能看到，验收条件写得具体，后面的 Skill 才知道做到哪一步算完成。[上游 A1 任务](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/DEV_SPEC.md#L2062) · [上游开发 Skill](https://github.com/YifanJiang5/Academy_paper_agent/blob/8c752ce89a3bac44cfc6893a2abfaa8846dd0c8b/.agents/skills/auto-coder/SKILL.md)

## 写出两条验收

打开 [AG-01 工作页](AG-01-workbook.md)。先完成前两格。每格用“给定……，当……，那么……”写一到两句话。第一格说明顾客身份、订单、答复与事实的关系。第二格只换顾客，明确应该如何判断有没有泄露订单详情。

再想一个容易漏掉的问题：客服碰巧说了“配送中”，你如何证明它真的查了工具？在工作页第四格记下要观察的证据。等模型接入后，这会成为真实工具调用测试的一部分。

## 从第 00 课衔接到真正的 Agent

今天已经可以用 SQLite 验证事实和查询范围。第 02 课会让模型接收自然语言，从服务端拿到 `get_order(order_id)` 的描述，发出调用并读回结果。第 03 课接网页后，再沿一笔请求看三层代码。

| 层 | 用这个例子看什么 |
|---|---|
| API | 顾客从哪个会话来，发送了哪段文本 |
| Service | 怎样传递服务端身份，什么时候调用工具，答案依据哪条返回 |
| Repository | 实际查询用了哪两个条件，拿到了哪一行 |

要进一步练习怎样写和调用 Skill，可阅读[Spec 与 Skill 实操](spec-and-skills.md)。要一条命令复测课堂程序，在仓库根目录执行 `python3 -m unittest discover -s tests -v`。

## 课堂结束条件

你能写出两条可以被别人判为“通过或失败”的验收，并说出哪个观察能证明数据变了。把两句话直接发给导师也可以。导师会就其中一个含糊处追问，与你修订后记入工作页和[课程进度](progress.md)。下一次打开[第 01 课](01-local-model.md)接本地模型。
