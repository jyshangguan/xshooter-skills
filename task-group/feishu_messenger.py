#!/usr/bin/env python3
"""
feishu_messenger.py - 飞书消息统一模块

集中管理所有飞书群组、文档、消息相关操作。
其他脚本只需调用这个模块的函数即可。

主要功能：
- 创建群组并保存 chat_id
- 创建文档并保存 doc_id
- 发送消息到群组（支持 @用户）
- 读取项目配置（自动查找 group_chat_id.txt）

使用方法：
    import sys
    sys.path.insert(0, '/path/to/skills/task-group')
    from feishu_messenger import FeishuMessenger
    
    # 自动查找 group_chat_id.txt
    messenger = FeishuMessenger()
    
    # 或指定项目目录
    messenger = FeishuMessenger('/path/to/project')
    
    # 发送消息
    messenger.send("任务完成")
    messenger.send("需要您确认", mention=True)
    
    # 便捷函数
    messenger.log_stage_start(0, "下载数据")
    messenger.log_stage_done(0, "下载数据")
    messenger.log_stage_failed(0, "下载数据", "网络连接失败")
"""

import json
import os
import sys
import time
import requests
from datetime import datetime


class FeishuMessenger:
    """飞书消息发送器"""
    
    API_BASE = "https://open.feishu.cn/open-apis"
    USER_OPEN_ID = "ou_5fca9ec21026f30285363da1286ecfc9"
    
    def __init__(self, project_dir=None):
        """
        初始化消息发送器
        
        Args:
            project_dir: 项目目录路径。如果为 None，会自动向上查找 group_chat_id.txt
        """
        self.project_dir = project_dir
        self.chat_id = None
        self.doc_id = None
        self._token = None
        self._token_expires = 0
        
        if project_dir:
            self._load_config()
        else:
            self._auto_find_config()
    
    def _load_env(self):
        """加载飞书凭证"""
        env = {}
        env_file = os.path.expanduser("~/.hermes/.env")
        if os.path.exists(env_file):
            with open(env_file) as f:
                for line in f:
                    if '=' in line and not line.startswith('#'):
                        k, v = line.strip().split('=', 1)
                        env[k] = v
        return env
    
    def _get_token(self):
        """获取或刷新 token"""
        now = time.time()
        if self._token and now < self._token_expires:
            return self._token
        
        env = self._load_env()
        resp = requests.post(
            f"{self.API_BASE}/auth/v3/tenant_access_token/internal",
            json={
                'app_id': env['FEISHU_APP_ID'],
                'app_secret': env['FEISHU_APP_SECRET']
            },
            timeout=10
        )
        data = resp.json()
        self._token = data['tenant_access_token']
        self._token_expires = now + data.get('expire', 7200) - 300  # 提前5分钟刷新
        return self._token
    
    def _auto_find_config(self):
        """自动向上查找 group_chat_id.txt"""
        cwd = os.getcwd()
        for _ in range(10):  # 最多向上查找10层
            chat_id_file = os.path.join(cwd, 'group_chat_id.txt')
            if os.path.exists(chat_id_file):
                self.project_dir = cwd
                self._load_config()
                return
            parent = os.path.dirname(cwd)
            if parent == cwd:
                break
            cwd = parent
    
    def _load_config(self):
        """从项目目录加载配置"""
        if not self.project_dir:
            return
        
        chat_id_file = os.path.join(self.project_dir, 'group_chat_id.txt')
        if os.path.exists(chat_id_file):
            with open(chat_id_file) as f:
                self.chat_id = f.read().strip()
        
        doc_id_file = os.path.join(self.project_dir, 'task_plan_doc_id.txt')
        if os.path.exists(doc_id_file):
            with open(doc_id_file) as f:
                self.doc_id = f.read().strip()
    
    def create_group(self, name, description="", project_dir=None):
        """
        创建飞书群组
        
        Args:
            name: 群组名称
            description: 群组描述
            project_dir: 项目目录（保存 chat_id）
            
        Returns:
            chat_id: 群组 ID
        """
        if project_dir:
            self.project_dir = project_dir
        
        token = self._get_token()
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        resp = requests.post(
            f"{self.API_BASE}/im/v1/chats",
            headers=headers,
            json={
                'name': name,
                'description': description,
                'chat_type': 'private',
                'user_id_list': [self.USER_OPEN_ID]
            },
            timeout=30
        )
        data = resp.json()
        
        if data.get('code') != 0:
            raise RuntimeError(f"创建群组失败: {data}")
        
        chat_id = data['data']['chat_id']
        
        # 保存到项目目录
        if self.project_dir:
            os.makedirs(self.project_dir, exist_ok=True)
            chat_id_file = os.path.join(self.project_dir, 'group_chat_id.txt')
            with open(chat_id_file, 'w') as f:
                f.write(chat_id + '\n')
        
        self.chat_id = chat_id
        return chat_id
    
    def create_doc(self, title, folder_token="", project_dir=None):
        """
        创建飞书文档
        
        Args:
            title: 文档标题
            folder_token: 文件夹 token（可选）
            project_dir: 项目目录（保存 doc_id）
            
        Returns:
            doc_id: 文档 ID
        """
        if project_dir:
            self.project_dir = project_dir
        
        token = self._get_token()
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        resp = requests.post(
            f"{self.API_BASE}/docx/v1/documents",
            headers=headers,
            json={
                'title': title,
                'folder_token': folder_token
            },
            timeout=30
        )
        data = resp.json()
        
        if data.get('code') != 0:
            raise RuntimeError(f"创建文档失败: {data}")
        
        doc_id = data['data']['document']['document_id']
        
        # 保存到项目目录
        if self.project_dir:
            os.makedirs(self.project_dir, exist_ok=True)
            doc_id_file = os.path.join(self.project_dir, 'task_plan_doc_id.txt')
            with open(doc_id_file, 'w') as f:
                f.write(doc_id + '\n')
        
        self.doc_id = doc_id
        return doc_id
    
    def send(self, text, mention=False, chat_id=None):
        """
        发送消息到群组
        
        Args:
            text: 消息文本
            mention: 是否 @用户
            chat_id: 群组 ID（默认使用配置中的 chat_id）
            
        Returns:
            message_id: 消息 ID
        """
        chat_id = chat_id or self.chat_id
        if not chat_id:
            print(f"⚠️  未配置 chat_id，消息未发送: {text}")
            return None
        
        token = self._get_token()
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        # 添加时间戳
        timestamp = datetime.now().strftime("%H:%M:%S")
        content = f"[{timestamp}] {text}"
        
        # 添加 @mention
        if mention:
            content += f'\n\n<at user_id="{self.USER_OPEN_ID}"></at>'
        
        resp = requests.post(
            f"{self.API_BASE}/im/v1/messages?receive_id_type=chat_id",
            headers=headers,
            json={
                'receive_id': chat_id,
                'msg_type': 'text',
                'content': json.dumps({'text': content})
            },
            timeout=10
        )
        data = resp.json()
        
        if data.get('code') != 0:
            print(f"⚠️  发送消息失败: {data}")
            return None
        
        return data['data']['message_id']
    
    def log_stage_start(self, stage_num, stage_name):
        """记录阶段开始"""
        self.send(f"▶️ Stage {stage_num}: {stage_name} 开始")
    
    def log_stage_done(self, stage_num, stage_name, detail=""):
        """记录阶段完成"""
        msg = f"✅ Stage {stage_num}: {stage_name} 完成"
        if detail:
            msg += f"\n{detail}"
        self.send(msg)
    
    def log_stage_failed(self, stage_num, stage_name, error_msg=""):
        """记录阶段失败"""
        msg = f"❌ Stage {stage_num}: {stage_name} 失败"
        if error_msg:
            msg += f"\n{error_msg}"
        self.send(msg, mention=True)
    
    def log_summary(self, total, done, failed, blocked):
        """记录总结"""
        msg = f"📊 处理完成: {done}/{total} 成功"
        if failed:
            msg += f", {failed} 失败"
        if blocked:
            msg += f", {blocked} 阻塞"
        
        mention = failed > 0 or blocked > 0
        self.send(msg, mention=mention)
    
    def init_project(self, project_name, project_dir):
        """
        初始化新项目（创建群组 + 文档）
        
        Args:
            project_name: 项目名称
            project_dir: 项目目录
            
        Returns:
            (chat_id, doc_id): 群组 ID 和文档 ID
        """
        self.project_dir = project_dir
        
        # 创建群组
        chat_id = self.create_group(project_name, project_dir=project_dir)
        
        # 创建文档
        doc_id = self.create_doc(f"{project_name} - Task Plan", project_dir=project_dir)
        
        # 发送初始化消息
        self.send(f"🚀 项目 {project_name} 已启动")
        self.send(f"📋 Task Plan: https://bytedance.feishu.cn/docx/{doc_id}")
        
        return chat_id, doc_id


# 便捷函数（向后兼容）
def send_to_group(chat_id, text, mention=False):
    """兼容旧代码的便捷函数"""
    messenger = FeishuMessenger()
    messenger.chat_id = chat_id
    return messenger.send(text, mention=mention)
