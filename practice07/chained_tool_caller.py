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


def search_in_file(directory, filename, keyword):
    try:
        result = read_file(directory, filename)
        if not result.get('success'):
            return result
        
        content = result.get('content', '')
        lines = content.split('\n')
        matches = []
        
        for i, line in enumerate(lines, 1):
            if keyword.lower() in line.lower():
                matches.append({
                    "line_number": i,
                    "content": line.strip()
                })
        
        return {
            "success": True,
            "filename": filename,
            "keyword": keyword,
            "match_count": len(matches),
            "matches": matches[:20]
        }
    except Exception as e:
        return {"success": False, "error": f"搜索失败: {str(e)}"}


def append_to_file(directory, filename, content):
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"success": False, "error": f"目录不存在: {directory}"}
        
        file_path = dir_path / filename
        
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "success": True,
            "message": f"成功追加内容到文件: {filename}",
            "path": str(file_path)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def fetch_url_content(url, timeout=30):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        req = urllib.request.Request(url, headers=headers)
        
        with urllib.request.urlopen(req, timeout=timeout) as response:
            content = response.read().decode('utf-8', errors='replace')
            
            return {
                "success": True,
                "url": url,
                "status_code": response.status,
                "content_length": len(content),
                "content": content[:5000]
            }
    except urllib.error.HTTPError as e:
        return {"success": False, "error": f"HTTP错误: {e.code} {e.reason}", "url": url}
    except urllib.error.URLError as e:
        return {"success": False, "error": f"网络错误: {e.reason}", "url": url}
    except Exception as e:
        return {"success": False, "error": f"请求失败: {str(e)}", "url": url}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录下的所有文件和子目录",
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
            "name": "search_in_file",
            "description": "在文件中搜索包含关键词的行",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "要搜索的文件名称"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "要搜索的关键词"
                    }
                },
                "required": ["directory", "filename", "keyword"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_url_content",
            "description": "获取网页内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要获取的网页URL"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "超时时间（秒），默认30秒",
                        "default": 30
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "append_to_file",
            "description": "追加内容到文件末尾",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "要追加内容的文件名称"
                    },
                    "content": {
                        "type": "string",
                        "description": "要追加的内容"
                    }
                },
                "required": ["directory", "filename", "content"]
            }
        }
    }
]


