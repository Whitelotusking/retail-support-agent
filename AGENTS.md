# 项目协作

这个仓库同时承载中文客服和交互式课程。用户要求“继续上课”时，读[当前学习位置](docs/course/progress.md)，打开对应讲义，从待完成的学员练习继续。用户指定开发任务时，按 [DEV_SPEC.md](DEV_SPEC.md) 的任务编号和验收范围工作。

讲业务代码时用一笔订单依次走 API、Service、Repository。涉及写入时展示模拟数据库的前后状态。Service 控制业务事务，Repository 接收现有会话。在源码还未出现的课次，用讲义的接口约定带读，将源码位置留到实现后填写。

开发、QA 和教学的约定分别放在 [.agents/skills](.agents/skills)。执行过的测试写入 [QA 实测记录](docs/qa/QA_TEST_PROGRESS.md)，学习者的回答与进度写入[工作页](docs/course/AG-01-workbook.md)及[课程进度](docs/course/progress.md)。标注预期输出与实际结果的来源。
