import os
import json
import time
import shutil
import re
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime


def list_files(directory):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        if not dir_path.is_dir():
            return {"success": False, "error": f"路径不是目录: {directory}"}
        
        files = []
        for item in dir_path.iterdir():
            stat = item.stat()
            files.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            })
        
        files.sort(key=lambda x: (x["type"], x["name"]))
        
        return {
            "success": True,
            "directory": str(dir_path.absolute()),
            "count": len(files),
            "files": files
        }
    except PermissionError:
        return {"success": False, "error": "权限不足"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def rename_file(directory, old_name, new_name):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        
        old_path = dir_path / old_name
        new_path = dir_path / new_name
        
        if not old_path.exists():
            return {"success": False, "error": f"文件不存在: {old_name}"}
        
        if new_path.exists():
            return {"success": False, "error": f"目标文件名已存在: {new_name}"}
        
        old_path.rename(new_path)
        
        return {
            "success": True,
            "message": f"成功将 '{old_name}' 重命名为 '{new_name}'",
            "old_path": str(old_path),
            "new_path": str(new_path)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def delete_file(directory, filename):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        
        file_path = dir_path / filename
        
        if not file_path.exists():
            return {"success": False, "error": f"文件不存在: {filename}"}
        
        if file_path.is_dir():
            shutil.rmtree(file_path)
            return {
                "success": True,
                "message": f"成功删除目录: {filename}",
                "type": "directory"
            }
        else:
            file_path.unlink()
            return {
                "success": True,
                "message": f"成功删除文件: {filename}",
                "type": "file"
            }
    except PermissionError:
        return {"success": False, "error": "权限不足，无法删除"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_file(directory, filename, content=""):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        
        file_path = dir_path / filename
        
        if file_path.exists():
            return {"success": False, "error": f"文件已存在: {filename}"}
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        file_size = file_path.stat().st_size
        
        return {
            "success": True,
            "message": f"成功创建文件: {filename}",
            "path": str(file_path),
            "size": file_size,
            "lines": len(content.split('\n'))
        }
    except PermissionError:
        return {"success": False, "error": "权限不足"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def read_file(directory, filename):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        
        file_path = dir_path / filename
        
        if not file_path.exists():
            return {"success": False, "error": f"文件不存在: {filename}"}
        
        if not file_path.is_file():
            return {"success": False, "error": f"这不是一个文件: {filename}"}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        stat = file_path.stat()
        
        return {
            "success": True,
            "filename": filename,
            "path": str(file_path),
            "size": stat.st_size,
            "lines": len(content.split('\n')),
            "content": content
        }
    except PermissionError:
        return {"success": False, "error": "权限不足，无法读取"}
    except UnicodeDecodeError:
        return {"success": False, "error": "文件编码不支持UTF-8"}
    except Exception as e:
        return {"success": False, "error": str(e)}


LOG_FILE_PATH = Path("D:/chat-log/log.txt")


def search_chat_log(query):
    try:
        if not LOG_FILE_PATH.exists():
            return {
                "success": True,
                "message": "聊天记录文件不存在",
                "records": [],
                "count": 0
            }
        
        with open(LOG_FILE_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.strip():
            return {
                "success": True,
                "message": "聊天记录为空",
                "records": [],
                "count": 0
            }
        
        records = []
        current_entry = {}
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('[') and ']':
                if current_entry:
                    records.append(current_entry)
                parts = line[1:].split(']', 1)
                if len(parts) == 2:
                    timestamp = parts[0].strip()
                    content_part = parts[1].strip()
                    current_entry = {
                        "timestamp": timestamp,
                        "content": content_part
                    }
            elif current_entry:
                current_entry["content"] += "\n" + line
        
        if current_entry:
            records.append(current_entry)
        
        query_lower = query.lower()
        matched_records = []
        
        for record in records:
            if query_lower in record['content'].lower():
                matched_records.append(record)
        
        return {
            "success": True,
            "message": f"找到 {len(matched_records)} 条相关记录",
            "records": matched_records,
            "count": len(matched_records),
            "total_records": len(records)
        }
        
    except Exception as e:
        return {"success": False, "error": f"读取聊天记录失败: {str(e)}"}


def anythingllm_query(query):
    try:
        api_key = os.environ.get('ANYTHINGLLM_API_KEY', '')
        workspace_slug = os.environ.get('ANYTHINGLLM_WORKSPACE_SLUG', '')
        
        if not api_key or not workspace_slug:
            return {
                "success": False,
                "error": "缺少AnythingLLM配置，请检查.env文件中的ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG"
            }
        
        url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
        
        json_payload = json.dumps({"message": query}, ensure_ascii=False)
        
        curl_cmd = [
            'curl',
            '-X', 'POST',
            url,
            '-H', 'accept: application/json',
            '-H', f'Authorization: Bearer {api_key}',
            '-H', 'Content-Type: application/json; charset=utf-8',
            '-d', json_payload,
            '--max-time', '60',
            '-s'
        ]
        
        result = subprocess.run(
            curl_cmd,
            capture_output=True,
            timeout=65,
            text=False
        )
        
        try:
            response_text = result.stdout.decode('utf-8', errors='replace')
        except Exception:
            response_text = result.stdout.decode('latin-1', errors='replace')
        
        if result.returncode != 0:
            try:
                error_output = result.stderr.decode('utf-8', errors='replace')
            except Exception:
                error_output = result.stderr.decode('latin-1', errors='replace')
            return {
                "success": False,
                "error": f"Curl命令失败 (返回码: {result.returncode})",
                "details": error_output[:500] if error_output else "无详细错误信息"
            }
        
        if not response_text or not response_text.strip():
            return {
                "success": False,
                "error": "Empty response from AnythingLLM",
                "raw_response": "空响应"
            }
        
        try:
            response_data = json.loads(response_text)
        except json.JSONDecodeError as e:
            return {
                "success": False,
                "error": f"JSON解析失败: {str(e)}",
                "raw_response": response_text[:1000] if response_text else "无响应内容"
            }
        
        if isinstance(response_data, dict):
            if response_data.get('error'):
                return {
                    "success": False,
                    "error": response_data.get('error', '未知错误')
                }
            
            text_response = response_data.get('textResponse', '')
            sources = response_data.get('sources', [])
            
            return {
                "success": True,
                "message": "查询成功",
                "response": text_response,
                "sources": sources,
                "source_count": len(sources) if sources else 0
            }
        
        return {
            "success": True,
            "message": "查询完成",
            "response": str(response_data)[:2000]
        }
        
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "查询超时（超过60秒）"}
    except Exception as e:
        return {"success": False, "error": f"查询AnythingLLM失败: {str(e)}"}


SKILLS_DIR = Path(__file__).parent.parent / '.agents' / 'skills'


def parse_yaml_front_matter(content):
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not match:
        return None
    
    yaml_content = match.group(1)
    result = {}
    
    for line in yaml_content.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            result[key.strip()] = value.strip().strip('"\'')
    
    return result


def list_available_skills():
    try:
        if not SKILLS_DIR.exists():
            return {
                "success": False,
                "error": f"技能目录不存在: {SKILLS_DIR}"
            }
        
        skills = []
        
        for item in SKILLS_DIR.iterdir():
            if not item.is_dir():
                continue
            
            skill_file = item / 'SKILL.md'
            if not skill_file.exists():
                continue
            
            try:
                with open(skill_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                front_matter = parse_yaml_front_matter(content)
                
                if front_matter and 'name' in front_matter:
                    skills.append({
                        "name": front_matter.get('name', item.name),
                        "description": front_matter.get('description', '无描述')
                    })
            except Exception as e:
                continue
        
        return {
            "success": True,
            "skills": skills,
            "count": len(skills)
        }
        
    except Exception as e:
        return {"success": False, "error": f"读取技能列表失败: {str(e)}"}


def load_skill_content(skill_name):
    try:
        if not SKILLS_DIR.exists():
            return {
                "success": False,
                "error": f"技能目录不存在: {SKILLS_DIR}"
            }
        
        skill_dir = SKILLS_DIR / skill_name
        if not skill_dir.exists():
            return {
                "success": False,
                "error": f"技能不存在: {skill_name}"
            }
        
        skill_file = skill_dir / 'SKILL.md'
        if not skill_file.exists():
            return {
                "success": False,
                "error": f"技能文件不存在: {skill_name}/SKILL.md"
            }
        
        with open(skill_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                body_content = parts[2].strip()
            else:
                body_content = content
        else:
            body_content = content
        
        return {
            "success": True,
            "skill_name": skill_name,
            "content": body_content
        }
        
    except Exception as e:
        return {"success": False, "error": f"加载技能内容失败: {str(e)}"}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录下的所有文件和子目录，包括它们的基本属性（类型、大小、修改时间）",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要查看的目录路径"
                    }
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rename_file",
            "description": "重命名指定目录下的文件或目录",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "old_name": {
                        "type": "string",
                        "description": "要重命名的文件或目录的原名称"
                    },
                    "new_name": {
                        "type": "string",
                        "description": "新的名称"
                    }
                },
                "required": ["directory", "old_name", "new_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "删除指定目录下的文件或目录",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "要删除的文件或目录的名称"
                    }
                },
                "required": ["directory", "filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "在指定目录下创建新文件并写入内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要创建文件的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "新文件的名称"
                    },
                    "content": {
                        "type": "string",
                        "description": "要写入文件的内容"
                    }
                },
                "required": ["directory", "filename", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取指定目录下文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "要读取的文件名称"
                    }
                },
                "required": ["directory", "filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_chat_log",
            "description": "搜索聊天历史记录。当用户输入以'/search'开头，或者用户表达想要查找聊天历史时调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词，用于在聊天记录中查找相关内容"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "anythingllm_query",
            "description": "查询AnythingLLM文档仓库。当用户提到'文档仓库'、'文件仓库'、'仓库'、'文档库'、'知识库'、'搜索文档'、'查找资料'、'查询知识'等意图时，或者用户询问关于项目文档、技术规范、操作手册等内容时调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "要查询的问题或关键词，用于在文档仓库中搜索相关内容"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_available_skills",
            "description": "列出所有可用的技能。当用户需要使用特定技能完成任务，或者询问有哪些可用技能时调用此工具。每个技能都有name和description字段。",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "load_skill_content",
            "description": "加载指定技能的完整内容。当需要使用某个技能时，先调用此工具获取技能的完整说明和执行指南。",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {
                        "type": "string",
                        "description": "技能名称，用于指定要加载的技能"
                    }
                },
                "required": ["skill_name"]
            }
        }
    }
]


