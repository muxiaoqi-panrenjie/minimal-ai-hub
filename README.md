# minimal-ai-hub

一个极简、0-Token 优先的本地多助手协同模板（仅用 Python 标准库 + Markdown）。

📝 [掘金实践记录：明明没聊几句，AI 周额度怎么就见底了？我排查了一遍自己的定时任务](https://juejin.cn/post/7722428624023896099)

## 它解决什么问题？

把 AI 当成日常助理后，很快会踩三个坑：
1. **定时任务悄悄烧额度**：查数据、去重、拼看板这些纯确定性的活也拉起一次大模型；
2. **上下文滚雪球**：长对话越积越大，跨天任务反复重发历史记录；
3. **助手规则互相割裂**：状态散在十几个对话里，改一处忘一处。

`minimal-ai-hub` 用四个最小文件把边界立住：
- **`assistants.json`**：唯一可插拔助手注册表（新增/停用只改一处）；
- **`shared/personal_sync.md`**：控长 ≤ 80 行的共享真相源（**更新，不追加**）；
- **`scripts/todo_scan.py`**：0-Token 待办聚合示例（支持 `pythonw.exe` 静默运行 + 文件日志 + `--self-test`）；
- **`scripts/fts_search_demo.py`**：0-Token SQLite FTS5 中文二元词本地检索示例（含 `--self-test`）。

## 目录结构

```text
minimal-ai-hub/
├── assistants.json
├── shared/
│   └── personal_sync.md
└── scripts/
    ├── todo_scan.py
    └── fts_search_demo.py
```

## 快速跑通

只需要 Python 3.9+（零第三方依赖）：

```bash
# 离线自测：待办聚合与去重（不联网、不耗 Token）
python scripts/todo_scan.py --self-test

# 离线自测：SQLite FTS5 中文二元词检索
python scripts/fts_search_demo.py --self-test
```

## Windows 静默定时建议

在 Windows 任务计划程序中用 `pythonw.exe` 代替 `python.exe` 调用脚本，运行不弹黑框；脚本已内置同目录 `.log` 文件日志，方便排查异常。

## 边界原则

- 确定性脚本扛下 80% 的脏活累活，大模型只负责真正需要推理的那 20%。
- 状态放精简文件里，不放无限膨胀的长对话里。
- 业务代码、敏感凭证与个人隐私物理隔离，不进共享中枢。
