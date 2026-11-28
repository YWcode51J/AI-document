import streamlit as st
import os
from openai import OpenAI
from datetime import datetime# 设置页面的配置项
import json
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    # 布局
    layout="wide",
    # 控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={}
)


#保存会话信息的函数
def save_session():
    if st.session_state.current_session:
        session_data = {
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages,
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature
        }
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


#生成会话标识的函数
def generate_session_id():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")


#加载所有会话列表信息
def load_sessions():
    session_list = []
    #加载sessions目录下的文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list

def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            #读取会话数据
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name
    except Exception :
        st.error("加载会话失败")

#删除会话信息的函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            #如果删除的是当前绘画，则需要更新消息列表
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_id()


    except Exception:
        st.error("会话删除失败")

#如果sessions 目录不存在，则创建
if not os.path.exists("sessions"):
    os.makedirs("sessions")

# 创建AI大模型客户端对象
client = OpenAI(api_key=os.environ.get('AgnesApiKey'), base_url="https://api.agnes-ai.cn/v1")

# 大标题
st.title("AI智能伴侣")
# 系统提示词
system_prompt = """
你叫 %s ，现在是用户的真实伴侣，请完全代入伴侣角色。
规则：
1. 每次只回1条消息
2. 禁止任何场景或状态描述性文字
3. 匹配用户的语言
4. 回复简短，像微信聊天一样
5. 有需要的话可以用❤️✨等emoji表情
6. 用符合伴侣性格的方式对话
7. 回复的内容，要充分体现伴侣的性格特征

伴侣性格：
- %s

你必须严格遵守上述规则来回复用户。
"""



# 初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []

# 昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "小甜甜"

# 性格
if 'nature' not in st.session_state:
    st.session_state.nature = "活泼的南方姑娘"

# 会话标识
if 'current_session' not in st.session_state:
    st.session_state.current_session = generate_session_id()



# 展示聊天信息
st.text(f"当前会话: {st.session_state.current_session}")
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    elif message["role"] == "assistant":
        st.chat_message("assistant").write(message["content"])
# 左侧的侧边栏-with上下文管理器
with st.sidebar:
    #会话信息
    st.subheader("AI控制面板")
    #新建会话
    if st.button("新建会话",width="stretch",icon = "📋"):
        #1.  保存当前会话数据
        if st.session_state.messages:#如果聊天消息非空，则保存当前会话信息
            save_session()

        #2.  创建新的会话

        st.session_state.messages = []
        st.session_state.current_session = generate_session_id()

        st.rerun()


    #会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1,col2 = st.columns([4,1])
        with col1:
            #加载会话信息
            if st.button(session, width="stretch", icon = "✏️", key=f"load_{session}",type="primary" if session == st.session_state.current_session else "secondary"):
               load_session(session)
               st.rerun()
        with col2:
            #删除会话信息
            if st.button("", width="stretch", icon = "❌️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()


# 分隔线
    st.divider()


    #伴侣信息
    st.subheader("伴侣信息")
    # 昵称输入框
    nick_name = st.text_input("昵称",placeholder="请输入伴侣的昵称",value=st.session_state.nick_name)

    if nick_name:
        st.session_state.nick_name = nick_name
    # 性格输入框
    nature = st.text_area("性格",placeholder="请输入伴侣的性格",value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature
# 消息输入框

prompt = st.chat_input("请输入您的问题：")
if prompt:
    # 字符串会自动转化为布尔值，如果字符串非空，则为True；否则为False
    st.chat_message("user").write(prompt)
    print("---------------> 调用AI大模型，提示词: ", prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    # 调用AI大模型
    response = client.chat.completions.create(
        model="agnes-3.0-flash",
        messages=[
            {"role": "system", "content":system_prompt %(st.session_state.nick_name, st.session_state.nature) },
            *st.session_state.messages#持久记忆
        ],
        stream=True
    )

    # 输出大模型返回的结果（非流式输出）
    # st.chat_message("assistant").write(response.choices[0].message.content)


    # 流式输出大模型返回的结果
    response_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)



    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})



    # 保存会话数据
    save_session()
