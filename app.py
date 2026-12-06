from quiz_bank import QUIZ_BANK
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import requests
import os
from pathlib import Path
import base64
from knowledge import retrieve_knowledge, load_knowledge
# ==============================
# 一、页面配置
# ==============================

st.set_page_config(
    page_title="数字长征·薪火智行",
    page_icon="🏮",
    layout="wide"
)
# 读取并编码长征背景图片
bg_path = Path("assets/longmarch_bg.png")

bg_base64 = base64.b64encode(
    bg_path.read_bytes()
).decode("utf-8")
# ==============================
# 首页核心功能卡片样式
# ==============================

css = """
<style>
/* 长征历史主题背景 */
.stApp {
    background:
        linear-gradient(
            rgba(38, 8, 13, 0.78),
            rgba(38, 8, 13, 0.88)
        ),
        url("data:image/png;base64,BG_BASE64_PLACEHOLDER");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    background-repeat: no-repeat;
}

[data-testid="stMain"] {
    background: rgba(38, 8, 13, 0.55);
}

/* 页面正文文字 */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label {
    color: #F8E8CF;
}
/* AI智能讲解：对话区域文字 */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span {
    color: #F8E8CF !important;
}

/* AI智能讲解：对话气泡背景 */
[data-testid="stChatMessage"] {
    background: rgba(38, 8, 13, 0.72) !important;
    border: 1px solid rgba(182, 138, 74, 0.35);
    border-radius: 12px;
}

/* AI智能讲解：提示文字 */
[data-testid="stCaptionContainer"] p {
    color: #D9B16F !important;
}
/* 页面标题 */
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #E8BD78;
}

/* 内容分隔线 */
.stMarkdown hr {
    border-color: #B68A4A;
    opacity: 0.8;
}

.feature-card {
    background: linear-gradient(145deg, #3A1118, #57151D, #351016);
    border: 1px solid #B68A4A;
    border-radius: 14px;
    padding: 24px 20px;
    min-height: 145px;
    margin-bottom: 18px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.18);
    transition: all 0.25s ease;
}

.feature-card:hover {
    border-color: #F0C878;
    box-shadow: 0 8px 24px rgba(185,130,55,0.25);
    transform: translateY(-3px);
}

.feature-name {
    color: #E8BD78;
    font-size: 19px;
    font-weight: bold;
    margin-bottom: 14px;
}

.feature-desc {
    color: #E8D5BC;
    font-size: 14px;
    line-height: 1.9;
}

.section-title {
    color: #D9B16F;
    font-size: 21px;
    font-weight: bold;
    margin: 28px 0 20px 0;
    padding-bottom: 10px;
    border-bottom: 1px solid #B68A4A;
}

/* 左侧导航栏整体背景 */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #26080D 0%,
        #451018 55%,
        #26080D 100%
    );
    border-right: 2px solid #B68A4A;
}

/* 侧边栏内部留白 */
[data-testid="stSidebar"] > div:first-child {
    background: transparent;
    padding-top: 28px;
}

/* 导航栏文字 */
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #E8BD78 !important;
    font-size: 17px !important;
    font-weight: bold !important;
}

/* 导航选项 */
[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(182,138,74,0.25);
    border-radius: 9px;
    padding: 10px 13px;
    margin-bottom: 9px;
    transition: all 0.2s ease;
}

/* 鼠标悬停 */
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(182,138,74,0.18);
    border-color: #B68A4A;
}

/* 导航文字颜色 */
[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #F8E8CF !important;
    font-size: 15px;
}

/* 单选按钮强调色 */
[data-testid="stSidebar"] input {
    accent-color: #D9B16F;
}
/* AI智能讲解页面标题与说明 */
[data-testid="stMain"] h1 {
    color: #F0C878 !important;
    text-shadow: 0 2px 8px rgba(0,0,0,0.8);
}

[data-testid="stMain"] [data-testid="stCaptionContainer"] p {
    color: #F8E8CF !important;
    font-size: 15px !important;
}

/* AI页面模型选择标签 */
[data-testid="stMain"] label {
    color: #E8BD78 !important;
}
/* 互动学习按钮默认样式 */
[data-testid="stMain"] .stButton > button {
    background: linear-gradient(135deg, #57151D, #351016) !important;
    color: #F8E8CF !important;
    border: 1px solid #B68A4A !important;
    border-radius: 9px !important;
    font-weight: bold !important;
}

/* 鼠标悬停 */
[data-testid="stMain"] .stButton > button:hover {
    background: linear-gradient(135deg, #7A202A, #57151D) !important;
    color: #FFFFFF !important;
    border-color: #E8BD78 !important;
}

/* 点击时 */
[data-testid="stMain"] .stButton > button:active {
    background: #26080D !important;
}
</style>
"""

