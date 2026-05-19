import os
import sys
import json
import time
import urllib.request
import urllib.error
from pathlib import Path


class ChatHistory:
    def __init__(self, max_turns=20):
        self.messages = []
        self.max_turns = max_turns
    
    def add_user_message(self, content):
        self.messages.append({
            'role': 'user',
            'content': content
        })
        self._trim_history()
    
    def add_assistant_message(self, content):
        self.messages.append({
            'role': 'assistant',
            'content': content
        })
        self._trim_history()
    
    def _trim_history(self):
        if len(self.messages) > self.max_turns * 2:
            self.messages = self.messages[-self.max_turns * 2:]
    
    def get_messages(self):
        return self.messages
    
    def clear(self):
        self.messages = []
    
    def get_context_count(self):
        return len(self.messages)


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


def stream_chat(base_url, api_key, model, messages, timeout=120):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    data = {
        'model': model,
        'messages': messages,
        'stream': True,
        'max_tokens': 2000
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    try:
        response = urllib.request.urlopen(req, timeout=timeout)
        return response
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if e.fp else ""
        print(f"\nHTTP错误 {e.code}: {error_body}")
        return None
    except urllib.error.URLError as e:
        print(f"\n网络错误: {e.reason}")
        return None
    except Exception as e:
        print(f"\n错误: {str(e)}")
        return None


def parse_sse_stream(response):
    buffer = ""
    for line in response:
        if isinstance(line, bytes):
            line = line.decode('utf-8')
        
        buffer += line
        
        while '\n' in buffer:
            line, buffer = buffer.split('\n', 1)
            line = line.strip()
            
            if line.startswith('data: '):
                data_str = line[6:]
                
                if data_str == '[DONE]':
                    yield None, True
                    continue
                
                try:
                    data = json.loads(data_str)
                    if 'choices' in data and len(data['choices']) > 0:
                        delta = data['choices'][0].get('delta', {})
                        content = delta.get('content', '')
                        if content:
                            yield content, False
                except json.JSONDecodeError:
                    continue


def print_welcome():
    print("=" * 70)
    print(" " * 20 + "🤖 AI 智能助手 (流式对话)")
    print("=" * 70)
    print("\n📌 使用说明:")
    print("   • 输入你的问题，按回车发送")
    print("   • 输入 'clear' 清空对话历史")
    print("   • 输入 'quit' 或按 Ctrl+C 退出程序")
    print("-" * 70)


def print_separator():
    print("\n" + "=" * 70)


def main():
    print_welcome()
    
    env_vars = load_env()
    if not env_vars:
        return
    
    base_url = env_vars.get('BASE_URL')
    api_key = env_vars.get('API_KEY')
    model = env_vars.get('MODEL')
    timeout = int(env_vars.get('TIMEOUT', 120))
    
    if not all([base_url, api_key, model]):
        print("错误: 缺少必要的配置项")
        print("请确保.env文件中包含: BASE_URL, API_KEY, MODEL")
        return
    
    print(f"\n✓ 配置加载成功")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model}")
    print(f"  Context: 自动管理对话历史")
    print_separator()
    
    chat_history = ChatHistory(max_turns=20)
    total_tokens = 0
    
    try:
        while True:
            try:
                user_input = input("\n👤 你: ").strip()
            except KeyboardInterrupt:
                print("\n\n⚠️  检测到Ctrl+C，正在退出...")
                break
            
            if not user_input:
                print("⚠️  请输入内容后再发送")
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！感谢使用")
                break
            
            if user_input.lower() == 'clear':
                chat_history.clear()
                print("✓ 对话历史已清空")
                continue
            
            print("\n🤖 AI: ", end='', flush=True)
            sys.stdout.flush()
            
            chat_history.add_user_message(user_input)
            
            start_time = time.time()
            full_response = ""
            
            try:
                response = stream_chat(base_url, api_key, model, 
                                      chat_history.get_messages(), timeout)
                
                if not response:
                    chat_history.messages.pop()
                    continue
                
                first_token_time = None
                
                for content, is_done in parse_sse_stream(response):
                    if is_done:
                        break
                    
                    if content:
                        print(content, end='', flush=True)
                        full_response += content
                        
                        if first_token_time is None:
                            first_token_time = time.time()
                
                response.close()
                
                end_time = time.time()
                elapsed = end_time - start_time
                
                chat_history.add_assistant_message(full_response)
                
                token_count = len(full_response)
                if elapsed > 0:
                    speed = token_count / elapsed
                else:
                    speed = 0
                
                print("\n" + "-" * 70)
                print(f"📊 统计: {elapsed:.2f}秒 | {token_count}字符 | {speed:.2f}字符/秒 | 上下文: {chat_history.get_context_count()}条")
                
            except KeyboardInterrupt:
                print("\n\n⚠️  请求被中断")
                chat_history.messages.pop()
                break
            except Exception as e:
                print(f"\n\n❌ 处理响应时出错: {str(e)}")
                if chat_history.messages and chat_history.messages[-1]['role'] == 'user':
                    chat_history.messages.pop()
                continue
    
    except KeyboardInterrupt:
        print("\n\n👋 程序已退出")
    
    print("\n" + "=" * 70)
    print("📝 会话统计:")
    print(f"   总对话轮次: {chat_history.get_context_count() // 2}")
    print(f"   总消息数: {chat_history.get_context_count()}")
    print("=" * 70)


if __name__ == '__main__':
    main()