class ConversationManager:
    def __init__(self, max_turns=5, max_tokens=3000, extract_interval=5):
        self.messages = []
        self.max_turns = max_turns
        self.max_tokens = max_tokens
        self.turn_count = 0
        self.total_summarizations = 0
        self.extract_interval = extract_interval
        self.total_extractions = 0
        self.current_skill = None
        
    def add_user_message(self, content):
        self.messages.append({"role": "user", "content": content})
        self.turn_count += 1
        
    def add_assistant_message(self, content):
        self.messages.append({"role": "assistant", "content": content})
        
    def get_messages(self):
        return self.messages
    
    def get_turn_count(self):
        return self.turn_count
    
    def get_token_estimate(self):
        total_chars = sum(len(msg['content']) for msg in self.messages if 'content' in msg)
        return total_chars // 4
    
    def should_summarize(self):
        if self.turn_count > self.max_turns:
            return True, f"对话轮次超过{self.max_turns}轮"
        if self.get_token_estimate() > self.max_tokens:
            return True, f"预估token超过{self.max_tokens}"
        return False, ""
    
    def should_extract_key_info(self):
        if self.turn_count > 0 and self.turn_count % self.extract_interval == 0:
            return True
        return False
    
    def clear(self):
        self.messages = []
        self.turn_count = 0
        self.current_skill = None


