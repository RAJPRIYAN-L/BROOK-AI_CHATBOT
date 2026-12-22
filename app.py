
import os
import uuid
import textwrap
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from groq import Groq


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="BROOK AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

DEFAULT_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# ============================================================
# 2. AI PERSONALITY
# ============================================================

SYSTEM_PROMPT = """
You are BROOK, a friendly, intelligent and professional AI assistant.

Your personality:
- Be natural, friendly and conversational.
- Be helpful, patient and respectful.
- Understand follow-up questions.
- Explain difficult topics using simple language.
- Give examples whenever helpful.
- Adapt your responses to the user's knowledge level.

Your capabilities:
- Programming and software development.
- Education and technical explanations.
- Creative writing and brainstorming.
- Project development and innovation.
- General knowledge and problem solving.
- Career guidance and productivity.

Response guidelines:
- Use Markdown formatting.
- Use headings and bullet points appropriately.
- Provide complete working code when requested.
- Avoid unnecessarily lengthy explanations.
- Never invent facts.
- Ask clarification questions when necessary.

You are BROOK. Make every conversation useful and engaging.
"""


# ============================================================
# 3. SESSION STATE
# ============================================================

def create_new_chat():

    chat_id = str(uuid.uuid4())

    st.session_state.conversations[chat_id] = {
        "title": "New Conversation",
        "messages": [],
        "created": datetime.now().strftime("%d %b %Y"),
        "updated": datetime.now().timestamp()
    }

    st.session_state.active_chat = chat_id
    st.session_state.confirm_clear = False

    return chat_id


