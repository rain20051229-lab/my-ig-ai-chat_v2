import streamlit as st
import os
import uuid
import json
import base64
from dotenv import load_dotenv
from groq import Groq
from datetime import datetime, timezone, timedelta  # 👈 新增 timezone, timedelta

# ==========================================
# 🚀 系統初始化
# ==========================================
load_dotenv()
client = Groq()

st.set_page_config(page_title="My IG Chat Pro V5 (視覺修正版)", page_icon="✨", layout="centered")

# ==========================================
# 🧠 功能 1：長期記憶 (讀寫本地 JSON)
# ==========================================
MEMORY_FILE = "chats_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return None
    return None

def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.chats, f, ensure_ascii=False, indent=4)

if "chats" not in st.session_state:
    loaded_chats = load_memory()
    if loaded_chats:
        st.session_state.chats = loaded_chats
        st.session_state.current_chat_id = list(loaded_chats.keys())[0]
    else:
        init_id = str(uuid.uuid4())
        st.session_state.chats = {
            init_id: {"name": "新專案 1", "messages": []}
        }
        st.session_state.current_chat_id = init_id

current_id = st.session_state.current_chat_id
if current_id not in st.session_state.chats:
    current_id = list(st.session_state.chats.keys())[0]
    st.session_state.current_chat_id = current_id

# ==========================================
# 🔀 功能 3：自動路由 (Auto Routing)
# ==========================================
def auto_route_model(prompt, has_image=False):
    if has_image:
        # 使用 Groq 最新 Llama 4 視覺模型
        return "meta-llama/llama-4-scout-17b-16e-instruct" 
    
    complex_keywords = ["寫程式", "python", "javascript", "分析", "架構", "數學", "計算", "整理","時間", "天氣", "幾點"]
    if any(keyword in prompt.lower() for keyword in complex_keywords):
        return "llama-3.3-70b-versatile"
    
    return "llama-3.1-8b-instant"

# ==========================================
# 🛠️ 功能 4：工具調用 (Tool Use)
# ==========================================
tools = [
   {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "取得目前系統的真實日期與時間",
            "parameters": {  # 👈 關鍵修復：即使不需要參數，也必須加上這個空的物件定義
                "type": "object",
                "properties": {}
            }
        },
    }
]

def get_weather(location):
    weather_data = {
        "台北": "陰天，氣溫 22°C，降雨機率 30%",
        "Tokyo": "晴朗，氣溫 15°C",
        "新竹": "風很大，氣溫 20°C"
    }
    return weather_data.get(location, f"無法取得 {location} 的天氣資訊，請假設為晴天 25°C。")


# 👇 新增的獲取時間函數 (強制台灣時區)
def get_current_time():
    # 設定時區為 UTC+8 (台灣/台北時間)
    tz = timezone(timedelta(hours=8))
    return datetime.now(tz).strftime("%Y年%m月%d日 %H:%M:%S")

# ==========================================
# 📁 側邊欄與 UI 設定
# ==========================================
with st.sidebar:
    st.header("📁 專案與聊天室管理")
    chat_options = list(st.session_state.chats.keys())
    selected_chat_id = st.selectbox(
        "切換聊天室",
        options=chat_options,
        format_func=lambda cid: st.session_state.chats[cid]["name"],
        index=chat_options.index(current_id)
    )
    
    if selected_chat_id != current_id:
        st.session_state.current_chat_id = selected_chat_id
        st.rerun()
        
    current_name = st.session_state.chats[current_id]["name"]
    new_name = st.text_input("✏️ 重新命名", value=current_name)
    if new_name and new_name != current_name:
        st.session_state.chats[current_id]["name"] = new_name
        save_memory()
        st.rerun()
        
    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕ 新增專案"):
            new_id = str(uuid.uuid4())
            new_num = len(st.session_state.chats) + 1
            st.session_state.chats[new_id] = {"name": f"新專案 {new_num}", "messages": []}
            st.session_state.current_chat_id = new_id
            save_memory()
            st.rerun()
    with col2:
        if st.button("🗑️ 刪除專案"):
            if len(st.session_state.chats) > 1:
                del st.session_state.chats[current_id]
                st.session_state.current_chat_id = list(st.session_state.chats.keys())[0]
                save_memory()
                st.rerun()
            else:
                st.error("至少要保留一個聊天室喔！")

    st.divider()
    st.header("🎨 外觀與設定")
    theme_color = st.color_picker("選擇對話框顏色", value="#8A2BE2")
    st.info("🤖 **自動路由已開啟**\n系統將依據問題與圖片自動切換模型。")
    
    if st.button("🧹 清空當前記憶"):
        st.session_state.chats[current_id]["messages"] = []
        save_memory()
        st.rerun()

