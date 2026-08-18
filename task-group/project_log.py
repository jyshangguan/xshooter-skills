#!/usr/bin/env python3
"""
project_log.py — 项目级日志模块，自动发送到飞书群组

所有项目相关的状态、进度、错误都必须通过这个模块发送。
读取项目目录下的 group_chat_id.txt 获取群组 ID。

使用方式:
  import sys
  sys.path.insert(0, '/home/shangguan/Works/hermes/eso/skills/xshooter-skills/task-group')
  import project_log
  
  # 设置项目目录（可选，默认从当前目录向上查找）
  project_log.set_project_dir('/path/to/project')
  
  # 发送消息
  project_log.log("开始处理...")
  project_log.log("完成！", mention=True)  # @用户
"""
import os
import sys
import json
import requests
from datetime import datetime
from typing import Optional

USER_OPEN_ID = "ou_5fca9ec21026f30285363da1286ecfc9"
API_BASE = "https://open.feishu.cn/open-apis"
ENV_FILE = os.path.expanduser("~/.hermes/.env")

_project_dir = None
_chat_id = None
_verbose = True


def _load_env():
    """加载飞书凭证"""
    env = {}
    with open(ENV_FILE) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                env[k] = v
    return env


def _get_token():
    """获取飞书 token"""
    env = _load_env()
    r = requests.post(f"{API_BASE}/auth/v3/tenant_access_token/internal",
                      json={'app_id': env['FEISHU_APP_ID'],
                            'app_secret': env['FEISHU_APP_SECRET']})
    return r.json()['tenant_access_token']


def set_project_dir(path: str):
    """设置项目目录，读取群组 ID"""
    global _project_dir, _chat_id
    _project_dir = os.path.abspath(path)
    id_file = os.path.join(_project_dir, 'group_chat_id.txt')
    if os.path.exists(id_file):
        with open(id_file) as f:
            _chat_id = f.read().strip()
        if _verbose:
            print(f"[project_log] 已绑定群组: {_chat_id}")
    else:
        if _verbose:
            print(f"[project_log] 警告: 未找到 {id_file}，消息不会发送到群组")


def _find_project_dir():
    """从当前目录向上查找 group_chat_id.txt"""
    global _project_dir
    if _project_dir:
        return _project_dir
    
    cwd = os.getcwd()
    for parent in [cwd] + [os.path.dirname(cwd) for _ in range(10)]:
        if os.path.exists(os.path.join(parent, 'group_chat_id.txt')):
            set_project_dir(parent)
            return parent
    return None


def log(msg: str, mention: bool = False, verbose: bool = True):
    """
    发送日志消息到控制台和飞书群组
    
    Args:
        msg: 消息文本
        mention: 是否 @用户（用于重要消息）
        verbose: 是否在控制台打印
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # 控制台输出
    if verbose:
        prefix = "🔔" if mention else "📝"
        print(f"[{timestamp}] {prefix} {msg}")
    
    # 飞书群组
    project_dir = _find_project_dir()
    if not project_dir:
        return
    
    id_file = os.path.join(project_dir, 'group_chat_id.txt')
    if not os.path.exists(id_file):
        return
    
    with open(id_file) as f:
        chat_id = f.read().strip()
    
    if not chat_id:
        return
    
    try:
        token = _get_token()
        headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
        
        if mention:
            content = json.dumps({
                'text': f'[{timestamp}] {msg}\n\n<at user_id="{USER_OPEN_ID}">用户</at>'
            })
        else:
            content = json.dumps({
                'text': f'[{timestamp}] {msg}'
            })
        
        r = requests.post(
            f"{API_BASE}/im/v1/messages?receive_id_type=chat_id",
            headers=headers,
            json={'receive_id': chat_id, 'msg_type': 'text', 'content': content}
        )
        result = r.json()
        
        if result.get('code') != 0:
            print(f"[project_log] 发送失败: {result.get('msg', 'unknown error')}")
    except Exception as e:
        print(f"[project_log] 发送异常: {e}")


def log_stage(stage_num: int, stage_name: str, status: str, detail: str = ""):
    """
    格式化阶段日志
    
    Args:
        stage_num: 阶段编号
        stage_name: 阶段名称
        status: 状态 (start/done/failed)
        detail: 额外信息
    """
    icons = {'start': '▶️', 'done': '✅', 'failed': '❌', 'skip': '⏭️'}
    icon = icons.get(status, '📝')
    msg = f"{icon} Stage {stage_num}: {stage_name}"
    if detail:
        msg += f"\n{detail}"
    
    mention = (status == 'failed')
    log(msg, mention=mention)


def log_progress(current: int, total: int, message: str = ""):
    """
    进度日志
    
    Args:
        current: 当前进度
        total: 总数
        message: 额外信息
    """
    pct = int(100 * current / total) if total > 0 else 0
    msg = f"进度: {current}/{total} ({pct}%)"
    if message:
        msg += f" - {message}"
    log(msg)


def log_error(error_msg: str, context: str = ""):
    """
    错误日志（自动 @用户）
    
    Args:
        error_msg: 错误信息
        context: 上下文
    """
    msg = f"❌ 错误: {error_msg}"
    if context:
        msg = f"{context}\n{msg}"
    log(msg, mention=True)


def log_completion(summary: str):
    """
    完成日志（自动 @用户）
    
    Args:
        summary: 完成总结
    """
    log(f"🎉 任务完成\n{summary}", mention=True)


# 便捷函数
start = lambda msg: log(f"▶️ {msg}")
done = lambda msg: log(f"✅ {msg}")
failed = lambda msg: log(f"❌ {msg}", mention=True)
info = lambda msg: log(msg)
warn = lambda msg: log(f"⚠️ {msg}", mention=True)


if __name__ == "__main__":
    # 测试
    if len(sys.argv) < 2:
        print("Usage: python3 project_log.py <message> [--mention]")
        sys.exit(1)
    
    msg = sys.argv[1]
    mention = '--mention' in sys.argv
    
    # 尝试从命令行参数读取项目目录
    if '--project-dir' in sys.argv:
        idx = sys.argv.index('--project-dir')
        if idx + 1 < len(sys.argv):
            set_project_dir(sys.argv[idx + 1])
    
    log(msg, mention=mention)
