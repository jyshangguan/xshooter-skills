#!/usr/bin/env python3
"""
group_chat.py — 项目群组消息发送器

每个项目在启动时创建飞书群组，并将 chat_id 写入 group_chat_id.txt。
之后所有关于该项目的消息都必须通过这个脚本发送到群组。

使用方法:
  # 命令行
  python3 group_chat.py "消息内容"
  python3 group_chat.py --mention "需要用户确认的消息"
  python3 group_chat.py --chat-id oc_xxx "消息"  # 指定群组

  # Python
  from group_chat import send_group_message
  send_group_message("消息内容", mention=False)
  send_group_message("重要消息", mention=True)

规则:
  1. 项目目录下必须有 group_chat_id.txt
  2. 所有项目相关的进度、状态、问题都发到群组
  3. 需要用户及时回复的消息用 --mention
  4. 不要在主聊天窗口发送项目细节
"""
import json, os, sys, requests

USER_OPEN_ID = "ou_5fca9ec21026f30285363da1286ecfc9"
CHAT_ID_FILE = "group_chat_id.txt"
ENV_FILE = os.path.expanduser("~/.hermes/.env")
API_BASE = "https://open.feishu.cn/open-apis"


def _load_env():
    env = {}
    with open(ENV_FILE) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                env[k] = v
    return env


def _get_token():
    env = _load_env()
    r = requests.post(f"{API_BASE}/auth/v3/tenant_access_token/internal",
                      json={'app_id': env['FEISHU_APP_ID'],
                            'app_secret': env['FEISHU_APP_SECRET']})
    return r.json()['tenant_access_token']


def get_chat_id(project_dir=None):
    """从项目目录读取群组 chat_id"""
    if project_dir is None:
        project_dir = os.getcwd()
    id_file = os.path.join(project_dir, CHAT_ID_FILE)
    if not os.path.exists(id_file):
        raise FileNotFoundError(
            f"未找到群组 ID 文件: {id_file}\n"
            f"请先创建项目群组并将 chat_id 写入 {CHAT_ID_FILE}")
    return open(id_file).read().strip()


def create_group(name, description="", project_dir=None):
    """创建飞书群组并保存 chat_id"""
    token = _get_token()
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}

    r = requests.post(f"{API_BASE}/im/v1/chats", headers=headers, json={
        'name': name,
        'description': description,
        'chat_type': 'private',
        'user_id_list': [USER_OPEN_ID]
    })
    data = r.json()
    if data.get('code') != 0:
        raise RuntimeError(f"创建群组失败: {data}")

    chat_id = data['data']['chat_id']

    if project_dir:
        os.makedirs(project_dir, exist_ok=True)
        with open(os.path.join(project_dir, CHAT_ID_FILE), 'w') as f:
            f.write(chat_id)

    return chat_id


def send_group_message(text, mention=False, chat_id=None, project_dir=None):
    """
    发送消息到项目群组

    Args:
        text: 消息文本
        mention: 是否 @用户（穿透静音）
        chat_id: 直接指定 chat_id（跳过从文件读取）
        project_dir: 项目目录（用于查找 group_chat_id.txt）
    """
    if chat_id is None:
        chat_id = get_chat_id(project_dir)

    token = _get_token()
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}

    if mention:
        content = json.dumps({
            'text': f'{text}\n\n<at user_id="{USER_OPEN_ID}">用户</at>'
        })
    else:
        content = json.dumps({'text': text})

    r = requests.post(
        f"{API_BASE}/im/v1/messages?receive_id_type=chat_id",
        headers=headers,
        json={'receive_id': chat_id, 'msg_type': 'text', 'content': content}
    )
    result = r.json()
    if result.get('code') != 0:
        raise RuntimeError(f"发送消息失败: {result}")
    return result['data']['message_id']


def create_task_plan_doc(title, folder_token="", project_dir=None):
    """创建 Task Plan 飞书文档"""
    token = _get_token()
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}

    r = requests.post(f"{API_BASE}/docx/v1/documents", headers=headers, json={
        'title': title,
        'folder_token': folder_token
    })
    data = r.json()
    if data.get('code') != 0:
        raise RuntimeError(f"创建文档失败: {data}")

    doc_id = data['data']['document']['document_id']

    if project_dir:
        with open(os.path.join(project_dir, 'task_plan_doc_id.txt'), 'w') as f:
            f.write(doc_id)

    return doc_id


def init_project(name, project_dir, description=""):
    """
    初始化新项目：创建群组 + Task Plan 文档

    返回 (chat_id, doc_id)
    """
    chat_id = create_group(name, description, project_dir)
    doc_id = create_task_plan_doc(f"{name} - Task Plan", project_dir=project_dir)

    # 发送启动通知
    send_group_message(
        f"🚀 项目启动：{name}\n\n"
        f"工作目录：{project_dir}\n"
        f"Task Plan：https://bytedance.feishu.cn/docx/{doc_id}\n\n"
        f"后续所有项目消息将在本群进行。",
        mention=True,
        chat_id=chat_id
    )
    return chat_id, doc_id


# ============================================================
# CLI 入口
# ============================================================
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="发送消息到项目飞书群组")
    parser.add_argument("message", help="消息内容")
    parser.add_argument("--mention", action="store_true", help="@用户（穿透静音）")
    parser.add_argument("--chat-id", help="直接指定 chat_id")
    parser.add_argument("--project-dir", help="项目目录（查找 group_chat_id.txt）")
    parser.add_argument("--init", metavar="NAME", help="初始化新项目群组")
    args = parser.parse_args()

    if args.init:
        chat_id, doc_id = init_project(args.init, args.project_dir or os.getcwd())
        print(f"群组: {chat_id}")
        print(f"文档: {doc_id}")
    else:
        msg_id = send_group_message(
            args.message, mention=args.mention,
            chat_id=args.chat_id, project_dir=args.project_dir
        )
        print(f"已发送: {msg_id}")
