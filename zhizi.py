import vosk
import pyaudio
import json
import time

def send_to_deepseek(prompt):
    import requests
    import json
    import time
    import re

    # API配置
    api_key = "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"
    api_url = "https://openrouter.ai/api/v1/chat/completions"

    # 系统提示词
    system_prompt = """
    你是一个乐于助人的AI，要求：
    1. 你在和一个老人对话
    2. 使用自然语言
    3. 不要使用markdown或者任何特殊字符
    4. 抓住重点，简洁输出
    5. 如果问题是英文，使用英文输出结果
    """

    # 请求数据
    payload = {
        "model": "deepseek/deepseek-chat-v3-0324:free",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}#问题
        ],
        "max_tokens": 2048,  # 确保足够长度
        "stream": True,  # 启用流式传输
        "temperature": 0.7
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # 记录开始时间
    start_time = time.time()
    print(f"🧠 开始思考问题... ({time.strftime('%H:%M:%S')})\n")

    try:
        # 发送流式请求
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            stream=True,
            timeout=30  # 延长超时时间
        )

        # 检查响应状态
        if response.status_code != 200:
            print(f"❌ 请求失败 (状态码 {response.status_code}): {response.text}")
            exit()

        # 处理流式响应
        full_response = ""
        print("🤖【AI回答】")

        
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')

                # 处理数据行
                if decoded_line.startswith('data:'):
                    data_str = decoded_line[5:].strip()

                    # 检查结束标记
                    if data_str == '[DONE]':
                        break

                    try:
                        # 解析JSON数据
                        data_obj = json.loads(data_str)
                        if 'choices' in data_obj:
                            choice = data_obj['choices'][0]
                            if 'delta' in choice and 'content' in choice['delta']:
                                content = choice['delta']['content']
                                print(content, end='', flush=True)
                                full_response += content
                    except json.JSONDecodeError:
                        # 忽略无效JSON行
                        pass
        # 计算总时间
        total_time = time.time() - start_time

        # 提取完整回答
        complete_answer = re.sub(r'【.*?】', '', full_response)  # 移除可能的内部标记

        # 打印最终统计
        print(f"\n\n⏱️ 总思考时间: {total_time:.2f}秒")
        print(f"📝 回答长度: {len(complete_answer)}字符")
        print("✅ 回答完整")

    except requests.exceptions.Timeout:
        print("\n⏱️ 请求超时，请稍后再试")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ 网络错误: {str(e)}")
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        if 'full_response' in locals():
            print(f"\n已接收内容:\n{full_response}")


import vosk
import pyaudio
import json
import time

def speech_to_text():
    """
    Listens to microphone input and returns recognized speech as a string.
    Automatically stops after 10 seconds of silence and returns the final text.
    """
    # Load the model
    model = vosk.Model("vosk-model-small-cn-0.22")
    recognizer = vosk.KaldiRecognizer(model, 16000)
    
    # Set up microphone
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4096)
    stream.start_stream()
    
    # Variables for silence detection
    SILENCE_TIMEOUT = 10  # 10 seconds
    last_speech_time = time.time()
    is_listening = True
    final_result = ""
    
    try:
        while True:
            data = stream.read(4096, exception_on_overflow=False)
            current_time = time.time()
            
            # Check if we have any speech in this audio chunk
            if len(data.strip()) > 0:  # Simple energy-based detection
                last_speech_time = current_time
                if not is_listening:
                    is_listening = True
            
            # Check for silence timeout - return the final result
            if is_listening and (current_time - last_speech_time) > SILENCE_TIMEOUT:
                break  # Exit the loop and return the collected text
            
            # Only process audio if we're in listening mode
            if is_listening:
                if recognizer.AcceptWaveform(data):
                    # Final result
                    result = json.loads(recognizer.Result())
                    text = result.get('text', '')
                    if text:  # Only update if there's actual text
                        final_result = text  # Store the final recognized text
                        last_speech_time = current_time
                else:
                    # Partial result - we don't store partials, only use for timing
                    partial = json.loads(recognizer.PartialResult())
                    partial_text = partial.get('partial', '')
                    if partial_text:  # Only update timer if there's actual partial text
                        last_speech_time = current_time
    
    finally:
        # Clean up resources
        stream.stop_stream()
        stream.close()
        p.terminate()
    
    return final_result

# Usage example:
text = speech_to_text()
print(f"Recognized text: {text}")