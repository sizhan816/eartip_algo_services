import requests
import json

def query_ollama(prompt, model_name="llama3", base_url="https://1112zsym17268.vicp.fun", stream=False):
    """
    向Ollama模型发送提问并获取回复
    
    参数:
        prompt (str): 你的问题或提示词
        model_name (str): 要使用的模型名称，默认为'llama3'
        base_url (str): Ollama服务的地址，默认为你提供的地址
        stream (bool): 是否使用流式输出，默认为False
    """
    # 构造API地址
    url = f"{base_url}/api/generate"
    
    # 构造请求数据
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": stream
    }
    
    try:
        # 发送POST请求
        response = requests.post(url, json=payload, timeout=60)
        
        # 检查响应状态
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "未收到有效回复")
        else:
            return f"请求失败，状态码：{response.status_code}，错误信息：{response.text}"
            
    except requests.exceptions.ConnectionError:
        return "连接错误：无法访问Ollama服务，请检查地址是否正确或服务是否正常运行"
    except requests.exceptions.Timeout:
        return "请求超时：模型响应时间过长，请稍后重试"
    except Exception as e:
        return f"发生未知错误：{str(e)}"

def chat_with_ollama(messages, model_name="llama3", base_url="https://1112zsym17268.vicp.fun"):
    """
    使用聊天模式与Ollama进行多轮对话
    
    参数:
        messages (list): 消息列表，格式为 [{"role": "user", "content": "你的问题"}]
        model_name (str): 要使用的模型名称
        base_url (str): Ollama服务的地址
    """
    url = f"{base_url}/api/chat"
    
    payload = {
        "model": model_name,
        "messages": messages,
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("message", {}).get("content", "未收到有效回复")
        else:
            return f"请求失败，状态码：{response.status_code}"
            
    except Exception as e:
        return f"发生错误：{str(e)}"

if __name__ == "__main__":
    # 示例1：单次提问
    print("=== 单次提问示例 ===")
    question = "请用中文介绍一下你自己"
    answer = query_ollama(question, model_name="qwen3:32b")
    print(f"问：{question}")
    print(f"答：{answer}")
    print()
    
    # 示例2：多轮对话
    print("=== 多轮对话示例 ===")
    conversation_history = [
        {"role": "user", "content": "你好，请做一下自我介绍"},
        {"role": "assistant", "content": "我是一个AI助手，基于大语言模型运行。"},
        {"role": "user", "content": "你是什么模型的？"}
    ]
    
    reply = chat_with_ollama(conversation_history, model_name="qwen3:32b")
    print(f"对话回复：{reply}")