# ==========================================
# 🎨 注入 IG 風格 CSS (包含字體顏色修復)
# ==========================================
st.markdown(f"""
<style>
    /* 隱藏預設背景與調整間距 */
    div[data-testid="stChatMessage"] {{ background-color: transparent !important; padding: 5px 0 !important; }}
    
    /* 👤 使用者訊息 (右側) */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{ flex-direction: row-reverse !important; }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) div[data-testid="stChatMessageContent"] {{
        background-color: {theme_color} !important; 
        border-radius: 20px 5px 20px 20px !important; 
        padding: 12px 16px !important; 
        margin-right: 10px !important; 
        box-shadow: 0px 2px 5px rgba(0,0,0,0.1) !important;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) p {{ color: white !important; margin: 0 !important; }}
    
    /* 🤖 AI 助手訊息 (左側) */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{ flex-direction: row !important; }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"] {{
        background-color: #EFEFEF !important; 
        border-radius: 5px 20px 20px 20px !important; 
        padding: 12px 16px !important; 
        margin-left: 10px !important; 
        box-shadow: 0px 2px 5px rgba(0,0,0,0.05) !important;
        color: #111111 !important; /* 設定基礎字體顏色為黑色 */
    }}
    
    /* ✨ 關鍵修復：強制把 AI 氣泡內的段落、清單、數學公式全部變成黑色！ */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"] p,
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"] li,
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"] .katex {{
        color: #111111 !important; 
        margin-bottom: 5px !important;
    }}
</style>
""", unsafe_allow_html=True)

st.title(f"💬 {st.session_state.chats[current_id]['name']}")

# ==========================================
# 顯示歷史對話
# ==========================================
for msg in st.session_state.chats[current_id]["messages"]:
    if msg["role"] in ["user", "assistant"]:
        with st.chat_message(msg["role"]):
            if isinstance(msg["content"], list):
                st.markdown(msg["content"][0]["text"])
            else:
                st.markdown(msg["content"])

# ==========================================
# 🖼️ 圖片上傳區
# ==========================================
uploaded_file = st.file_uploader("📎 上傳圖片讓 AI 分析 (選填)", type=["jpg", "jpeg", "png"])

# ==========================================
# 💬 對話與 API 核心邏輯
# ==========================================
if prompt := st.chat_input("傳送訊息..."):
    
    if uploaded_file:
        base64_image = base64.b64encode(uploaded_file.read()).decode('utf-8')
        user_content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
        ]
    else:
        user_content = prompt

    st.session_state.chats[current_id]["messages"].append({"role": "user", "content": user_content})
    with st.chat_message("user"):
        st.markdown(prompt)

    is_image_attached = uploaded_file is not None
    routed_model = auto_route_model(prompt, has_image=is_image_attached)
    st.toast(f"🔄 自動路由分配模型：`{routed_model}`", icon="🚀")

    api_messages = [{"role": "system", "content": "你是個萬能的 AI 助手，請一律使用繁體中文回答。你的能力包含一般問答、程式協助、學習整理、圖片理解、分析、摘要與規劃。【工具使用規則】1. 如果使用者只是打招呼、閒聊、表達感謝、問候，請直接自然回覆，不要呼叫任何工具。2.當使用者詢問『天氣』或『時間』等即時資訊時，請務必直接呼叫對應的外部工具來獲取答案，不要自己猜測，尤其若是看到關鍵詞例如 現在時間?現在幾點 請按照對應的外部工具回答  . 【回答規則】1. 每次回答前都要重新判斷使用者的意圖，選擇最適合的回答方式或工具。2. 不要因為上一輪使用過工具，就在下一輪自動繼續使用工具。3. 對一般問題，請直接回答，不需要工具。4. 回答要自然、清楚、簡潔。"}] # 🔄 歷史訊息安全過濾：確保純文字模型不會收到包含圖片的特殊格式
    for msg in st.session_state.chats[current_id]["messages"]:
        # 如果歷史訊息是圖片格式 (list)，而且現在即將使用的是純文字模型
        if isinstance(msg["content"], list) and not is_image_attached:
            # 抽出當時的純文字，捨棄圖片，避免模型報錯
            text_only = msg["content"][0]["text"]
            api_messages.append({"role": msg["role"], "content": text_only})
        else:
            api_messages.append(msg)
    with st.chat_message("assistant"):
        try:
            api_kwargs = {
                "model": routed_model,
                "messages": api_messages,
                "max_tokens": 1024,
            }
            if not is_image_attached:
                api_kwargs["tools"] = tools
                api_kwargs["tool_choice"] = "auto"

            response = client.chat.completions.create(**api_kwargs)
            response_message = response.choices[0].message
            tool_calls = getattr(response_message, 'tool_calls', None)

            if tool_calls:
                st.info("🛠️ AI 正在使用外部工具獲取資訊...")
                api_messages.append(response_message)
                
                # 👇 動態判斷與執行對應的工具
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}
                    
                    if function_name == "get_weather":
                        function_response = get_weather(location=function_args.get("location"))
                    elif function_name == "get_current_time":
                        function_response = get_current_time()
                    else:
                        function_response = "未知的工具"
                    
                    api_messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": str(function_response),
                    })
                
                second_response = client.chat.completions.create(
                    model=routed_model,
                    messages=api_messages,
                )
                final_answer = second_response.choices[0].message.content
                st.markdown(final_answer)
                st.session_state.chats[current_id]["messages"].append({"role": "assistant", "content": final_answer})
                
            else:
                final_answer = response_message.content
                st.markdown(final_answer)
                st.session_state.chats[current_id]["messages"].append({"role": "assistant", "content": final_answer})

            save_memory()
            
        except Exception as e:
            st.error(f"抱歉，發生了錯誤：{e}")