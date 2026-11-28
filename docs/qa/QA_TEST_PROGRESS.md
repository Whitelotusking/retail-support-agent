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

Q01–Q15 等待相应功能和运行环境。学员对正常验收与反例的回答记录在[工作页](../course/AG-01-workbook.md)。
