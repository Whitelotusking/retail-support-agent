# QA 实测记录

## 2026-11-28 · EDU-00 / Q00

环境为 WSL enterprise-ubuntu，Python 3.12.3，SQLite 3.45.1。练习数据的 Git blob 为 `14b5d3dac5f9663228b0ac7b0905a880e541e350`，查询脚本为 `0be33e361df47a9b3398026538fb9131867d533d`。从仓库根目录执行 `python3 docs/course/lab00/inspect_order.py` 加下列参数。

| 实测参数 | 实际标准输出 | 结果 |
|---|---|---|
| `--customer A --order O1001` | `O1001 \| 配送中` | 通过 |
| `--customer B --order O1001` | 当前顾客查不到这笔订单 | 通过 |
| `--customer A --order O1001 --delivered` | `O1001 \| 已送达` | 通过 |
| `--customer A --order O1001`（上一次修改后再次启动） | `O1001 \| 配送中` | 通过 |
| `--customer B --order O1002` | `O1002 \| 已送达` | 通过 |
| `--customer A --order O9999` | 当前顾客查不到这笔订单 | 通过 |

对 `project-tutor`、`qa-tester`、`spec-developer` 分别运行 skill-creator 附带的 `quick_validate.py`。三次均返回 `Skill is valid!`，退出码为 0。这个检查验证 Skill 文件格式，真实教学、开发与测试行为随后逐课记录。

在 Windows 用 VS Code 打开 WSL 仓库和第 00 课，窗口标题实测为 `00-first-spec.md - retail-support-agent [WSL: enterprise-ubuntu] - Visual Studio Code`。

执行 `python3 -m unittest discover -s tests -v`，三个测试方法通过，覆盖本人查询、不可访问与缺失返回一致、修改状态后的新进程隔离。

逐个解析仓库内 Markdown 相对链接并核查课号、任务号和 QA 编号。实测 16 课、29 个 Markdown 文件、143 处有效本地链接。

Q03–Q15 等待相应功能和运行环境。学员对正常验收与反例的回答记录在[工作页](../course/AG-01-workbook.md)。

## MODEL-01 / Q01 · 本地模型

WSL 中运行 Ollama 0.11.10、qwen3:1.7b，模型摘要为 `8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7`。后台验收设置 `RETAIL_CPU_THREADS=2`，Ollama 进程报告该模型显存占用为 0。执行 `.venv/bin/python -m retail_agent --smoke-model`，两轮耗时分别为 8.59 秒和 1.83 秒；第二轮实际答复为“上一条您给我的工单号是 **C17**。”把测试端点切至无服务的本地端口，程序返回退出码 2，并显示连接失败原因。

## AG-01 / Q02 · 自然语言查询

```bash
RETAIL_CPU_THREADS=2 RUN_OLLAMA=1 .venv/bin/python -m unittest discover -s tests -v
```

共 13 个测试通过。真实模型集成测试包含 11 轮消息，其中 10 轮需要模型选择查询工具，最终这 10 轮的首个工具与参数均通过校验；另 1 轮是顾客从上轮候选中选店。成绩对应这组固定工单。测试同时验证查不到其他顾客的订单、同一分钟多笔候选、排序并列、状态改变后重新读库。

| 顾客原话 | 实际观察 |
|---|---|
| 查我第二新的订单 | 模型调用 find_orders，rank 为 2。查询返回面馆 T202，详情回执显示 12:42 已送达 |
| 11月28日的订单 → 超市那单 | 返回 T203、T202 两笔供选择，后续仅查 T203，回执显示 19:05 已取货 |
| 查 T204 | 甲查询乙的单号时，工具返回 null，答复为“当前顾客查不到这笔订单。” |
| 查 T203，两次之间增加履约事件“已送达” | 第一次为配送中，第二次为 20:05 已送达 |

初版工具描述下，同一组 10 次工具选择中只有 1 次直接命中，其余由业务规则校正。明确提示每次只选一个工具，并分开顺位、日期和单号参数后重新运行。完整最终调用、实际返回和用户答复见[11 轮真实查单记录](Q02-order-traces.json)。