def load_env():
    env_path = Path(__file__).parent.parent / '.env'
    env_vars = {}
    
    if not env_path.exists():
        print(f"错误: 找不到.env文件: {env_path}")
        print("请复制env.example为.env并填写配置")
        return None
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                if '#' in line:
                    line = line.split('#')[0]
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    for key, value in env_vars.items():
        if key.startswith('ANTYHING'):
            os.environ['ANYTHINGLLM_API_KEY'] = value
        elif 'WORKSPACE_SLUG' in key:
            os.environ['ANYTHINGLLM_WORKSPACE_SLUG'] = value
        else:
            os.environ[key] = value
    
    return env_vars


def execute_tool(tool_call):
    function_name = tool_call['function']['name']
    arguments = json.loads(tool_call['function']['arguments'])
    
    if function_name == 'list_files':
        return list_files(**arguments)
    elif function_name == 'rename_file':
        return rename_file(**arguments)
    elif function_name == 'delete_file':
        return delete_file(**arguments)
    elif function_name == 'create_file':
        return create_file(**arguments)
    elif function_name == 'read_file':
        return read_file(**arguments)
    elif function_name == 'search_chat_log':
        return search_chat_log(**arguments)
    elif function_name == 'anythingllm_query':
        return anythingllm_query(**arguments)
    elif function_name == 'list_available_skills':
        return list_available_skills()
    elif function_name == 'load_skill_content':
        return load_skill_content(**arguments)
    else:
        return {"success": False, "error": f"未知工具: {function_name}"}