css = css.replace("BG_BASE64_PLACEHOLDER", bg_base64)
st.markdown(css, unsafe_allow_html=True)


# Magpie 本地 API 配置
API_URL = "http://127.0.0.1:3425/v1/chat/completions"

API_KEY = os.getenv("MAGPIE_API_KEY", "magpie-acme")

DEFAULT_MODEL = "kilo/nvidia/nemotron-3.5-lightning:free"

# ==============================
# 二、项目标题
# ==============================

# ==============================
# 三、侧边栏导航
# ==============================
# Magpie 本地 API 配置
API_URL = "http://127.0.0.1:3425/v1/chat/completions"

API_KEY = os.getenv("MAGPIE_API_KEY", "magpie-acme")

DEFAULT_MODEL = "kilo/nvidia/nemotron-3.5-lightning:free"

# ==============================
# 二、项目标题
# ==============================

# ==============================
# 三、侧边栏导航
# ==============================

logo_html = """
<div style="
    text-align:center;
    padding:22px 8px 24px 8px;
    margin-bottom:16px;
    border-bottom:1px solid #B68A4A;
">
    <div style="
        width:62px;
        height:62px;
        line-height:62px;
        margin:0 auto 12px auto;
        border-radius:50%;
        background:linear-gradient(135deg,#D6B16D,#94652D);
        color:#351016;
        font-size:36px;
        font-weight:bold;
    ">★</div>

    <div style="color:#F5D79B;font-size:23px;font-weight:bold;">
        &#25968;&#23383;&#38271;&#24449;
    </div>

    <div style="color:#E8BD78;font-size:17px;margin-top:5px;">
        &#34164;&#28779;&#26234;&#34892;
    </div>

    <div style="color:#C9AA82;font-size:11px;margin-top:12px;">
        &#35753;&#21382;&#21490;&#22312;AI&#26102;&#20195;&#37325;&#26032;&#34987;&#30475;&#35265;
    </div>
</div>
"""

st.sidebar.html(logo_html)

page = st.sidebar.radio(
    "请选择功能",
    [
        "首页",
        "长征路线",
        "历史知识",
        "AI智能讲解",
        "互动学习",
        "学习报告",
        "AI学习推荐"
    ]
)

# ==============================
# 四、首页
# ==============================