class ChainedCallContext:
    def __init__(self, max_iterations=10):
        self.messages = []
        self.steps = []
        self.variables = {}
        self.max_iterations = max_iterations
        self.current_iteration = 0
        
    def add_message(self, role, content):
        self.messages.append({"role": role, "content": content})
        
    def add_step(self, tool_name, arguments, result):
        self.steps.append({
            "tool": tool_name,
            "arguments": arguments,
            "result": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
    def set_variable(self, key, value):
        self.variables[key] = value
        
    def get_variable(self, key, default=None):
        return self.variables.get(key, default)
    
    def get_steps_history(self):
        return self.steps
    
    def increment_iteration(self):
        self.current_iteration += 1
        
    def is_max_iterations_reached(self):
        return self.current_iteration >= self.max_iterations
    
    def clear(self):
        self.messages = []
        self.steps = []
        self.variables = {}
        self.current_iteration = 0


def execute_tool(tool_call):
    function_name = tool_call['function']['name']
    arguments = json.loads(tool_call['function']['arguments'])
    
    if function_name == 'list_files':
        return list_files(**arguments)
    elif function_name == 'read_file':
        return read_file(**arguments)
    elif function_name == 'create_file':
        return create_file(**arguments)
    elif function_name == 'search_in_file':
        return search_in_file(**arguments)
    elif function_name == 'fetch_url_content':
        return fetch_url_content(**arguments)
    elif function_name == 'append_to_file':
        return append_to_file(**arguments)
    else:
        return {"success": False, "error": f"未知工具: {function_name}"}


def build_analysis_prompt(user_request, context):
    steps_history = context.get_steps_history()
    variables = context.variables
    
    steps_text = ""
    if steps_history:
        steps_text = "\n已执行的工具调用历史:\n"
        for i, step in enumerate(steps_history, 1):
            steps_text += f"\n步骤 {i}: {step['tool']}\n"
            steps_text += f"  参数: {json.dumps(step['arguments'], ensure_ascii=False)}\n"
            steps_text += f"  结果: {json.dumps(step['result'], ensure_ascii=False)[:500]}\n"
    
    variables_text = ""
    if variables:
        variables_text = "\n\n已存储的上下文变量:\n"
        for key, value in variables.items():
            variables_text += f"  {key}: {value}\n"
    
    prompt = f"""你是一个智能助手，负责分析用户请求并决定下一步操作。

当前任务: {user_request}

{steps_text}
{variables_text}

决策规则:
1. 如果任务已经完成，直接返回完成结果
2. 如果需要调用工具，提供工具名称和参数
3. 工具结果会作为上下文变量存储，可在后续步骤中引用
4. 注意工具调用的顺序依赖关系

输出格式（必须严格遵循）:

完成任务时:
{{"done": true, "answer": "最终回答内容"}}

继续调用工具时:
{{"done": false, "tool_call": {{"name": "工具名称", "arguments": {{"参数名": "参数值"}}}}}}

可用工具:
- list_files(directory): 列出目录下的文件
- read_file(directory, filename): 读取文件内容
- create_file(directory, filename, content): 创建文件
- search_in_file(directory, filename, keyword): 在文件中搜索关键词
- fetch_url_content(url, timeout): 获取网页内容
- append_to_file(directory, filename, content): 追加内容到文件

请分析当前状态，决定下一步操作（只输出JSON，不要其他内容）:"""

    return prompt


def parse_llm_response(response_text):
    if not response_text:
        return None
    
    json_str = response_text.strip()
    
    if json_str.startswith('```'):
        lines = json_str.split('\n')
        json_lines = []
        in_json = False
        for line in lines:
            if line.strip().startswith('```'):
                in_json = not in_json
                continue
            if in_json:
                json_lines.append(line)
        json_str = '\n'.join(json_lines)
    
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        match = re.search(r'\{[^{}]*\}', json_str, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        return None


def call_llm(base_url, api_key, model, messages, timeout=60):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    data = {
        'model': model,
        'messages': messages,
        'max_tokens': 2000,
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
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if e.fp else ""
        return None, f"HTTP错误 {e.code}: {error_body}"
    except urllib.error.URLError as e:
        return None, f"网络错误: {e.reason}"
    except Exception as e:
        return None, f"错误: {str(e)}"


def execute_chained_tool_call(user_request, base_url, api_key, model, max_iterations=10, timeout=60):
    context = ChainedCallContext(max_iterations=max_iterations)
    
    system_prompt = """你是一个智能助手，擅长链式工具调用。

链式调用规则:
1. 前一个工具的输出可以作为后一个工具的输入
2. 工具结果存储在上下文变量中供后续使用
3. 根据中间结果决定下一步操作
4. 任务完成后返回最终回答

工作流程:
1. 分析用户请求和已执行步骤
2. 决定是否需要调用工具
3. 如果需要，输出工具调用指令
4. 执行工具并记录结果
5. 重复直到任务完成"""

    context.add_message("system", system_prompt)
    
    print("=" * 70)
    print("Chain Tool Calling Started")
    print(f"User Request: {user_request}")
    print(f"Max Iterations: {max_iterations}")
    print("=" * 70)
    
    while not context.is_max_iterations_reached():
        context.increment_iteration()
        iteration = context.current_iteration
        
        print(f"\n[Iteration {iteration}]")
        
        analysis_prompt = build_analysis_prompt(user_request, context)
        context.add_message("user", analysis_prompt)
        
        print("Thinking...")
        
        response, error = call_llm(base_url, api_key, model, context.messages, timeout)
        
        if error:
            print(f"LLM Error: {error}")
            return {
                "success": False,
                "error": error,
                "steps": context.get_steps_history()
            }
        
        if not response or 'choices' not in response:
            print("Invalid LLM Response")
            return {
                "success": False,
                "error": "Invalid LLM response",
                "steps": context.get_steps_history()
            }
        
        assistant_message = response['choices'][0]['message']
        response_content = assistant_message.get('content', '')
        
        context.add_message("assistant", response_content)
        
        decision = parse_llm_response(response_content)
        
        if decision is None:
            print("Failed to parse LLM response")
            return {
                "success": False,
                "error": "Failed to parse LLM response",
                "steps": context.get_steps_history()
            }
        
        if decision.get('done'):
            final_answer = decision.get('answer', '任务完成')
            print(f"\n{'=' * 70}")
            print("Task Completed!")
            print(f"Final Answer: {final_answer}")
            print(f"Total Iterations: {iteration}")
            print(f"Total Steps: {len(context.get_steps_history())}")
            print("=" * 70)
            
            return {
                "success": True,
                "answer": final_answer,
                "steps": context.get_steps_history(),
                "iterations": iteration
            }
        
        if 'tool_call' in decision:
            tool_call_data = decision['tool_call']
            tool_name = tool_call_data.get('name')
            tool_args = tool_call_data.get('arguments', {})
            
            print(f"Executing Tool: {tool_name}")
            print(f"Arguments: {json.dumps(tool_args, ensure_ascii=False)}")
            
            result = execute_tool({
                'function': {
                    'name': tool_name,
                    'arguments': json.dumps(tool_args)
                }
            })
            
            print(f"Result: {json.dumps(result, ensure_ascii=False)[:200]}...")
            
            context.add_step(tool_name, tool_args, result)
            
            for key, value in result.items():
                if key not in ['success', 'error'] and not isinstance(value, (dict, list)):
                    context.set_variable(key, value)
    
    print(f"\n{'=' * 70}")
    print("Max Iterations Reached!")
    print(f"Completed {len(context.get_steps_history())} steps")
    print("=" * 70)
    
    return {
        "success": False,
        "error": f"达到最大迭代次数 {max_iterations}",
        "steps": context.get_steps_history(),
        "iterations": context.current_iteration
    }


def load_env():
    env_path = Path(__file__).parent.parent / '.env'
    env_vars = {}
    
    if not env_path.exists():
        print(f"错误: 找不到.env文件: {env_path}")
        return None
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                if '#' in line:
                    line = line.split('#')[0]
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    return env_vars


def print_welcome():
    print("=" * 70)
    print(" " * 20 + "Chain Tool Calling Demo")
    print("=" * 70)
    print("\n可用测试:")
    print("1. 查找practice06目录下包含'def'关键词的文件")
    print("2. 读取a.txt和b.txt，将数字相加写入result.txt")
    print("3. 访问网页并保存内容")
    print("\n输入 'quit' 退出")
    print("-" * 70)


def main():
    print_welcome()
    
    env_vars = load_env()
    if not env_vars:
        return
    
    base_url = env_vars.get('BASE_URL')
    api_key = env_vars.get('API_KEY')
    model = env_vars.get('MODEL')
    
    if not all([base_url, api_key, model]):
        print("错误: 缺少必要的配置项")
        return
    
    print(f"\n配置: {base_url} / {model}")
    print("-" * 70)
    
    while True:
        try:
            choice = input("\n选择测试 (1/2/3/q): ").strip()
        except KeyboardInterrupt:
            print("\n再见!")
            break
        
        if choice.lower() == 'q':
            print("再见!")
            break
        
        if choice == '1':
            user_request = "请查找 practice06 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容"
        elif choice == '2':
            user_request = "读取 a.txt 和 b.txt 两个文件，文件内容的都是正整数，把两个数相加的和写入 result.txt 文件"
        elif choice == '3':
            user_request = "访问 https://www.nsu.edu.cn/HTML/news/2024/06/article_3974.html 并总结页面内容，保存到 practice07/summary.txt"
        else:
            print("无效选择")
            continue
        
        print(f"\n执行请求: {user_request}\n")
        
        result = execute_chained_tool_call(
            user_request=user_request,
            base_url=base_url,
            api_key=api_key,
            model=model,
            max_iterations=10,
            timeout=60
        )
        
        print("\n执行结果:")
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()