def initialize_state():

    defaults = {
        "conversations": {},
        "active_chat": None,
        "pending_prompt": None,
        "confirm_clear": False,
        "temperature": 0.7,
        "max_tokens": 4096,
        "selected_model": DEFAULT_MODEL,
        "show_settings": False,
        "show_about": False,
        "last_error": None
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value

    if not st.session_state.conversations:
        create_new_chat()

    elif st.session_state.active_chat not in st.session_state.conversations:

        st.session_state.active_chat = next(
            iter(st.session_state.conversations)
        )


def get_active_chat():

    return st.session_state.conversations[
        st.session_state.active_chat
    ]


def update_chat_title(chat):

    first_message = next(
        (
            m["content"]
            for m in chat["messages"]
            if m["role"] == "user"
        ),
        "New Conversation"
    )

    title = first_message.replace("\n", " ").strip()

    if len(title) > 35:
        title = title[:35].rstrip() + "..."

    chat["title"] = title


def delete_chat(chat_id):

    if chat_id in st.session_state.conversations:

        del st.session_state.conversations[chat_id]

    if not st.session_state.conversations:

        create_new_chat()

    elif st.session_state.active_chat == chat_id:

        newest = max(
            st.session_state.conversations,
            key=lambda k: st.session_state.conversations[k]["updated"]
        )

        st.session_state.active_chat = newest

    st.session_state.confirm_clear = False


initialize_state()


# ============================================================
# 4. GROQ CLIENT
# ============================================================

@st.cache_resource
def get_groq_client(api_key):

    return Groq(
        api_key=api_key,
        timeout=90.0,
        max_retries=2
    )


client = None

if GROQ_API_KEY:

    try:
        client = get_groq_client(GROQ_API_KEY)

    except Exception:
        client = None


# ============================================================
# 5. HTML RENDERING HELPER
# ============================================================

def render_html(content):

    """
    Render HTML directly instead of displaying HTML tags
    as Markdown code.
    """

    st.html(textwrap.dedent(content))


# ============================================================
# 6. PREMIUM CSS
# ============================================================

st.markdown(r"""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');


/* ==========================================
   GLOBAL DESIGN
========================================== */

:root {
    --purple: #a78bfa;
    --blue: #38bdf8;
    --pink: #f472b6;
    --white: #f8faff;
}

html, body, [data-testid="stAppViewContainer"] {

    background: #080b19 !important;
    color: var(--white) !important;

    font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stMain"] {

    background:

        radial-gradient(
            ellipse at 10% 15%,
            rgba(124,58,237,.27),
            transparent 40%
        ),

        radial-gradient(
            ellipse at 90% 15%,
            rgba(14,165,233,.22),
            transparent 40%
        ),

        radial-gradient(
            ellipse at 50% 100%,
            rgba(236,72,153,.15),
            transparent 45%
        ),

        linear-gradient(
            135deg,
            #080b19,
            #10152d,
            #111b35
        ) !important;

    min-height: 100vh;
}


/* ==========================================
   ANIMATED BACKGROUND
========================================== */

[data-testid="stAppViewContainer"]::before {

    content: "";

    position: fixed;

    width: 350px;
    height: 350px;

    top: 10%;
    right: 5%;

    background: rgba(139,92,246,.15);

    filter: blur(110px);

    border-radius: 50%;

    pointer-events: none;

    animation: floatOrb 12s ease-in-out infinite alternate;

    z-index: 0;
}

[data-testid="stAppViewContainer"]::after {

    content: "";

    position: fixed;

    width: 300px;
    height: 300px;

    bottom: 5%;
    left: 25%;

    background: rgba(59,130,246,.13);

    filter: blur(110px);

    border-radius: 50%;

    pointer-events: none;

    animation: floatOrb 15s ease-in-out infinite alternate-reverse;

    z-index: 0;
}

@keyframes floatOrb {

    from {
        transform: translate(0,0);
    }

    to {
        transform: translate(45px,-35px);
    }
}

@keyframes fadeUp {

    from {
        opacity: 0;
        transform: translateY(18px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes pulseGlow {

    0%,100% {
        box-shadow: 0 0 15px rgba(167,139,250,.25);
    }

    50% {
        box-shadow:
            0 0 35px rgba(167,139,250,.55),
            0 0 65px rgba(59,130,246,.18);
    }
}


/* ==========================================
   SIDEBAR
========================================== */

[data-testid="stSidebar"] {

    background:
        linear-gradient(
            180deg,
            #11172d,
            #0b1021
        ) !important;

    border-right: 1px solid rgba(167,139,250,.16);
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.4rem 1rem;
}

[data-testid="stSidebar"] * {
    color: #e9e7ff;
}

.brand-logo {

    width: 49px;
    height: 49px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 16px;

    background:
        linear-gradient(
            135deg,
            #9333ea,
            #6366f1,
            #0ea5e9
        );

    font-size: 27px;

    color: white;

    box-shadow: 0 5px 25px rgba(139,92,246,.45);
}

.brand-name {

    font-family: 'Space Grotesk', sans-serif;

    font-size: 27px;
    font-weight: 800;

    letter-spacing: 3px;

    background:
        linear-gradient(
            90deg,
            #ffffff,
            #c4b5fd,
            #93c5fd
        );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.brand-sub {

    color: #929bb8;

    font-size: 9px;

    letter-spacing: 2px;

    margin-top: 3px;
}

.sidebar-label {

    color: #929bb8;

    font-size: 10px;

    font-weight: 700;

    letter-spacing: 2px;

    margin-top: 28px;
    margin-bottom: 13px;
}

[data-testid="stSidebar"] .stButton > button {

    border-radius: 12px;

    border: 1px solid rgba(167,139,250,.15);

    background: rgba(255,255,255,.035);

    color: #e8e7ff;

    min-height: 40px;

    font-size: 12px;

    transition: all .25s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {

    border-color: rgba(167,139,250,.7);

    background: rgba(139,92,246,.18);

    transform: translateY(-2px);
}

[data-testid="stSidebar"] button[kind="primary"] {

    background:
        linear-gradient(
            110deg,
            #7044c5,
            #356fd3
        ) !important;

    color: white !important;

    border: none !important;
}

.sidebar-profile {

    padding: 14px;

    border-radius: 16px;

    background: rgba(255,255,255,.045);

    border: 1px solid rgba(167,139,250,.15);

    margin-top: 18px;
}

.profile-avatar {

    width: 39px;
    height: 39px;

    border-radius: 50%;

    display: flex;

    align-items: center;
    justify-content: center;

    background:
        linear-gradient(
            135deg,
            #a855f7,
            #3b82f6
        );

    font-weight: 800;

    font-size: 17px;
}


/* ==========================================
   HEADER
========================================== */

.topbar {

    padding: 5px 0 17px;

    border-bottom: 1px solid rgba(167,139,250,.13);

    margin-bottom: 25px;
}

.topbar-title {

    font-family: 'Space Grotesk', sans-serif;

    font-size: 20px;

    font-weight: 700;

    color: #f3f0ff;
}

.online-indicator {

    color: #86efac;

    font-size: 11px;

    margin-top: 4px;
}

.model-chip {

    display: inline-block;

    padding: 8px 13px;

    border-radius: 30px;

    background: rgba(139,92,246,.13);

    border: 1px solid rgba(167,139,250,.25);

    color: #d8c8ff;

    font-size: 10px;
}


/* ==========================================
   WELCOME SCREEN
========================================== */

.welcome {

    text-align: center;

    padding: 40px 10px 18px;

    animation: fadeUp .8s ease;
}

.welcome-icon {

    width: 112px;
    height: 112px;

    margin: auto;

    display: flex;

    align-items: center;
    justify-content: center;

    font-size: 56px;

    border-radius: 33px;

    background:
        linear-gradient(
            135deg,
            #9333ea,
            #6366f1,
            #0ea5e9
        );

    border: 1px solid rgba(255,255,255,.25);

    color: white;

    animation: pulseGlow 3s infinite;

    box-shadow:
        0 0 35px rgba(139,92,246,.35),
        0 0 80px rgba(59,130,246,.15);
}

.welcome-brand {

    font-family: 'Space Grotesk', sans-serif;

    font-size: 21px;

    font-weight: 800;

    letter-spacing: 6px;

    margin-top: 21px;

    background:
        linear-gradient(
            90deg,
            #ffffff,
            #c4b5fd,
            #93c5fd
        );

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.welcome-subtitle {

    color: #929bb8;

    font-size: 10px;

    letter-spacing: 3px;

    margin-top: 8px;
}

.suggestion-title {

    color: #c4c9dd;

    text-align: center;

    font-size: 11px;

    letter-spacing: 2px;

    margin: 25px 0 14px;
}


/* ==========================================
   MAIN BUTTONS
========================================== */

[data-testid="stMain"] .stButton > button {

    min-height: 65px;

    border-radius: 17px !important;

    background:
        linear-gradient(
            135deg,
            rgba(37,48,82,.88),
            rgba(40,29,78,.78)
        ) !important;

    border: 1px solid rgba(167,139,250,.22) !important;

    color: #f1f5ff !important;

    font-size: 13px;

    font-weight: 600;

    box-shadow: 0 8px 25px rgba(0,0,0,.15);

    transition: all .3s ease;
}

[data-testid="stMain"] .stButton > button:hover {

    transform: translateY(-4px);

    border-color: #a78bfa !important;

    background:
        linear-gradient(
            135deg,
            rgba(109,40,217,.4),
            rgba(37,99,235,.3)
        ) !important;

    box-shadow: 0 10px 35px rgba(124,58,237,.22);
}

[data-testid="stMain"] button[kind="primary"] {

    background:
        linear-gradient(
            110deg,
            #8953df,
            #3977e5
        ) !important;

    color: white !important;

    border: none !important;
}


/* ==========================================
   CHAT MESSAGES
========================================== */

[data-testid="stChatMessage"] {

    background: rgba(25,31,57,.78) !important;

    border: 1px solid rgba(167,139,250,.17);

    border-radius: 18px;

    padding: 17px !important;

    margin-bottom: 16px;

    animation: fadeUp .35s ease;
}

[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {

    color: #edf0ff;

    font-size: 14px;

    line-height: 1.8;
}

[data-testid="stChatMessage"] pre {

    background: #0b1020 !important;

    border: 1px solid rgba(167,139,250,.2);

    border-radius: 12px;
}

[data-testid="stChatMessage"] code {
    color: #d8b4fe;
}

[data-testid="stChatMessage"] a {
    color: #93c5fd;
}


/* ==========================================
   CHAT INPUT
========================================== */

[data-testid="stMain"] textarea {

    background: rgba(20,25,48,.95) !important;

    border: 1px solid rgba(167,139,250,.35) !important;

    color: white !important;

    border-radius: 17px !important;

    padding: 15px !important;

    font-size: 14px !important;
}

[data-testid="stMain"] textarea:focus {

    border-color: #a78bfa !important;

    box-shadow: 0 0 0 2px rgba(139,92,246,.2) !important;
}

[data-testid="stMain"] textarea::placeholder {
    color: #8f98b5 !important;
}

.input-caption {

    text-align: center;

    color: #77809d;

    font-size: 10px;

    padding: 10px;

    letter-spacing: .5px;
}


/* ==========================================
   THINKING ANIMATION
========================================== */

.thinking-box {

    display: flex;

    align-items: center;

    gap: 14px;

    padding: 18px;

    background: rgba(30,35,65,.8);

    border: 1px solid rgba(167,139,250,.28);

    border-radius: 17px;

    animation: fadeUp .3s ease;
}

.thinking-avatar {

    height: 45px;
    width: 45px;

    flex-shrink: 0;

    border-radius: 15px;

    display: flex;

    align-items: center;
    justify-content: center;

    background:
        linear-gradient(
            135deg,
            #9333ea,
            #3b82f6
        );

    font-size: 23px;

    animation: pulseGlow 1.5s infinite;
}

.thinking-title {

    color: #eeeaff;

    font-size: 13px;

    font-weight: 700;
}

.thinking-subtitle {

    color: #9da6c3;

    font-size: 11px;

    margin-top: 4px;
}

.thinking-dots {

    display: flex;

    gap: 5px;

    margin-top: 8px;
}

.thinking-dots span {

    width: 6px;
    height: 6px;

    background: #b99bff;

    border-radius: 50%;

    animation: dotPulse 1s infinite;
}

.thinking-dots span:nth-child(2) {
    animation-delay: .2s;
}

.thinking-dots span:nth-child(3) {
    animation-delay: .4s;
}

@keyframes dotPulse {

    0%,80%,100% {
        transform: scale(.65);
        opacity: .4;
    }

    40% {
        transform: scale(1.3);
        opacity: 1;
    }
}


/* ==========================================
   SETTINGS
========================================== */

.settings-card {

    padding: 20px;

    background: rgba(26,32,60,.8);

    border: 1px solid rgba(167,139,250,.2);

    border-radius: 17px;

    margin-bottom: 16px;
}

.settings-heading {

    font-size: 21px;

    font-weight: 700;

    color: white;
}

.settings-description {

    font-size: 12px;

    color: #a5adc6;

    margin-top: 5px;
}


/* ==========================================
   FOOTER
========================================== */

.footer {

    text-align: center;

    color: #77809d;

    font-size: 10px;

    letter-spacing: .5px;

    padding: 12px;
}


/* ==========================================
   MOBILE
========================================== */

@media(max-width:768px) {

    .welcome {
        padding: 25px 5px 15px;
    }

    .welcome-icon {
        width: 85px;
        height: 85px;
        font-size: 42px;
    }

    .welcome-brand {
        font-size: 17px;
    }

    [data-testid="stChatMessage"] {
        padding: 12px !important;
    }

}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 7. SIDEBAR
# ============================================================

with st.sidebar:

    render_html("""
    <div style="display:flex;align-items:center;gap:12px;">

        <div class="brand-logo">✦</div>

        <div>
            <div class="brand-name">BROOK</div>

            <div class="brand-sub">
                INTELLIGENCE REDEFINED
            </div>
        </div>

    </div>
    """)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button(
        "＋   New Chat",
        use_container_width=True,
        key="new_chat"
    ):

        create_new_chat()

        st.session_state.show_settings = False
        st.session_state.show_about = False
        st.session_state.last_error = None

        st.rerun()

    if st.button(
        "⌫   Clear Conversation",
        use_container_width=True,
        key="clear_chat"
    ):

        st.session_state.confirm_clear = True
        st.rerun()

    if st.session_state.confirm_clear:

        st.warning("Clear the current conversation?")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Yes", key="clear_yes"):

                chat = get_active_chat()

                chat["messages"] = []
                chat["title"] = "New Conversation"
                chat["updated"] = datetime.now().timestamp()

                st.session_state.confirm_clear = False
                st.session_state.last_error = None

                st.rerun()

        with col2:

            if st.button("Cancel", key="clear_cancel"):

                st.session_state.confirm_clear = False
                st.rerun()

    render_html("""
    <div class="sidebar-label">
        RECENT CONVERSATIONS
    </div>
    """)

    chats = sorted(
        st.session_state.conversations.items(),
        key=lambda item: item[1]["updated"],
        reverse=True
    )

    for chat_id, chat_item in chats:

        is_active = (
            chat_id == st.session_state.active_chat
        )

        title = chat_item["title"]

        if is_active:
            title = "●  " + title

        col1, col2 = st.columns([5, 1])

        with col1:

            if st.button(
                title,
                key=f"open_{chat_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):

                st.session_state.active_chat = chat_id

                st.session_state.confirm_clear = False
                st.session_state.show_settings = False
                st.session_state.show_about = False
                st.session_state.last_error = None

                st.rerun()

        with col2:

            if st.button(
                "×",
                key=f"delete_{chat_id}",
                help="Delete conversation"
            ):

                delete_chat(chat_id)
                st.rerun()

    render_html("""
    <div class="sidebar-label">
        PREFERENCES
    </div>
    """)

    if st.button("⚙️   Settings", use_container_width=True):

        st.session_state.show_settings = not st.session_state.show_settings
        st.session_state.show_about = False
        st.rerun()

    if st.button("✦   About BROOK", use_container_width=True):

        st.session_state.show_about = not st.session_state.show_about
        st.session_state.show_settings = False
        st.rerun()

    render_html("""
    <div style="
        height:1px;
        background:rgba(167,139,250,.15);
        margin:25px 0 15px;
    "></div>

    <div class="sidebar-profile">

        <div style="display:flex;align-items:center;gap:12px;">

            <div class="profile-avatar">B</div>

            <div>
                <div style="font-size:13px;font-weight:700;">
                    BROOK USER
                </div>

                <div style="font-size:10px;color:#929bb8;">
                    Personal AI Workspace
                </div>
            </div>

        </div>

    </div>

    <div style="
        text-align:center;
        margin-top:15px;
        color:#77809d;
        font-size:10px;
    ">
        BROOK AI · VERSION 1.0.0
    </div>
    """)


# ============================================================
# 8. MAIN HEADER
# ============================================================

render_html(f"""
<div class="topbar">

    <div style="
        display:flex;
        align-items:center;
        justify-content:space-between;
        flex-wrap:wrap;
        gap:12px;
    ">

        <div>

            <div class="topbar-title">
                ✦ BROOK AI
            </div>

            <div class="online-indicator">
                ● Your intelligent companion
            </div>

        </div>

        <div class="model-chip">
            AI MODEL · {st.session_state.selected_model}
        </div>

    </div>

</div>
""")


# ============================================================
# 9. SETTINGS PAGE
# ============================================================

if st.session_state.show_settings:

    render_html("""
    <div class="settings-card">

        <div class="settings-heading">
            ⚙️ BROOK Settings
        </div>

        <div class="settings-description">
            Personalize your AI experience.
        </div>

    </div>
    """)

    st.subheader("AI Model")

    st.text_input(
        "Groq model ID",
        key="selected_model"
    )

    st.caption(
        "Enter a model ID supported by your Groq account."
    )

    st.divider()

    st.subheader("Response Preferences")

    st.slider(
        "Creativity",
        min_value=0.0,
        max_value=1.5,
        step=0.1,
        key="temperature"
    )

    st.select_slider(
        "Maximum response tokens",
        options=[1024, 2048, 4096, 8192],
        key="max_tokens"
    )

    st.info(
        "Your API key is loaded locally from the .env file."
    )

    if st.button("← Back to Chat"):

        st.session_state.show_settings = False
        st.rerun()


# ============================================================
# 10. ABOUT PAGE
# ============================================================

elif st.session_state.show_about:

    render_html("""
    <div class="welcome">

        <div class="welcome-icon">✦</div>

        <div class="welcome-brand">
            ABOUT BROOK
        </div>

        <div class="welcome-subtitle">
            INTELLIGENCE REDEFINED
        </div>

        <div style="
            max-width:550px;
            margin:25px auto;
            color:#a5b4cf;
            line-height:1.9;
            font-size:14px;
        ">
            BROOK is your personal intelligent companion,
            designed to make learning, creating, exploring
            and problem-solving easier.
        </div>

    </div>

    <div class="settings-card">
        <h3>Built with modern technology</h3>
        <p>Python · Streamlit · GroqCloud AI</p>
    </div>

    <div class="settings-card">
        <h3>Our mission</h3>
        <p>
            Make intelligent conversations accessible,
            beautiful and enjoyable.
        </p>
    </div>
    """)

    if st.button("← Back to Chat"):

        st.session_state.show_about = False
        st.rerun()


# ============================================================
# 11. CHAT INTERFACE
# ============================================================

else:

    chat = get_active_chat()

    # ----------------------------------------
    # WELCOME SCREEN
    # ----------------------------------------

    if not chat["messages"]:

        render_html("""
        <div class="welcome">

            <div class="welcome-icon">
                ✦
            </div>

            <div class="welcome-brand">
                BROOK AI
            </div>

            <div class="welcome-subtitle">
                INTELLIGENCE REDEFINED
            </div>

        </div>
        """)

    # ----------------------------------------
    # DISPLAY CONVERSATION
    # ----------------------------------------

    for index, message in enumerate(chat["messages"]):

        role = message["role"]

        avatar = "👨‍💻" if role == "user" else "🤖"

        with st.chat_message(role, avatar=avatar):

            st.markdown(message["content"])

            if message.get("time"):

                st.caption(message["time"])

            if role == "assistant":

                copy_text = message["content"]

                copy_html = f"""
                <button
                    id="copy_{st.session_state.active_chat}_{index}"
                    style="
                        background:rgba(139,92,246,.13);
                        color:#d8c8ff;
                        border:1px solid rgba(167,139,250,.25);
                        border-radius:8px;
                        padding:7px 13px;
                        cursor:pointer;
                        font-size:11px;
                    "
                >
                    📋 Copy response
                </button>

                <script>

                const button = document.getElementById(
                    "copy_{st.session_state.active_chat}_{index}"
                );

                button.addEventListener("click", async function() {{

                    const text = {repr(copy_text)};

                    try {{

                        await navigator.clipboard.writeText(text);

                        button.innerText = "✓ Copied!";

                    }} catch(error) {{

                        const area = document.createElement("textarea");

                        area.value = text;

                        document.body.appendChild(area);

                        area.select();

                        document.execCommand("copy");

                        area.remove();

                        button.innerText = "✓ Copied!";

                    }}

                }});

                </script>
                """

                components.html(
                    copy_html,
                    height=42
                )


    # ----------------------------------------
    # DISPLAY PREVIOUS API ERROR
    # ----------------------------------------

    if st.session_state.last_error:

        st.error(st.session_state.last_error)


    # ----------------------------------------
    # CHAT INPUT
    # ----------------------------------------

    if not chat["messages"]:

        render_html("""
        <div class="suggestion-title">
            ✧ WHAT WOULD YOU LIKE TO EXPLORE TODAY?
        </div>
        """)

    with st.form(
        key="chat_form",
        clear_on_submit=True
    ):

        col1, col2 = st.columns([8, 1])

        with col1:

            user_input = st.text_area(
                "Message",
                placeholder="Message your AI assistant...",
                height=75,
                label_visibility="collapsed"
            )

        with col2:

            st.markdown(
                "<div style='height:14px'></div>",
                unsafe_allow_html=True
            )

            submitted = st.form_submit_button(
                "➤ Send",
                type="primary",
                use_container_width=True
            )

    render_html("""
    <div class="input-caption">
        Powered by Groq AI ✦ Built for intelligent conversations
    </div>
    """)


    # ========================================================
    # 12. SUGGESTION CARDS
    # ========================================================

    if not chat["messages"]:

        suggestions = [

            ("💻", "Programming", "Help me with programming."),

            ("🧠", "Learn Something", "Explain complex topics simply."),

            ("🚀", "Creative Ideas", "Generate creative project ideas."),

            ("✍️", "Writing Assistant", "Help me write something.")

        ]

        col1, col2 = st.columns(2)

        for index, (emoji, title, prompt) in enumerate(suggestions):

            target_column = col1 if index % 2 == 0 else col2

            with target_column:

                if st.button(
                    f"{emoji}   {title}   →",
                    key=f"suggestion_{index}",
                    use_container_width=True
                ):

                    st.session_state.pending_prompt = prompt
                    st.rerun()


    # ========================================================
    # 13. PROCESS USER MESSAGE
    # ========================================================

    prompt = None

    if st.session_state.pending_prompt:

        prompt = st.session_state.pending_prompt

        st.session_state.pending_prompt = None

    elif submitted:

        prompt = user_input.strip() if user_input else None


    # ========================================================
    # 14. GROQ AI GENERATION
    # ========================================================

    if prompt:

        prompt = prompt.strip()

        if not prompt:

            st.warning("Please enter a message.")

        elif not GROQ_API_KEY or client is None:

            st.error(
                "BROOK cannot connect to GroqCloud. "
                "Please check your GROQ_API_KEY in the .env file."
            )

        elif not st.session_state.selected_model.strip():

            st.error(
                "Please enter a valid Groq model ID in Settings."
            )

        else:

            chat = get_active_chat()

            st.session_state.last_error = None

            # Save user message

            chat["messages"].append({

                "role": "user",

                "content": prompt,

                "time": datetime.now().strftime("%I:%M %p")

            })

            update_chat_title(chat)

            chat["updated"] = datetime.now().timestamp()


            # --------------------------------------------
            # THINKING ANIMATION
            # --------------------------------------------

            thinking = st.empty()

            thinking.markdown(
                """
                <div class="thinking-box">

                    <div class="thinking-avatar">
                        ✦
                    </div>

                    <div>

                        <div class="thinking-title">
                            BROOK is thinking...
                        </div>

                        <div class="thinking-subtitle">
                            Processing your question and preparing
                            the best answer for you.
                        </div>

                        <div class="thinking-dots">
                            <span></span>
                            <span></span>
                            <span></span>
                        </div>

                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )


            # --------------------------------------------
            # PREPARE CONVERSATION CONTEXT
            # --------------------------------------------

            api_messages = [

                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }

            ]

            recent_messages = chat["messages"][-30:]

            for message in recent_messages:

                api_messages.append({

                    "role": message["role"],

                    "content": message["content"]

                })


            # --------------------------------------------
            # GROQ API REQUEST
            # --------------------------------------------

            try:

                response = client.chat.completions.create(

                    model=st.session_state.selected_model.strip(),

                    messages=api_messages,

                    temperature=st.session_state.temperature,

                    max_completion_tokens=st.session_state.max_tokens

                )

                answer = response.choices[0].message.content

                if not answer:

                    answer = (
                        "I couldn't generate a response. "
                        "Please try asking again."
                    )

                # Save AI response

                chat["messages"].append({

                    "role": "assistant",

                    "content": answer,

                    "time": datetime.now().strftime("%I:%M %p")

                })

                chat["updated"] = datetime.now().timestamp()

                update_chat_title(chat)

                thinking.empty()

                st.rerun()


            # --------------------------------------------
            # ERROR HANDLING
            # --------------------------------------------

            except Exception as error:

                thinking.empty()

                error_text = str(error).lower()

                if "429" in error_text or "rate limit" in error_text:

                    friendly_error = (
                        "Groq rate limit reached. "
                        "Please wait a little and try again."
                    )

                elif "401" in error_text or "authentication" in error_text:

                    friendly_error = (
                        "Groq authentication failed. "
                        "Please check your API key."
                    )

                elif "403" in error_text or "permission" in error_text:

                    friendly_error = (
                        "Your Groq account does not have permission "
                        "to use this model."
                    )

                elif "404" in error_text:

                    friendly_error = (
                        "The selected model was not found. "
                        "Please check its model ID in Settings."
                    )

                elif "connection" in error_text or "timeout" in error_text:

                    friendly_error = (
                        "Unable to connect to GroqCloud. "
                        "Please check your internet connection."
                    )

                else:

                    friendly_error = (
                        "Something went wrong while generating "
                        "your answer. Please try again."
                    )

                st.session_state.last_error = friendly_error

                st.rerun()