if page == "首页":

    # 首页科技红金视觉样式
        st.html("""
            <div style="
                background:linear-gradient(135deg,#26080D,#57151D,#351016);
                border:1px solid #B68A4A;
                border-radius:16px;
                padding:48px 24px;
                color:#F8E8CF;
                text-align:center;
                box-shadow:0 8px 30px rgba(0,0,0,0.25);
                position:relative;
                overflow:hidden;
            ">
                <div style="
                    color:#E8BD78;
                    letter-spacing:5px;
                    font-size:13px;
                    margin-bottom:22px;
                ">
                    THE LONG MARCH · DIGITAL HERITAGE
                </div>

                <div style="
                    font-size:52px;
                    font-weight:800;
                    letter-spacing:8px;
                    line-height:1.5;
                    color:#FFFFFF;
                    display:block;
                    visibility:visible;
                    opacity:1;
                ">
                <div style="font-size:52px;font-weight:800;color:#FFFFFF;display:block;">
                    <span>数字长征</span>
                </div>
                </div>

                <div style="
                    font-size:clamp(22px,3vw,32px);
                    font-weight:600;
                    letter-spacing:12px;
                    color:#E8BD78;
                    margin-top:4px;
                ">
                    薪火智行
                </div>

                <div style="
                    width:110px;
                    height:2px;
                    background:linear-gradient(90deg,transparent,#D9A85E,transparent);
                    margin:24px auto;
                "></div>

                <div style="
                    font-size:16px;
                    line-height:2;
                    color:#E8D5BC;
                    letter-spacing:1px;
                ">
                    以人工智能为技术引擎，以长征历史为知识脉络，<br>
                    探索红色文化数字化传播与沉浸式互动学习新模式。
                </div>

                <div style="
                    margin-top:30px;
                    color:#D9B99C;
                    font-size:12px;
                    letter-spacing:3px;
                ">
                    传承红色基因 · 赓续长征精神
                </div>
            </div>
        """)
        # 核心功能展示
        st.markdown(
            '<div class="section-title">✦ 核心功能 · CORE FEATURES</div>',
            unsafe_allow_html=True
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            <div class="feature-card">
                <div class="feature-name">✧ AI智能讲解</div>
                <div class="feature-desc">
                    接入大语言模型与本地历史知识库，
                    探索长征历史知识。
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <div class="feature-name">✧ 互动知识学习</div>
                <div class="feature-desc">
                    随机答题、自动评分、错题记录，
                    在互动中巩固历史知识。
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="feature-card">
                <div class="feature-name">✧ 数字长征路线</div>
                <div class="feature-desc">
                    通过历史节点时间轴，
                    了解长征重要事件与历史足迹。
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="feature-card">
                <div class="feature-name">✧ AI学习推荐</div>
                <div class="feature-desc">
                    分析个人答题表现，
                    生成针对性的学习建议。
                </div>
            </div>
            """, unsafe_allow_html=True)



        # 平台运行数据
        st.markdown(
            '<div class="section-title">✦ 平台运行概况 · PLATFORM OVERVIEW</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("核心学习模块", "6个")
        col2.metric("模型接入状态", "已配置")
        col3.metric("历史路线节点", "10个")

        st.markdown("---")

        st.markdown(
            "<div style='text-align:center;color:#A18A75;"
            "font-size:13px;padding:15px;'>"
            "数字长征 · 薪火智行 | 弘扬长征精神 · 赓续红色血脉"
            "</div>",
            unsafe_allow_html=True
        )


    # ==============================
    # 五、长征路线
    # ==============================
elif page == "长征路线":

    st.header("数字长征：红军长征历史路线")

    st.markdown(
        "沿着历史足迹，回顾中央红军长征途中具有代表性的十个重要节点。"
    )

    route_nodes = [
        {
            "name": "瑞金",
            "time": "1934年10月",
            "event": "中央红军从中央革命根据地出发，开始长征。"
        },
        {
            "name": "湘江",
            "time": "1934年11月",
            "event": "中央红军突破国民党军队设置的湘江封锁线，付出了重大牺牲。"
        },
        {
            "name": "遵义",
            "time": "1935年1月",
            "event": "遵义会议召开，在中国共产党历史上具有重要转折意义。"
        },
        {
            "name": "赤水河",
            "time": "1935年1月至3月",
            "event": "中央红军四渡赤水，灵活机动地摆脱敌军围追堵截。"
        },
        {
            "name": "金沙江",
            "time": "1935年5月",
            "event": "中央红军巧渡金沙江，摆脱了数十万敌军的围追堵截。"
        },
        {
            "name": "大渡河与泸定桥",
            "time": "1935年5月",
            "event": "红军强渡大渡河，飞夺泸定桥，打开北上通道。"
        },
        {
            "name": "夹金山",
            "time": "1935年6月",
            "event": "红军翻越夹金山，克服高寒、缺氧等自然困难。"
        },
        {
            "name": "懋功",
            "time": "1935年6月",
            "event": "中央红军与红四方面军会师。"
        },
        {
            "name": "吴起镇",
            "time": "1935年10月",
            "event": "中央红军到达陕北吴起镇，中央红军长征胜利结束。"
        },
        {
            "name": "会宁与将台堡",
            "time": "1936年10月",
            "event": "红军三大主力先后会师，标志着红军长征胜利结束。"
        }
    ]

    st.subheader("长征历史时间轴")

    for i, node in enumerate(route_nodes, 1):

        with st.expander(
            f"第{i}站：{node['name']}｜{node['time']}"
        ):
            st.write(node["event"])

    st.divider()

    st.subheader("长征历史节点互动探索")

    selected_node = st.selectbox(
        "请选择一个历史节点，深入了解：",
        [node["name"] for node in route_nodes],
        key="route_node_select"
    )

    selected_info = next(
        node for node in route_nodes
        if node["name"] == selected_node
    )

    st.success(f"你当前探索的节点：{selected_info['name']}")
    st.write(f"**历史时间：** {selected_info['time']}")
    st.write(f"**历史事件：** {selected_info['event']}")
    st.write("**长征精神启示:**")

    inspiration = {
        "瑞金": "坚定理想信念，把个人理想融入国家发展和民族复兴事业。",
        "湘江": "铭记革命先辈的牺牲与奉献，珍惜来之不易的幸福生活。",
        "遵义": "坚持实事求是，勇于独立思考，在关键时刻敢于担当。",
        "赤水河": "面对复杂困难保持灵活应变的能力，不断寻找解决问题的新路径。",
        "金沙江": "坚定目标、把握机遇，在困难面前保持战略定力。",
        "大渡河与泸定桥": "面对艰难险阻勇往直前，培养迎难而上的奋斗精神。",
        "夹金山": "锤炼坚韧意志，在艰苦环境中磨炼自身能力。",
        "懋功": "珍视团结协作，增强集体意识和团队凝聚力。",
        "吴起镇": "坚持不懈、脚踏实地，把阶段性成果转化为继续前进的动力。",
        "会宁与将台堡": "传承团结奋斗的精神，将个人成长与集体使命紧密结合。"
    }

    st.info(inspiration[selected_node])

elif page == "历史知识":
    # 历史知识页面输入框主题
    st.markdown("""
    <style>
    /* 历史知识正文容器 */
    .st-key-history_content {
        background: rgba(38, 8, 13, 0.88) !important;
        border: 1px solid #B68A4A !important;
        border-radius: 14px !important;
        padding: 18px !important;
    }

    .st-key-history_content p,
    .st-key-history_content li {
        color: #F8E8CF !important;
    }

    /* 历史知识正文标题 */
    .st-key-history_content h1,
    .st-key-history_content h2,
    .st-key-history_content h3 {
        color: #E8BD78 !important;
    }
    /* 历史资料搜索框 */
    .st-key-history_search input {
        background-color: rgba(38, 8, 13, 0.88) !important;
        color: #F8E8CF !important;
        border: 1px solid #B68A4A !important;
        border-radius: 8px !important;
    }

    .st-key-history_search input::placeholder {
        color: #D9B16F !important;
    }

    /* 历史资料选择框 */
    .st-key-history_document_select [data-baseweb="select"] > div {
        background-color: rgba(38, 8, 13, 0.88) !important;
        border: 1px solid #B68A4A !important;
    }

    .st-key-history_document_select [data-baseweb="select"] * {
        color: #F8E8CF !important;
    }
    /* 知识库加载提示框 */
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlert"] > div > div {
        background-color: rgba(38, 8, 13, 0.95) !important;
        border-color: #B68A4A !important;
        border-radius: 10px !important;
    }

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #F8E8CF !important;
    }

    /* 历史资料下拉选择框 */
    .st-key-history_document_select [data-baseweb="select"],
    .st-key-history_document_select [data-baseweb="select"] > div,
    .st-key-history_document_select [data-baseweb="select"] div {
        background-color: #451018 !important;
        border-color: #B68A4A !important;
    }

    .st-key-history_document_select [data-baseweb="select"] * {
        color: #F8E8CF !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.caption("系统已收录长征历史基础、重大事件、历史人物、路线地理与长征精神等专题资料。")

    documents = load_knowledge()

    if not documents:
        st.warning("暂未读取到知识库资料，请检查 knowledge_base 文件夹。")
    else:
        st.success(f"知识库已加载 {len(documents)} 份历史资料")
        # 历史资料关键词搜索
        search_keyword = st.text_input(
            "🔍 搜索长征历史资料",
            placeholder="输入历史事件、人物或关键词……",
            key="history_search"
        )

        if search_keyword.strip():
            matched_documents = [
                doc for doc in documents
                if search_keyword.strip().lower() in
                (doc["title"] + doc["content"]).lower()
            ]

            st.markdown(f"### 搜索结果（{len(matched_documents)}份）")

            if matched_documents:
                for doc in matched_documents:
                    with st.expander(doc["title"]):
                        st.markdown(doc["content"])
            else:
                st.info("没有找到相关资料，请尝试其他关键词。")

        # 按文件夹分类
        categories = {}

        for document in documents:
            category = Path(document["source"]).parent.name
            categories.setdefault(category, []).append(document)

        category_names = list(categories.keys())

        st.markdown("### ✦ 长征历史专题")

        category_names = list(categories.keys())

        category_counts = {
            name: len(docs)
            for name, docs in categories.items()
        }

        category_options = [
            f"✧ {name}（{category_counts[name]}份资料）"
            for name in category_names
        ]

        selected_option = st.radio(
            "请选择一个专题进行探索",
            category_options,
            horizontal=False,
            label_visibility="collapsed",
            key="history_category_radio"
        )

        selected_category = category_names[
            category_options.index(selected_option)
        ]

        selected_documents = categories[selected_category]

        selected_title = st.selectbox(
            "选择历史资料",
            [doc["title"] for doc in selected_documents],
            key="history_document_select"
        )

        selected_document = next(
            doc for doc in selected_documents
            if doc["title"] == selected_title
        )
        st.markdown("---")

        st.markdown(
            f"""
            <div style="
                background:linear-gradient(135deg,#3A1118,#57151D,#351016);
                border:1px solid #B68A4A;
                border-radius:14px;
                padding:22px;
                margin:15px 0;
            ">
                <div style="
                    color:#E8BD78;
                    font-size:13px;
                    letter-spacing:3px;
                    margin-bottom:12px;
                ">
                    LONG MARCH · HISTORY ARCHIVE
                </div>
                <div style="
                    color:#F8E8CF;
                    font-size:25px;
                    font-weight:bold;
                    line-height:1.6;
                ">
                    {selected_document["title"]}
                </div>
                <div style="
                    color:#D9B99C;
                    font-size:13px;
                    margin-top:10px;
                ">
                    历史专题资料 · 原始知识库内容
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


        with st.container(border=True):
            st.markdown(
                selected_document["content"]
            )

# 七、AI智能讲解
# ==============================

elif page == "AI智能讲解":
    st.markdown("""
    <style>
    h1, h2, h3 {
        color: #F0C878 !important;
        text-shadow: 0 2px 8px rgba(0,0,0,0.9) !important;
    }
    [data-testid="stCaptionContainer"] p {
        color: #FFFFFF !important;
        font-size: 15px !important;
    }
    [data-testid="stCaptionContainer"] p {
        color: #FFFFFF !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.header("🤖 AI长征历史讲解员")

    st.caption(
        "与AI讲解员对话，探索长征历史，感悟长征精神。"
    )

    # 展示2D男虚拟讲解员
    # 2D男讲解员动态展示
    # 初始化最新讲解内容
    if "latest_answer" not in st.session_state:
        st.session_state["latest_answer"] = "你好！我是长征历史AI讲解员。请输入你想了解的问题，让我们一起探索长征历史。"

    # 人物与讲解内容左右布局
    guide_col, answer_col = st.columns([1, 2])

    with guide_col:
        st.markdown("""
        <style>
        @keyframes guide_float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }

        .guide-character {
            display: flex;
            justify-content: center;
            align-items: center;
            animation: guide_float 3s ease-in-out infinite;
        }

        .guide-character.speaking {
            animation: guide_float 1.2s ease-in-out infinite;
            transform: scale(1.06);
        }

        .guide-character img {
            width: 100%;
            max-width: 320px;
            object-fit: contain;
        }
        </style>
        """, unsafe_allow_html=True)

        guide_image = Path("assets/male_guide.png")
        guide_base64 = base64.b64encode(
            guide_image.read_bytes()
        ).decode("utf-8")

        guide_class = (
            "guide-character speaking"
            if st.session_state.get("guide_speaking", False)
            else "guide-character"
        )

        st.markdown(
            f"""
            <div class="{guide_class}">
                <img src="data:image/png;base64,{guide_base64}">
            </div>
            """,
            unsafe_allow_html=True
        )

    with answer_col:
        st.markdown("""
        <div style="
            background:linear-gradient(135deg,#3A1018,#641D28);
            border:1px solid #B68A4A;
            border-radius:14px 14px 0 0;
            padding:16px 20px;
            color:#F8E8CF;
            font-size:20px;
            font-weight:bold;
            letter-spacing:2px;
        ">
            📖 AI历史讲解
        </div>
        """, unsafe_allow_html=True)

        answer_display = st.empty()
        st.markdown("""
        <style>
        .answer-panel {
            background: rgba(38, 8, 13, 0.88);
            border: 1px solid #B68A4A;
            border-radius: 0 0 14px 14px;
            padding: 20px;
            color: #F8E8CF;
            line-height: 1.9;
            min-height: 300px;
            max-height: 420px;
            overflow-y: auto;
            overflow-wrap: break-word;
        }
        </style>
        """, unsafe_allow_html=True)

        answer_display.markdown(
            f"""
            <div class="answer-panel">
                {st.session_state["latest_answer"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    # 模型选择
    model = st.selectbox(
        "选择AI模型",
        [
            DEFAULT_MODEL
        ],
        format_func=lambda x: "Kilo · Nemotron 3.5 Lightning（已测试）"
    )

    st.caption(f"当前模型：{model}")

    st.markdown("---")

    # 初始化对话记录
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # 清空对话
    if st.button("清空对话"):
        st.session_state.messages = []
        st.rerun()

    # 历史讲解员角色设定
    system_prompt = """
    你是数字长征·薪火智行平台的AI历史讲解员。

    你的主要任务是帮助青年学生学习中国工农红军长征历史，
    理解长征精神。

    请遵守以下规则：

    1. 历史事实必须严谨，不得编造历史事件、人物和数据。
    2. 使用清晰、自然、适合大学生理解的中文回答。
    3. 可以讲解长征背景、重要战役、历史人物和关键节点。
    4. 对于存在争议或不确定的信息，应明确说明。
    5. 不知道的内容应如实说明，不要猜测。
    6. 适当联系青年成长与长征精神，但不要空洞说教。
    7. 可以通过提问、知识测验等方式增强互动。
    8. 当前尚未接入完整历史知识库，不得声称回答已经经过知识库核验。
    """

    # 显示历史对话
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(
                f'<div style="color:#F8E8CF !important;'
                f'font-size:16px;line-height:1.9;">'
                f'{message["content"]}</div>',
                unsafe_allow_html=True
            )

    # 用户输入
    user_input = st.chat_input(
        "请输入你想了解的长征历史问题……"
    )

    if user_input:

        # 保存用户问题
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        # 调用 Magpie API
        with st.chat_message("assistant"):
            st.session_state["guide_speaking"] = True

            with st.spinner("AI讲解员正在思考……"):

                try:
                    # 从本地知识库检索相关资料
                    knowledge_results = retrieve_knowledge(user_input, top_k=3)

                    # 整理检索结果
                    if knowledge_results:
                        knowledge_context = "\n\n".join([
                            f"资料来源：{item['source']}\n相关内容：{item['content']}"
                            for item in knowledge_results
                        ])
                    else:
                        knowledge_context = "当前知识库中没有检索到与该问题直接相关的资料。"

                    # 将检索资料加入系统提示词
                    enhanced_system_prompt = system_prompt + f"""

                    以下是从本地长征历史知识库检索到的参考资料：

                    {knowledge_context}

                    回答要求：
                    1. 优先依据上述参考资料回答。
                    2. 如果资料没有提供足够信息，明确说明当前知识库资料不足，不要编造史实。
                    3. 回答结束时注明参考资料来源。
                    4. 区分知识库资料与模型补充的背景知识。
                    """
                    messages = [
                        {
                            "role": "system",
                            "content": enhanced_system_prompt 
                        }
                    ]

                    # 保留最近的对话上下文
                    messages.extend(
                        st.session_state.messages[-10:]
                    )

                    response = requests.post(
                        API_URL,
                        headers={
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": model,
                            "messages": messages,
                            "stream": False
                        },
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result["choices"][0]["message"]["content"]
                    st.session_state["latest_answer"] = answer
                    answer_display.markdown(
                        f"""
                        <div class="answer-panel">
                            {answer}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f'<div style="color:#F8E8CF !important;'
                        f'font-size:16px;line-height:1.9;">'
                        f'{answer}</div>',
                        unsafe_allow_html=True
                    )

                    # 保存AI回答
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })
                    st.session_state["guide_speaking"] = False

                except requests.exceptions.Timeout:

                    st.error("请求超时，请稍后重试。")
                    st.session_state["guide_speaking"] = False

                except requests.exceptions.RequestException as e:

                    st.error(f"模型接口调用失败：{e}")
                    st.session_state["guide_speaking"] = False

                except (KeyError, IndexError, ValueError):

                    st.error("模型返回的数据格式异常，请检查API响应。")
                    st.session_state["guide_speaking"] = False


# ==============================
# 八、互动学习
# ==============================

elif page == "互动学习":

    import random

    st.header("长征知识互动测试")
    st.caption("从长征历史知识库中随机抽题，在答题中学习长征历史。")

    # 初始化答题记录
    if "total_questions" not in st.session_state:
        st.session_state.total_questions = 0

    if "correct_questions" not in st.session_state:
        st.session_state.correct_questions = 0

    if "wrong_questions" not in st.session_state:
        st.session_state.wrong_questions = []

    if "current_question" not in st.session_state:
        st.session_state.current_question = random.choice(QUIZ_BANK)

    if "question_submitted" not in st.session_state:
        st.session_state.question_submitted = False

    question = st.session_state.current_question

    st.markdown(f"### 专题：{question['category']}")
    st.subheader(question["question"])

    answer = st.radio(
        "请选择你的答案：",
        question["options"],
        key="current_answer"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("提交答案", use_container_width=True):

            if not st.session_state.question_submitted:

                st.session_state.total_questions += 1

                if answer == question["answer"]:
                    st.session_state.correct_questions += 1
                    st.session_state.answer_result = True
                else:
                    st.session_state.answer_result = False
                    st.session_state.wrong_questions.append({
                        "question": question["question"],
                        "your_answer": answer,
                        "correct_answer": question["answer"]
                    })

                st.session_state.question_submitted = True

    with col2:
        if st.button("下一题", use_container_width=True):

            st.session_state.current_question = random.choice(QUIZ_BANK)
            st.session_state.question_submitted = False
            st.rerun()

    # 显示答题反馈
    if st.session_state.question_submitted:

        if st.session_state.answer_result:
            st.success("回答正确！")
        else:
            st.error(
                f"回答错误！正确答案是：{question['answer']}"
            )

        st.info(f"答案解析：{question['explanation']}")

    # 学习成绩
    st.divider()
    st.subheader("我的学习成绩")

    total = st.session_state.total_questions
    correct = st.session_state.correct_questions
    accuracy = correct / total * 100 if total else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("答题数量", total)
    col2.metric("正确数量", correct)
    col3.metric("正确率", f"{accuracy:.1f}%")

    # 错题记录
    st.divider()
    st.subheader("我的错题记录")

    if st.session_state.wrong_questions:

        for index, item in enumerate(
            st.session_state.wrong_questions, 1
        ):
            with st.expander(f"错题 {index}：{item['question']}"):
                st.write(f"你的答案：{item['your_answer']}")
                st.write(f"正确答案：{item['correct_answer']}")

    else:
        st.write("暂时没有错题，继续保持！")

# ==============================
# 九、学习报告
# ==============================

elif page == "学习报告":

    st.header("个人学习报告")
    st.caption("根据你的长征知识互动测试记录生成学习报告。")

    # 读取答题数据
    total = st.session_state.get("total_questions", 0)
    correct = st.session_state.get("correct_questions", 0)
    wrong = st.session_state.get("wrong_questions", [])

    accuracy = correct / total if total > 0 else 0

    # 学习数据展示
    st.subheader("一、学习数据统计")

    col1, col2, col3 = st.columns(3)

    col1.metric("累计答题", f"{total}题")
    col2.metric("答题正确", f"{correct}题")
    col3.metric("正确率", f"{accuracy * 100:.1f}%")

    # 学习进度
    st.divider()
    st.subheader("二、学习进度")

    progress = min(total / 15, 1.0)

    st.progress(progress)
    st.write(f"已完成 {total} / 15 题")

    # 学习评价
    st.divider()
    st.subheader("三、个人学习评价")

    if total == 0:
        evaluation_title = "暂未开始学习"
        evaluation_text = "你还没有答题记录，先去互动学习页面完成几道题吧！"
        suggestion_text = "完成答题后，系统将为你生成个人学习评价。"

    elif accuracy >= 0.8:
        evaluation_title = "学习表现优秀"
        evaluation_text = "你对长征历史知识已经有了较好的掌握。"
        suggestion_text = "建议继续深入学习重大历史事件和长征精神专题。"

    elif accuracy >= 0.6:
        evaluation_title = "学习表现良好"
        evaluation_text = "你已经掌握了部分长征历史知识。"
        suggestion_text = "建议结合错题解析，进一步巩固薄弱知识点。"

    else:
        evaluation_title = "仍有提升空间"
        evaluation_text = "目前还有较大的提升空间。"
        suggestion_text = "建议重新学习长征历史基础知识，并通过反复练习加深理解。"

    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, rgba(87,21,29,0.96), rgba(38,8,13,0.96));
        border: 1px solid #B68A4A;
        border-radius: 12px;
        padding: 20px 22px;
        margin: 12px 0;
        box-shadow: 0 4px 14px rgba(0,0,0,0.25);
    ">
        <div style="
            color: #E8BD78;
            font-size: 19px;
            font-weight: bold;
            margin-bottom: 12px;
        ">
            ✦ {evaluation_title}
        </div>
        <div style="
            color: #F8E8CF;
            font-size: 16px;
            line-height: 1.8;
        ">
            {evaluation_text}
        </div>
        <div style="
            color: #D9B16F;
            font-size: 14px;
            margin-top: 10px;
            line-height: 1.8;
        ">
            {suggestion_text}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 错题回顾
    st.divider()
    st.subheader("四、错题回顾")

    if wrong:

        for index, item in enumerate(wrong, 1):

            with st.expander(f"错题 {index}：{item['question']}"):

                st.write(f"你的答案：{item['your_answer']}")
                st.write(f"正确答案：{item['correct_answer']}")

    else:
        st.write("暂无错题记录，继续保持！")
elif page == "AI学习推荐":

    st.header("AI个性化学习推荐")

    st.caption("根据你的长征知识答题记录，生成专属学习建议。")

    if st.button("生成我的学习建议"):

        total = st.session_state.get("total_questions", 0)
        correct = st.session_state.get("correct_questions", 0)
        wrong = st.session_state.get("wrong_questions", [])

        accuracy = correct / total * 100 if total > 0 else 0

        if total == 0:
            st.warning("你还没有答题记录，请先前往互动学习页面完成答题。")

        else:
            st.info("正在生成个性化学习建议，请稍候……")

            wrong_text = "\n".join([
                f"题目：{item['question']}；"
                f"我的答案：{item['your_answer']}；"
                f"正确答案：{item['correct_answer']}"
                for item in wrong
            ])

            prompt = f"""
你是一名长征历史知识学习辅导员。

请根据以下学习数据，为学生生成个性化学习建议。

答题数量：{total}
正确数量：{correct}
正确率：{accuracy:.1f}%

错题记录：
{wrong_text if wrong_text else "暂无错题"}

请完成：
1. 分析当前学习情况。
2. 指出需要加强的知识方向。
3. 推荐具体的学习内容。
4. 制定三个可执行的学习任务。

要求：中文回答，内容具体，鼓励学生深入学习长征历史。
"""

            try:
                response = requests.post(
                    API_URL,
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": DEFAULT_MODEL,
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        "stream": False
                    },
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                recommendation = result["choices"][0]["message"]["content"]

                st.subheader("你的专属学习建议")
                st.markdown(recommendation)

            except requests.exceptions.Timeout:
                st.error("请求超时，请稍后重试。")

            except requests.exceptions.RequestException as e:
                st.error(f"模型接口调用失败：{e}")

            except (KeyError, IndexError, ValueError):
                st.error("模型返回的数据格式异常，请检查API响应。")