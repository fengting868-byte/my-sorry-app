import streamlit as st
from ai_tools import ask_ai, chat_with_ai
import os
from dotenv import load_dotenv
load_dotenv()  # 这行代码的意思是：打开同目录下的 .env 保险箱

# 1. 页面配置
st.set_page_config(page_title="我的英语私教", page_icon="💀", layout="centered")

# 2. 侧边栏（全局设置）
with st.sidebar:
    st.header("⚙️ 设置面板")
    api_key = os.getenv("DEEPSEEK_API_KEY")
    severity = st.slider("选择 AI 的刻薄程度（1=温柔，5=破防）：", 1, 5, 3)

# 3. 主界面标题
st.title("💀 死亡英语批改机")
st.caption("把你的作文或翻译丢进来，让 AI 帮你挑刺！")

# 4. 创建两个标签页
tab1, tab2, tab3 = st.tabs(["📝 作文批改", "💡 备考秘籍", "💬 对话教练"])

# 5. 第一个标签页的内容
with tab1:
    uploaded_file = st.file_uploader("请上传你的英语作文（仅限 txt 文件）：", type=["txt"])

    if uploaded_file is not None:
        text_input = uploaded_file.read().decode("utf-8") 
        word_count = len(text_input.split())
        st.info(f"【系统检测到】你上传的作文一共有 {word_count} 个词。")
    else:
        text_input = ""
        st.warning("你还没上传文件呢！")

    task = st.selectbox("你想让 AI 做什么？", 
        ["帮我批改语法和拼写错误", "帮我润色，让句子更高级", "帮我翻译成中文", "给我写个段子"])

    if st.button("开始批改"):
        if not api_key:
            st.warning("请先在左侧输入 API Key！")
        elif not text_input:
            st.error("你是不是瞎，没贴作文点啥按钮！")
        else:
            with st.spinner("考官正在阅卷中..."):
                try:
                    system_prompt = f"你是一个英语母语使用者。你的刻薄程度是 {severity} 级（满分5级）。请用相应的语气指出我的错误，但必须给出正确写法。"
                    
                    # 调用拆出去的工具函数
                    response = ask_ai(api_key, system_prompt, f"任务：{task}。以下是我的内容：\n{text_input}")
                    
                    st.success("批改结果：")
                    full_response = st.write_stream(response)
                    
                    st.download_button(
                        label="📥 点击下载批改结果",
                        data=full_response,
                        file_name="我的批改作文.txt",
                        mime="text/plain"
                    )
                    
                except Exception as e:
                    st.error(f"出错了：{e}")

# 6. 第二个标签页的内容
with tab2:
    st.header("四六级通关秘籍")
    st.write("这里是你的专属 AI 学习空间！")
    
    vocab = st.text_input("输入一个你总是记不住的单词：")
    
    if st.button("生成记忆口诀", key="vocab_btn"): 
        if not api_key:
            st.warning("请先在左侧输入 API Key！")
        elif not vocab:
            st.warning("请输入一个单词！")
        else:
            with st.spinner("正在施展记忆魔法..."):
                try:
                    system_prompt = "你是一个幽默风趣的英语老师，擅长用词根词缀、谐音梗或联想记忆法帮助学生背单词。请用中文回答。"
                    
                    # 再次调用拆出去的工具函数
                    response = ask_ai(api_key, system_prompt, f"请帮我记住这个单词：{vocab}。给我编一个好玩的记忆口诀，并造一个简单的例句。")
                    
                    st.write_stream(response)
                    
                except Exception as e:
                    st.error(f"出错了：{e}")
# ================= 标签页 3 =================
with tab3:
    st.header("💬 你的专属英语对话教练")
    st.write("你可以随便跟我用英语或中文聊天，我能记住你上一句说了什么！")
    
    # 👇 核心魔法：在内存里开一个“记事本”，如果之前没有，就创建一个空列表
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {"role": "system", "content": "你是一个友善、耐心的英语对话教练，请引导我用英语交流。"}
        ]
        
    # 把记事本里以前的聊天记录，一条条画在屏幕上
    # 加两个排版用的列，把按钮放在右边
    col1, col2 = st.columns([3, 1])
    with col2:
        # 如果点击了清空按钮
        if st.button("🧹 清空记忆", key="clear_chat"):
            # 把聊天记录重置回只有系统设定的初始状态
            st.session_state.chat_history = [
                {"role": "system", "content": "你是一个友善、耐心的英语对话教练，请引导我用英语交流。"}
            ]
            # 强制网页重新刷新一次，让旧气泡消失
            st.rerun()
    for msg in st.session_state.chat_history:
        if msg["role"] != "system": # 隐藏系统设定
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
                
    # 底部专属聊天输入框
    user_text = st.chat_input("在这里输入你想说的话...")
    
    if user_text:
        if not api_key:
            st.warning("请先在左侧输入 API Key！")
        else:
            # 1. 把你说的这句话，存进记事本
            st.session_state.chat_history.append({"role": "user", "content": user_text})
            # 2. 在屏幕上画出你的气泡
            with st.chat_message("user"):
                st.write(user_text)
                
            # 3. 让 AI 根据整个记事本回答
            with st.chat_message("assistant"):
                with st.spinner("教练正在思考..."):
                    try:
                        # 把整个记事本（包含你的所有历史记录）发给 AI
                        response = chat_with_ai(api_key, st.session_state.chat_history)
                        # 接住 AI 的话
                        ai_reply = st.write_stream(response)
                        
                        # 4. 把 AI 的回答也存进记事本！
                        st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})
                    except Exception as e:
                        st.error(f"出错了：{e}")