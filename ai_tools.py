from openai import OpenAI

# 我们定义了一个叫 ask_ai 的“微波炉”
def ask_ai(api_key, system_prompt, user_prompt):
    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        stream=True 
    )
    return response
# 新增一个聊天工具，它接收一整个聊天记录（messages）
def chat_with_ai(api_key, messages):
    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        stream=True 
    )
    return response