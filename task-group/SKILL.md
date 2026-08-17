---
name: task-group
description: 飞书群组消息推送，支持普通消息和 @mention 穿透静音
tags: [x-shooter, feishu, communication]
version: 1.0.0
---

# 飞书群组消息推送（task-group）

替代 monitor-doc 的轻量级方案：用飞书群组代替独立文档，支持普通消息和 @mention 两种模式。

## 核心优势

- **零配置**：首次运行自动创建群组，无需手动设置
- **静默模式**：普通消息不触发通知，群内静默记录
- **穿透能力**：重要消息带 @mention，穿透群静音设置
- **滚动窗口**：所有消息自动带时间戳，无需维护文档结构

## 使用方式

### 命令行

```bash
# 普通消息（无通知）
python3 task_group.py "stage 3 done: 12/15 nights reduced"

# 重要消息（@mention 穿透静音）
python3 task_group.py --mention "需要确认：flat field 合成方案"

# 首次运行时指定群组名称
python3 task_group.py --title "X-Shooter Data Reduction" "任务启动"
```

### Python 调用

```python
import task_group

# 普通消息
task_group.send("stage 1 done")

# 重要消息（@mention）
task_group.send("需要确认参数", mention=True)
```

## 消息策略

| 场景 | 方式 | 示例 |
|------|------|------|
| 进度更新 | 普通消息 | "worker 2 完成 night 02-19" |
| 诊断信息 | 普通消息 | "发现 NIR flat OPTI5 不匹配" |
| 需要确认 | @mention | "是否需要切换到合成平场方案？" |
| 任务完成 | @mention | "15/15 晚全部完成" |

## 文件结构

```
task-group/
├── SKILL.md              # 本文档
└── task_group.py         # 核心脚本

任务目录（运行时生成）：
├── task_group_id.txt     # 群组 ID 缓存
├── task_group_name.txt   # 群组名称（可选）
└── ...
```

## 与 monitor-doc 对比

| 特性 | monitor-doc | task-group |
|------|-------------|------------|
| 存储位置 | 飞书文档 | 飞书群组 |
| 滚动窗口 | 手动维护 20 条 | 群组自动保留 |
| 通知控制 | 无 | 支持 @mention 穿透 |
| 配置复杂度 | 需要 API 权限 | 零配置 |
| 查看方式 | 打开文档链接 | 打开群聊 |

## 实现细节

- **群组创建**：首次调用 `_ensure_group()` 时自动创建私有群组
- **消息格式**：
  - 普通消息：`text` 类型，格式 `[{timestamp}] {msg}`
  - @mention：`post` 类型，包含 `at` 标签
- **凭证加载**：从 `~/.hermes/.env` 读取 `FEISHU_APP_ID` 和 `FEISHU_APP_SECRET`
- **用户 ID**：硬编码为 `ou_5fca9ec21026f30285363da1286ecfc9`（Shangguan Jinyi）

## 注意事项

1. 群组名称可通过 `task_group_name.txt` 手动修改
2. 群组 ID 缓存在 `task_group_id.txt`，删除后会重新创建
3. @mention 需要用户在群组中（首次创建时自动添加）
4. 消息历史由飞书群组自动管理，无需手动清理

## 迁移指南

从 monitor-doc 迁移：

```python
# 旧方式
import monitor_doc
monitor_doc.log("stage 1 done")

# 新方式
import task_group
task_group.send("stage 1 done")
```

关键区别：
- `log()` → `send()`
- 无需维护文档 ID 和消息列表
- 新增 `mention` 参数控制是否 @mention