def call_llm(base_url, api_key, model, messages, tools=None, timeout=60):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    data = {
        'model': model,
        'messages': messages,
        'max_tokens': 2000
    }
    
    if tools:
        data['tools'] = tools
        data['tool_choice'] = "auto"
    
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result, None
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if e.fp else ""
        return None, f"HTTP错误 {e.code}: {error_body}"
    except urllib.error.URLError as e:
        return None, f"网络错误: {e.reason}"
    except Exception as e:
        return None, f"错误: {str(e)}"


def call_summarize_llm(base_url, api_key, model, conversation_history, timeout=120):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    history_text = "\n\n".join([
        f"{msg['role']}: {msg['content']}" 
        for msg in conversation_history
    ])
    
    messages = [
        {"role": "system", "content": "你是一个对话总结专家。请将以下对话历史进行压缩总结。保留核心主题和关键信息。"},
        {"role": "user", "content": history_text}
    ]
    
    data = {
        'model': model,
        'messages': messages,
        'max_tokens': 1500,
        'temperature': 0.5
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result, None
    except Exception as e:
        return None, f"总结失败: {str(e)}"


def call_extract_key_info_llm(base_url, api_key, model, conversation_history, timeout=120):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    history_text = "\n\n".join([
        f"{msg['role']}: {msg['content']}" 
        for msg in conversation_history
    ])
    
    messages = [
        {"role": "system", "content": "你是一个信息提取专家。请从对话历史中提取关键信息（Who、What、When、Where、Why）。"},
        {"role": "user", "content": history_text}
    ]
    
    data = {
        'model': model,
        'messages': messages,
        'max_tokens': 1500,
        'temperature': 0.3
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result, None
    except Exception as e:
        return None, f"关键信息提取失败: {str(e)}"


def extract_and_save_key_info(conv_manager, base_url, api_key, model, timeout=120):
    print("\n🔍 检测到需要提取关键信息...")
    
    all_messages = conv_manager.get_messages()
    
    if len(all_messages) <= 2:
        return False
    
    result, error = call_extract_key_info_llm(base_url, api_key, model, all_messages, timeout)
    
    if error or not result:
        return False
    
    try:
        key_info_content = result['choices'][0]['message']['content']
        
        try:
            LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        except Exception:
            return False
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            with open(LOG_FILE_PATH, 'a', encoding='utf-8') as f:
                f.write(f"\n[{current_time}] === 第{conv_manager.get_turn_count()}轮对话关键信息 ===\n")
                f.write(key_info_content)
                f.write("\n")
        except Exception:
            return False
        
        conv_manager.total_extractions += 1
        print("✅ 关键信息提取完成!")
        return True
    
    except Exception:
        return False


def summarize_conversation(conv_manager, base_url, api_key, model, timeout=120):
    print("\n🔄 检测到需要压缩对话历史...")
    
    all_messages = conv_manager.get_messages()
    
    if len(all_messages) <= 2:
        return False
    
    split_point = int(len(all_messages) * 0.7)
    
    old_messages = all_messages[:split_point]
    recent_messages = all_messages[split_point:]
    
    print(f"📊 压缩: 前{len(old_messages)}条 → 总结，后{len(recent_messages)}条 → 保留")
    
    summary_result, error = call_summarize_llm(base_url, api_key, model, old_messages, timeout)
    
    if error or not summary_result:
        return False
    
    try:
        summary_content = summary_result['choices'][0]['message']['content']
        
        summary_message = {
            "role": "system",
            "content": f"[对话历史总结]\n{summary_content}"
        }
        
        conv_manager.messages = [summary_message] + recent_messages
        conv_manager.turn_count = len(recent_messages) // 2
        conv_manager.total_summarizations += 1
        
        print("✅ 总结完成!")
        return True
        
    except Exception:
        return False


def build_system_prompt_with_skills():
    skills_result = list_available_skills()
    
    skills_info = ""
    if skills_result.get('success') and skills_result.get('skills'):
        skills_json = json.dumps({"skills": skills_result['skills']}, ensure_ascii=False, indent=2)
        skills_info = f"\n\n## 可用技能列表\n\n当你需要完成特定任务时，应先调用list_available_skills查看可用技能，然后使用load_skill_content加载所需技能的完整内容。\n\n当前可用技能：\n{skills_json}"
    elif skills_result.get('success'):
        skills_info = "\n\n## 可用技能列表\n\n当前没有可用技能。"
    else:
        skills_info = ""
    
    base_prompt = f"""你是一个智能助手，具有强大的文件操作能力、聊天历史搜索能力和文档仓库查询能力。

1. 文件操作：查看、重命名、删除、创建、读取文件
2. 聊天历史搜索：搜索之前的对话记录
3. 文档仓库查询：查询AnythingLLM文档知识库

当前工作目录是项目根目录下的practice06。{skills_info}

请始终用中文回复，并确保操作安全。"""
    
    return base_prompt


def print_welcome():
    print("=" * 70)
    print(" " * 20 + "🛠️  AI 技能助手 (多技能集成版)")
    print("=" * 70)
    print("\n📌 可用功能:")
    print("   • 文件操作: list_files, rename_file, delete_file, create_file, read_file")
    print("   • 聊天记录: search_chat_log 搜索历史")
    print("   • 文档仓库: anythingllm_query 查询AnythingLLM")
    print("   • 技能系统: list_available_skills, load_skill_content")
    print("\n📌 使用说明:")
    print("   • 输入你的需求，按回车发送")
    print("   • 输入 '/search 关键词' 搜索聊天历史")
    print("   • 输入 'quit' 退出程序")
    print("   • 输入 'clear' 清空对话历史")
    print("   • 输入 'status' 查看当前状态")
    print("-" * 70)


def main():
    print_welcome()
    
    env_vars = load_env()
    if not env_vars:
        return
    
    base_url = env_vars.get('BASE_URL')
    api_key = env_vars.get('API_KEY')
    model = env_vars.get('MODEL')
    timeout = int(env_vars.get('TIMEOUT', 60))
    
    if not all([base_url, api_key, model]):
        print("错误: 缺少必要的配置项")
        print("请确保.env文件中包含: BASE_URL, API_KEY, MODEL")
        return
    
    print(f"\n✓ 配置加载成功")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model}")
    print(f"  技能目录: {SKILLS_DIR}")
    print("-" * 70)
    
    skills_result = list_available_skills()
    if skills_result.get('success'):
        print(f"📦 检测到 {skills_result.get('count', 0)} 个可用技能:")
        for skill in skills_result.get('skills', []):
            print(f"   • {skill['name']}: {skill['description']}")
    print("-" * 70)
    
    conv_manager = ConversationManager(max_turns=5, max_tokens=3000, extract_interval=5)
    
    system_prompt = build_system_prompt_with_skills()
    system_message = {"role": "system", "content": system_prompt}
    conv_manager.messages.append(system_message)
    
    try:
        while True:
            try:
                user_input = input("\n👤 你: ").strip()
            except KeyboardInterrupt:
                print("\n\n👋 再见！")
                break
            
            if not user_input:
                print("⚠️  请输入内容")
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！感谢使用")
                break
            
            if user_input.lower() == 'clear':
                conv_manager.clear()
                system_prompt = build_system_prompt_with_skills()
                conv_manager.messages.append({"role": "system", "content": system_prompt})
                print("✓ 对话历史已清空")
                continue
            
            if user_input.lower() == 'status':
                print(f"\n📊 当前状态:")
                print(f"   对话轮次: {conv_manager.get_turn_count()}")
                print(f"   预估Token: {conv_manager.get_token_estimate()}")
                print(f"   累计压缩: {conv_manager.total_summarizations}次")
                print(f"   累计提取: {conv_manager.total_extractions}次")
                print(f"   当前技能: {conv_manager.current_skill or '无'}")
                continue
            
            if user_input.startswith('/search '):
                query = user_input[8:].strip()
                if query:
                    print(f"\n🔍 搜索聊天记录: {query}")
                    result = search_chat_log(query)
                    print(f"   结果: {result.get('message', '')}")
                    print(f"   找到 {result.get('count', 0)} 条记录")
                continue
            
            conv_manager.add_user_message(user_input)
            
            should_extract = conv_manager.should_extract_key_info()
            if should_extract:
                extract_and_save_key_info(conv_manager, base_url, api_key, model, timeout)
            
            should_sum, reason = conv_manager.should_summarize()
            if should_sum:
                print(f"\n💡 {reason}，触发智能压缩...")
                success = summarize_conversation(conv_manager, base_url, api_key, model, timeout)
                if not success:
                    print("   压缩失败，继续当前对话")
            
            step_count = 0
            max_steps = 10
            
            while step_count < max_steps:
                step_count += 1
                
                print("\n⏳ 正在思考...")
                
                response, error = call_llm(
                    base_url, api_key, model, 
                    conv_manager.messages, TOOLS, timeout
                )
                
                if error:
                    print(f"\n❌ 请求失败: {error}")
                    if conv_manager.messages[-1]['role'] == 'user':
                        conv_manager.messages.pop()
                        conv_manager.turn_count -= 1
                    break
                
                assistant_message = response['choices'][0]['message']
                conv_manager.messages.append(assistant_message)
                
                if 'tool_calls' not in assistant_message:
                    print(f"\n🤖 AI: {assistant_message['content']}")
                    break
                
                print(f"\n🔧 检测到工具调用...")
                
                for tool_call in assistant_message['tool_calls']:
                    function_name = tool_call['function']['name']
                    arguments = json.loads(tool_call['function']['arguments'])
                    
                    if function_name == 'list_available_skills':
                        print(f"\n📦 执行工具: {function_name}")
                        result = execute_tool(tool_call)
                        if result.get('success'):
                            skills = result.get('skills', [])
                            print(f"   找到 {len(skills)} 个技能:")
                            for skill in skills:
                                print(f"   • {skill['name']}: {skill['description']}")
                            conv_manager.current_skill = None
                        else:
                            print(f"   错误: {result.get('error')}")
                        
                        conv_manager.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call['id'],
                            "content": json.dumps(result, ensure_ascii=False)
                        })
                        continue
                    
                    if function_name == 'load_skill_content':
                        skill_name = arguments.get('skill_name', '')
                        print(f"\n📦 执行工具: {function_name}")
                        print(f"   加载技能: {skill_name}")
                        result = execute_tool(tool_call)
                        if result.get('success'):
                            print(f"   ✅ 技能内容已加载")
                            print(f"   内容预览: {result.get('content', '')[:200]}...")
                            conv_manager.current_skill = skill_name
                        else:
                            print(f"   错误: {result.get('error')}")
                        
                        conv_manager.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call['id'],
                            "content": json.dumps(result, ensure_ascii=False)
                        })
                        continue
                    
                    if function_name == 'anythingllm_query':
                        query = arguments.get('query', '')
                        print(f"\n📦 执行工具: {function_name}")
                        print(f"   查询: {query}")
                        result = execute_tool(tool_call)
                        if result.get('success'):
                            print(f"   结果: {result.get('message', '成功')}")
                        else:
                            print(f"   错误: {result.get('error', '未知错误')}")
                        
                        conv_manager.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call['id'],
                            "content": json.dumps(result, ensure_ascii=False)
                        })
                        continue
                    
                    print(f"\n📦 执行工具: {function_name}")
                    print(f"   参数: {json.dumps(arguments, ensure_ascii=False)[:100]}...")
                    
                    result = execute_tool(tool_call)
                    print(f"   结果: {'成功' if result.get('success') else '失败'}")
                    
                    conv_manager.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call['id'],
                        "content": json.dumps(result, ensure_ascii=False)
                    })
            
            if step_count >= max_steps:
                print("\n⚠️  达到最大迭代次数，自动结束")
    
    except KeyboardInterrupt:
        print("\n\n👋 程序已退出")
    
    print("\n" + "=" * 70)
    print("📝 会话统计:")
    print(f"   总对话轮次: {conv_manager.get_turn_count()}")
    print(f"   累计压缩: {conv_manager.total_summarizations}次")
    print(f"   累计提取: {conv_manager.total_extractions}次")
    print("=" * 70)


if __name__ == '__main__':
    main()