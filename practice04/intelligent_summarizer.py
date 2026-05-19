import os
import json
import time
import shutil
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
    }
]


class ConversationManager:
    def __init__(self, max_turns=5, max_tokens=3000):
        self.messages = []
        self.max_turns = max_turns
        self.max_tokens = max_tokens
        self.turn_count = 0
        self.total_summarizations = 0
        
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
    
    def clear(self):
        self.messages = []
        self.turn_count = 0


SYSTEM_PROMPT = """你是一个智能文件管理助手，具有强大的文件操作能力。你可以帮助用户：
1. 查看目录内容和文件属性
2. 重命名文件和目录
3. 删除文件和目录
4. 创建新文件并写入内容
5. 读取文件内容

你可以使用的工具：
- list_files: 列出目录下的文件
- rename_file: 重命名文件
- delete_file: 删除文件
- create_file: 创建文件
- read_file: 读取文件内容

当用户提出文件操作请求时，你应该：
1. 理解用户的意图
2. 选择合适的工具
3. 提供清晰的反馈和结果

当前工作目录是项目根目录下的practice04。

请始终用中文回复，并确保操作安全。"""


SUMMARIZE_PROMPT = """你是一个对话总结专家。请将以下对话历史进行压缩总结。

要求：
1. 保留对话的核心主题和关键信息
2. 压缩前70%的内容，保留最后30%的原文
3. 用简洁的语言总结每个阶段的主要内容
4. 保留重要的操作结果和决定
5. 总结后的内容应该保留对话的逻辑连贯性

对话历史："""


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
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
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
        {"role": "system", "content": SUMMARIZE_PROMPT},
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


def summarize_conversation(conv_manager, base_url, api_key, model, timeout=120):
    print("\n🔄 检测到需要压缩对话历史...")
    print(f"   当前轮次: {conv_manager.get_turn_count()}")
    print(f"   预估Token: {conv_manager.get_token_estimate()}")
    print("   正在调用LLM进行总结...")
    
    all_messages = conv_manager.get_messages()
    
    if len(all_messages) <= 2:
        print("   对话历史太少，无需总结")
        return False
    
    split_point = int(len(all_messages) * 0.7)
    
    old_messages = all_messages[:split_point]
    recent_messages = all_messages[split_point:]
    
    print(f"\n📊 压缩策略:")
    print(f"   • 总消息数: {len(all_messages)}")
    print(f"   • 前70% ({len(old_messages)}条) → 压缩为总结")
    print(f"   • 后30% ({len(recent_messages)}条) → 保留原文")
    
    print("\n⏳ 正在生成总结...")
    
    summary_result, error = call_summarize_llm(base_url, api_key, model, old_messages, timeout)
    
    if error or not summary_result:
        print(f"   ❌ 总结失败: {error}")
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
        
        print("\n✅ 总结完成!")
        print(f"   总结长度: {len(summary_content)}字符")
        print(f"   原始消息: {len(old_messages)}条")
        print(f"   保留消息: {len(recent_messages)}条")
        print(f"   累计压缩次数: {conv_manager.total_summarizations}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 处理总结结果失败: {str(e)}")
        return False


def print_welcome():
    print("=" * 70)
    print(" " * 20 + "🛠️  AI 工具调用助手 (智能压缩版)")
    print("=" * 70)
    print("\n📌 可用功能:")
    print("   • 工具调用: list_files, rename_file, delete_file, create_file, read_file")
    print("   • 智能压缩: 对话超过5轮或超过3000token时自动压缩")
    print("   • 压缩策略: 前70%压缩为总结，后30%保留原文")
    print("\n📌 使用说明:")
    print("   • 输入你的需求，按回车发送")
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
    print(f"  压缩阈值: 5轮或3000token")
    print("-" * 70)
    
    conv_manager = ConversationManager(max_turns=5, max_tokens=3000)
    
    system_message = {"role": "system", "content": SYSTEM_PROMPT}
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
                conv_manager.messages.append({"role": "system", "content": SYSTEM_PROMPT})
                print("✓ 对话历史已清空")
                continue
            
            if user_input.lower() == 'status':
                print(f"\n📊 当前状态:")
                print(f"   对话轮次: {conv_manager.get_turn_count()}")
                print(f"   预估Token: {conv_manager.get_token_estimate()}")
                print(f"   累计压缩: {conv_manager.total_summarizations}次")
                print(f"   总消息数: {len(conv_manager.messages)}")
                continue
            
            conv_manager.add_user_message(user_input)
            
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
                    
                    print(f"\n📦 执行工具: {function_name}")
                    print(f"   参数: {json.dumps(arguments, ensure_ascii=False)}")
                    
                    result = execute_tool(tool_call)
                    
                    print(f"   结果: {json.dumps(result, ensure_ascii=False, indent=2)[:200]}...")
                    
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
    if conv_manager.total_summarizations > 0:
        print(f"📝 本次会话共压缩 {conv_manager.total_summarizations} 次")
    print(f"   总对话轮次: {conv_manager.get_turn_count()}")
    print(f"   总消息数: {len(conv_manager.messages)}")
    print("=" * 70)


if __name__ == '__main__':
    main()