# 第 01 课 · 本地模型接入

任务 `MODEL-01`。前置为完成首份 Spec。这一课让客服真正连到笔记本的模型，并知道一次回答花了多久。 [总规格](../../DEV_SPEC.md) · [QA 用例 Q01](../qa/QA_TEST_PLAN.md)

## 先看工单

顾客先说“这次工单号是 C17”，第二条消息问“我刚说的工单号是什么？”第二次调用需要带上第一次的消息。先预测如果把第一条从请求中移除，会失去哪项事实。

## 实现入口

运行 `.venv/bin/python -m retail_agent --smoke-model`，在[本地模型客户端](../../retail_agent/ollama.py)查看消息列表如何随两次请求变化。

## 动手过程

1. 在 WSL 终端记录 `nvidia-smi` 和 Python 版本。按 Ollama 官方 Linux 说明安装、启动本地服务，用 `curl -fsS http://127.0.0.1:11434/api/tags` 检查服务与实际本地模型。

2. 拉取 `ollama pull qwen3:1.7b`。从模型列表记录标签与 digest。先在终端试一句中文，再由开发 Skill 写这一课的 Python 客户端，将地址、模型名和消息列表作为显式输入。

3. 发送第一轮，把实际 assistant 消息追加到历史，再追加第二个问题。记录模型、答复、计时和是否发生超时。将第一轮加载耗时与后续一次请求分列。

4. 只把客户端地址换成一个无服务的本地端口，观察错误。恢复正确地址后重试。保存一份脱敏的真实输出。

## 验收证据

Q01 需要同一模型真实完成两次请求，有历史时能引用 C17。记录服务不可用时客户端的实际提示。本节只给对话能力计分，工具调用在下节单独验证。

## 你来改变一个条件

把 C17 改成另一编号，保持第二句话不变。请求里哪一条消息必须一起改变？你会用什么证据区分模型回答慢和本地服务连不上？

[Ollama Linux](https://docs.ollama.com/linux) · [Ollama Chat API](https://docs.ollama.com/api/chat) · [模型卡](https://ollama.com/library/qwen3:1.7b)

[课程目录](README.md) · [记录学习进度](progress.md)
