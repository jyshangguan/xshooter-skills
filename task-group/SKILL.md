---
name: task-group
description: 飞书群组消息推送，支持普通消息和 @mention 穿透静音
tags: [x-shooter, feishu, communication]
version: 1.1.0
---

# 飞书群组消息推送（task-group）

替代 monitor-doc 的轻量级方案：用飞书群组代替独立文档，支持普通消息和 @mention 两种模式。

## 核心优势

- **零配置**：首次运行自动创建群组，无需手动设置
- **静默模式**：普通消息不触发通知，群内静默记录
- **穿透能力**：重要消息带 @mention，穿透群静音设置
- **滚动窗口**：所有消息自动带时间戳，无需维护文档结构
- **统一模块**：所有飞书操作集中在 `feishu_messenger.py`

## 使用方式

### Python 调用（推荐）

```python
import sys
sys.path.insert(0, '/home/shangguan/Works/hermes/eso/skills/xshooter-skills/task-group')
from feishu_messenger import FeishuMessenger

# 自动查找 group_chat_id.txt
messenger = FeishuMessenger()

# 或指定项目目录
messenger = FeishuMessenger('/path/to/project')

# 发送普通消息
messenger.send("stage 1 done")

# 发送重要消息（@用户）
messenger.send("需要确认参数", mention=True)

# 记录阶段状态
messenger.log_stage_start(3, "下载数据")
messenger.log_stage_done(3, "下载数据")
messenger.log_stage_failed(3, "下载数据", "网络连接失败")

# 发送总结
messenger.log_summary(total=15, done=12, failed=2, blocked=1)
```

### 命令行

```bash
# 普通消息（无通知）
python3 task_group.py "stage 3 done: 12/15 nights reduced"

# 重要消息（@mention 穿透静音）
python3 task_group.py --mention "需要确认：flat field 合成方案"

# 首次运行时指定群组名称
python3 task_group.py --title "X-Shooter Data Reduction" "任务启动"
```

## 统一模块功能

`feishu_messenger.py` 提供所有飞书相关操作：

### 初始化项目

```python
messenger = FeishuMessenger()
chat_id, doc_id = messenger.init_project("项目名称", "/path/to/project")
# 自动创建群组和文档，保存 ID 到项目目录
```

### 创建群组

```python
messenger = FeishuMessenger()
chat_id = messenger.create_group("群组名称", "描述", project_dir="/path/to/project")
# 创建群组并保存 chat_id 到 group_chat_id.txt
```

### 创建文档

```python
messenger = FeishuMessenger()
doc_id = messenger.create_doc("文档标题", project_dir="/path/to/project")
# 创建文档并保存 doc_id 到 task_plan_doc_id.txt
```

### 发送消息

```python
# 普通消息
messenger.send("任务完成")

# 重要消息（@用户）
messenger.send("需要您确认", mention=True)

# 指定群组
messenger.send("消息", chat_id="oc_xxx")
```

### 记录阶段状态

```python
messenger.log_stage_start(0, "下载数据")
messenger.log_stage_done(0, "下载数据", "下载了 100 帧")
messenger.log_stage_failed(0, "下载数据", "网络连接超时")
```

### 发送总结

```python
messenger.log_summary(total=15, done=12, failed=2, blocked=1)
# 自动判断是否需要 @用户（failed > 0 或 blocked > 0 时）
```

## 文件结构

```
task-group/
├── SKILL.md                # 本文档
├── feishu_messenger.py     # 统一飞书消息模块（核心）
└── task_group.py           # 命令行工具（调用 feishu_messenger）

任务目录（运行时生成）：
├── group_chat_id.txt       # 群组 ID
├── task_plan_doc_id.txt    # 文档 ID（可选）
└── ...
```

## 消息策略

| 场景 | 方式 | 示例 |
|------|------|------|
| 进度更新 | 普通消息 | "worker 2 完成 night 02-19" |
| 诊断信息 | 普通消息 | "发现 NIR flat OPTI5 不匹配" |
| 需要确认 | @mention | "是否需要切换到合成平场方案？" |
| 任务完成 | @mention | "15/15 晚全部完成" |
| 阶段开始 | 普通消息 | "▶️ Stage 3: 下载数据 开始" |
| 阶段完成 | 普通消息 | "✅ Stage 3: 下载数据 完成" |
| 阶段失败 | @mention | "❌ Stage 3: 下载数据 失败" |

## 与 monitor-doc 对比

| 特性 | monitor-doc | task-group |
|------|-------------|------------|
| 存储位置 | 飞书文档 | 飞书群组 |
| 滚动窗口 | 手动维护 20 条 | 群组自动保留 |
| 通知控制 | 无 | 支持 @mention 穿透 |
| 配置复杂度 | 需要 API 权限 | 零配置 |
| 查看方式 | 打开文档链接 | 打开群聊 |
| 统一模块 | 无 | feishu_messenger.py |

## 实现细节

- **统一模块**：所有飞书操作集中在 `FeishuMessenger` 类
- **自动发现**：自动向上查找 `group_chat_id.txt`
- **消息格式**：`text` 类型，格式 `[{timestamp}] {msg}`
- **凭证加载**：从 `~/.hermes/.env` 读取 `FEISHU_APP_ID` 和 `FEISHU_APP_SECRET`
- **用户 ID**：硬编码为 `ou_5fca9ec21026f30285363da1286ecfc9`（Shangguan Jinyi）
- **Token 管理**：自动刷新 token（提前 5 分钟）

## 注意事项

1. 群组 ID 缓存在 `group_chat_id.txt`，删除后会重新创建
2. @mention 需要用户在群组中（首次创建时自动添加）
3. 消息历史由飞书群组自动管理，无需手动清理
4. 所有脚本应使用 `FeishuMessenger` 类，不要直接调用 API

## 迁移指南

从 monitor-doc 迁移：

```python
# 旧方式
import monitor_doc
monitor_doc.log("stage 1 done")

# 新方式
from feishu_messenger import FeishuMessenger
messenger = FeishuMessenger()
messenger.send("stage 1 done")
```

关键区别：
- `log()` → `send()`
- 无需维护文档 ID 和消息列表
- 新增 `mention` 参数控制是否 @mention
- 自动查找 `group_chat_id.txt`
