import os
import json
import time
import urllib.request
import urllib.error
from pathlib import Path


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


def call_llm(base_url, api_key, model, prompt, timeout=60):
    url = f"{base_url.rstrip('/')}/chat/completions"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    data = {
        'model': model,
        'messages': [
            {'role': 'user', 'content': prompt}
        ],
        'max_tokens': 1000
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


def main():
    print("=" * 60)
    print("LLM API 调用测试")
    print("=" * 60)
    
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
    
    print(f"\n配置信息:")
    print(f"  Base URL: {base_url}")
    print(f"  Model: {model}")
    print(f"  Timeout: {timeout}s")
    print("-" * 60)
    
    prompt = input("\n请输入你想问的问题: ").strip()
    if not prompt:
        print("问题不能为空")
        return
    
    print(f"\n正在发送请求...")
    print(f"问题: {prompt[:50]}{'...' if len(prompt) > 50 else ''}")
    print("-" * 60)
    
    start_time = time.time()
    result, error = call_llm(base_url, api_key, model, prompt, timeout)
    end_time = time.time()
    
    elapsed_time = end_time - start_time
    
    if error:
        print(f"\n❌ 请求失败!")
        print(f"错误信息: {error}")
        return
    
    if 'usage' in result and 'choices' in result:
        usage = result['usage']
        prompt_tokens = usage.get('prompt_tokens', 0)
        completion_tokens = usage.get('completion_tokens', 0)
        total_tokens = usage.get('total_tokens', 0)
        
        content = result['choices'][0]['message']['content'] if result['choices'] else ""
        
        print("\n✅ 请求成功!")
        print("\n📊 统计信息:")
        print(f"  响应时间: {elapsed_time:.2f}秒")
        print(f"  Prompt Tokens: {prompt_tokens}")
        print(f"  Completion Tokens: {completion_tokens}")
        print(f"  总 Tokens: {total_tokens}")
        
        if elapsed_time > 0:
            tokens_per_second = completion_tokens / elapsed_time
            print(f"  Token速度: {tokens_per_second:.2f} tokens/s")
        
        print("\n💬 模型回复:")
        print("-" * 60)
        print(content)
        print("-" * 60)
        
        print("\n📄 原始响应:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("\n❌ 响应格式异常")
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
