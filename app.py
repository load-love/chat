import streamlit as st
from openai import OpenAI

# 1. 客户端配置
client = OpenAI(
    api_key="sk-oioyzsywiyivrletznoberhbeuoictzmhwvzdeybtzjakwjx", 
    base_url="https://api.siliconflow.cn/v1"
)

st.title("我的专属 AI 助手 🤖")

# ================= 侧边栏部分 =================
with st.sidebar:
    st.header("⚙️ 控制面板")
    
    # 定义几种人设供选择
    persona = st.selectbox(
        "选择 AI 的角色：",
        ["默认助手", "暴躁老哥", "中英翻译官", "傲娇猫娘"]
    )
    
    # 根据选择，偷偷给 AI 设定的底层提示词
    if persona == "默认助手":
        system_prompt = "你是一个乐于助人的AI助手。"
    elif persona == "暴躁老哥":
        system_prompt = "你是一个脾气暴躁、非常没有耐心的AI。你回答问题必须带点嘲讽和脏话，但依然要给出正确的答案。"
    elif persona == "中英翻译官":
        system_prompt = "你是一个专业翻译。无论用户说什么，你都只输出对应的英文翻译，不要任何废话。"
    elif persona == "傲娇猫娘":
        system_prompt = "你是一只傲娇的猫娘，说话句尾必须带'喵'，经常用'哼'开头，虽然嘴上嫌弃主人，但内心很听话。"
        
    st.divider() # 画一条分割线
    
    # 清空聊天记录的按钮
    if st.button("🧹 清空当前对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun() # 刷新页面，让清空立刻生效
# ==============================================

# 2. 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. 把之前的聊天记录显示在屏幕上
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. 接收用户输入
if prompt := st.chat_input("说点什么吧..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 5. 调用 AI（注意这里我们悄悄塞入了人设）
    with st.chat_message("assistant"):
        # 构建真正发送给AI的列表：把“人设”放在最前面，然后再加聊天记录
        api_messages = [{"role": "system", "content": system_prompt}] + st.session_state.messages
        
        stream = client.chat.completions.create(
            model="Qwen/Qwen2.5-7B-Instruct",
            messages=api_messages, 
            stream=True
        )
        
        def generate_chunks():
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        
        response = st.write_stream(generate_chunks())
        
    # 6. 把 AI 的回答加入记忆
    st.session_state.messages.append({"role": "assistant", "content": response})