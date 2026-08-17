#!/usr/bin/env python3
"""
task_group.py — Feishu group chat messaging with @mention support.

替代 monitor_doc.py 的方案：
- 创建或找到任务群组
- 普通消息：群内静默（无通知）
- 重要消息：带 @mention 穿透静音

使用方式：
  # 发送普通消息（无通知）
  python3 task_group.py "stage 3 done: 12/15 nights reduced"

  # 发送重要消息（带 @mention，穿透静音）
  python3 task_group.py --mention "需要确认：flat field 合成方案"

  # 从 Python 调用
  import task_group
  task_group.send("stage 1 done", mention=False)
  task_group.send("需要确认参数", mention=True)

群组管理：
  - 首次运行时自动创建群组（名称从 task_group_name.txt 读取）
  - 群组 ID 缓存到 task_group_id.txt
  - 用户自动添加到群组
"""
import json
import os
import sys
import re
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
GROUP_ID_FILE = os.path.join(HERE, "task_group_id.txt")
GROUP_NAME_FILE = os.path.join(HERE, "task_group_name.txt")

# 用户信息（从配置读取）
USER_OPEN_ID = "ou_5fca9ec21026f30285363da1286ecfc9"

# 默认群组名称
DEFAULT_GROUP_NAME = "Task Monitor"


def _load_env():
    """加载飞书 API 凭证"""
    env = {}
    env_path = os.path.expanduser("~/.hermes/.env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                m = re.match(r"^([A-Z0-9_]+)=(.*)$", line.strip())
                if m:
                    env[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return env


def _api(method, path, payload=None, token=None):
    """飞书 API 调用"""
    import urllib.request
    import urllib.error
    
    env = _load_env()
    base_url = "https://open.feishu.cn/open-apis"
    
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(base_url + path, data=data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            body = json.load(e)
        except Exception:
            body = {}
        return {"_http_error": e.code, **body}


def _get_token():
    """获取 tenant access token"""
    env = _load_env()
    r = _api("POST", "/auth/v3/tenant_access_token/internal",
             {"app_id": env["FEISHU_APP_ID"], "app_secret": env["FEISHU_APP_SECRET"]})
    t = r.get("tenant_access_token")
    if not t:
        sys.exit(f"token failed: code={r.get('code')} msg={r.get('msg')}")
    return t


def _get_group_name():
    """读取群组名称"""
    if os.path.exists(GROUP_NAME_FILE):
        return open(GROUP_NAME_FILE).read().strip()
    return DEFAULT_GROUP_NAME


def _ensure_group(token):
    """确保群组存在，返回 chat_id"""
    group_id = open(GROUP_ID_FILE).read().strip() if os.path.exists(GROUP_ID_FILE) else ""
    
    if group_id:
        # 验证群组是否存在
        r = _api("GET", f"/im/v1/chats/{group_id}", token=token)
        if r.get("data") and r["data"].get("chat_id") == group_id:
            return group_id
    
    # 创建新群组
    group_name = _get_group_name()
    r = _api("POST", "/im/v1/chats", {
        "name": group_name,
        "description": f"任务监控群组：{group_name}",
        "chat_type": "private",  # 私有群组
        "user_id_list": [USER_OPEN_ID]  # 自动添加用户
    }, token)
    
    if r.get("code") != 0:
        sys.exit(f"create group failed: {r}")
    
    chat_id = r["data"]["chat_id"]
    open(GROUP_ID_FILE, "w").write(chat_id)
    print(f"创建群组：{group_name} (chat_id={chat_id})")
    return chat_id


def send(msg, mention=False, title=None):
    """
    发送消息到任务群组
    
    Args:
        msg: 消息文本
        mention: 是否 @mention 用户（穿透静音）
        title: 可选的群组名称（首次创建时使用）
    
    Returns:
        message_id
    """
    if title:
        open(GROUP_NAME_FILE, "w").write(title)
    
    token = _get_token()
    chat_id = _ensure_group(token)
    
    # 构建消息内容
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if mention:
        # 带 @mention 的消息格式（post 格式）
        # 飞书 post 格式：[[{"tag": "text", "text": "..."}, {"tag": "at", "user_id": "...", "user_name": "..."}]]
        content = [
            [
                {"tag": "text", "text": f"[{timestamp}] "},
                {"tag": "at", "user_id": USER_OPEN_ID, "user_name": "用户"},
                {"tag": "text", "text": f" {msg}"}
            ]
        ]
        msg_type = "post"
        content_str = json.dumps({"zh_cn": {"content": content}}, ensure_ascii=False)
    else:
        # 普通文本消息
        content_str = json.dumps({"text": f"[{timestamp}] {msg}"}, ensure_ascii=False)
        msg_type = "text"
    
    # 发送消息
    r = _api("POST", "/im/v1/messages", {
        "receive_id": chat_id,
        "msg_type": msg_type,
        "content": content_str
    }, token)
    
    # 注意：receive_id_type 默认为 chat_id
    # 如果失败，尝试指定 receive_id_type
    if r.get("code") != 0:
        r = _api("POST", "/im/v1/messages?receive_id_type=chat_id", {
            "receive_id": chat_id,
            "msg_type": msg_type,
            "content": content_str
        }, token)
    
    if r.get("code") != 0:
        print(f"发送失败: {r}")
        return None
    
    message_id = r.get("data", {}).get("message_id")
    prefix = "🔔 @mention" if mention else "📝"
    print(f"{prefix} 已发送到群组 (message_id={message_id})")
    return message_id


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="发送任务群组消息")
    parser.add_argument("message", help="消息文本")
    parser.add_argument("--mention", action="store_true", help="@mention 用户（穿透静音）")
    parser.add_argument("--title", help="群组名称（首次创建时使用）")
    
    args = parser.parse_args()
    send(args.message, mention=args.mention, title=args.title)
