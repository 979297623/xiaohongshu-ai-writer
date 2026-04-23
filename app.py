# ==================== 1. 导入依赖（顺序不能乱） ====================
import sys
import os

# 【修复2】正确屏蔽日志（不破坏 stdin）
if getattr(sys, 'frozen', False):
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    # 只屏蔽 stderr，不碰 stdin
    sys.stderr = open(os.devnull, 'w')

import streamlit as st
import requests
from dotenv import load_dotenv

# ==================== 3. 加载配置 ====================
load_dotenv()
API_KEY = os.getenv("DOUBAO_API_KEY")

# ==================== 4. 小红书文案知识库 ====================
HOT_KNOWLEDGE = """
【核心爆款公式库 - 通用】
1. 数字冲击型：[3-5个] [神技巧/秘诀] | [颠覆认知/巨有效]
2. 痛点直击型：[黄皮/油头/矮个子] 救星！| [别再乱买了]
3. 场景代入型：[早八/通勤/学生党] 闭眼入 | [5分钟搞定]
4. 反差对比型：[买前vs买后] | [普通人vs明星]
5. 情绪共鸣型：谁懂啊！| [后悔没早知道] | [哭了]

【七大赛道爆款结构】
==== 穿搭 ====
标题突出身材、显瘦、平价、通勤；内容多用场景+对比+人群标签。
==== 美妆 ====
标题突出黄皮、平价、平替、新手、伪素颜；内容突出效果+步骤。
==== 美食 ====
标题突出快手、减脂、平价、懒人菜；内容突出简单、好吃、低成本。
==== 家居 ====
标题突出租房、收纳、平价好物、幸福感；内容突出实用+性价比。
==== 职场 ====
标题突出搞钱、效率、副业、信息差；内容突出干货+可执行。
==== 健身 ====
标题突出不节食、高效、居家、大基数；内容突出安全+易坚持。
==== 探店 ====
标题突出宝藏店、平价、本地人推荐；内容突出环境+口味+价格。

【文案风格要求】
多用emoji，短句分行，口语化，有引导互动，结尾带话题标签。
"""

# ==================== 5. 页面配置 ====================
st.set_page_config(
    page_title="小红薯爆文助手",
    page_icon="🍠",
    layout="centered"
)

# ==================== 基础样式 ====================
st.markdown("""
<style>
* {font-family: "Microsoft YaHei", sans-serif !important;}
.main .block-container {
    padding: 2rem 1rem !important;
    max-width: 680px !important;
    margin: 0 auto;
}
.stButton>button {
    border-radius: 10px;
    height: 3.2rem;
    font-size: 1rem;
}
#MainMenu, footer, header {visibility: hidden; height: 0;}
</style>
""", unsafe_allow_html=True)

# ==================== 标题 ====================
st.markdown("""
<div style='text-align: center; margin-bottom: 24px;'>
    <h1 style='margin:0; padding:0; font-size: 26px;'>🍠 小红薯爆文助手</h1>
    <p style='font-size:16px; color:#666; margin-top:6px;'>文案 + 封面图 一站式生成</p>
</div>
""", unsafe_allow_html=True)

# ==================== 生成模式 ====================
gen_mode = st.selectbox("生成模式", [
    "仅文案",
    "文案 + 封面图"
])

# ==================== 功能选项 ====================
col1, col2 = st.columns(2)
with col1:
    func = st.selectbox("文案功能", [
        "爆款标题", "笔记正文", "热门标签", "文案润色", "爆款复刻"
    ])
with col2:
    style = st.selectbox("风格", [
        "高级感", "接地气", "吸睛款", "温柔治愈", "搞笑活泼"
    ])

track = st.selectbox("所属赛道", [
    "穿搭", "美妆", "美食", "家居生活", "职场知识", "健身减脂", "探店"
])

st.divider()

# ==================== 输入 ====================
st.markdown("#### 📝 输入关键词")
keyword = st.text_input(
    label="",
    placeholder="例如：春季通勤穿搭、长沙美食探店、黄皮口红",
    label_visibility="collapsed"
)

run_btn = st.button("🚀 一键生成", type="primary", use_container_width=True)

# ==================== 1. 文案生成（稳定版） ====================
def gen_caption(keyword):
    if not API_KEY:
        return "❌ 请在 .env 文件中配置 DOUBAO_API_KEY"

    prompt_map = {
        "爆款标题": f"为【{keyword}】生成3条小红书{track}爆款标题，{style}风格",
        "笔记正文": f"为【{keyword}】写一篇完整{track}小红书笔记，{style}风格",
        "热门标签": f"为【{keyword}】生成{track}相关热门标签",
        "文案润色": f"把【{keyword}】润成小红书爆款文案",
        "爆款复刻": f"根据{track}爆款结构，为【{keyword}】写原创文案"
    }

    sys_prompt = f"""
你是专业小红书运营师，严格遵循爆款逻辑：
{HOT_KNOWLEDGE}
需求：{prompt_map[func]}
要求：口语化、带emoji、排版清爽、直接给结果。
"""
    try:
        resp = requests.post(
            url="https://ark.cn-beijing.volces.com/api/v3/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "ep-20260402120433-jf5rj",
                "messages": [{"role": "user", "content": sys_prompt}],
                "temperature": 0.7,
                "max_tokens": 1500
            },
            timeout=30
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"❌ 文案生成失败：{str(e)}"

# ==================== 新增：从文案中提取图片提示词 ====================
def extract_image_prompt_from_caption(caption):
    try:
        # 用大模型分析文案，提取视觉元素
        sys_prompt = f"""
分析下面这篇小红书笔记文案，帮我提取出最适合做封面图的视觉元素：
1. 核心主体是什么（人物/食物/物品/场景）
2. 场景环境是什么
3. 主要颜色/氛围是什么
4. 用一句话总结成适合AI绘图的prompt，简短精炼，不要超过30字
只输出结果，不要解释。

文案：{caption[:500]}
"""
        resp = requests.post(
            url="https://ark.cn-beijing.volces.com/api/v3/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "ep-20260402120433-jf5rj",
                "messages": [{"role": "user", "content": sys_prompt}],
                "temperature": 0.3,
                "max_tokens": 100
            },
            timeout=20
        )
        return resp.json()["choices"][0]["message"]["content"].strip()
    except:
        # 失败了就 fallback 到关键词
        return keyword

# ==================== 2. 图片生成（根据文案内容生成） ====================
def gen_image_from_caption(caption):
    if not API_KEY:
        return None

    try:
        api_url = "https://ark.cn-beijing.volces.com/api/v3/images/generations"

        # 第一步：从文案提取视觉元素
        visual_prompt = extract_image_prompt_from_caption(caption)

        # 各赛道精致风格
        style_prompts = {
            "穿搭": "简约高级感穿搭封面，浅色系干净背景，氛围感人物，柔和自然光，ins风，构图舒展，低饱和度，细腻质感，留白充足",
            "美妆": "美妆质感特写，清透高级妆容，柔光打光，干净纯色背景，皮肤细腻，高级简约，精致氛围感",
            "美食": "美食治愈系封面，明亮暖调，摆盘精致，柔和阴影，干净桌面，诱人食欲，ins简约风，高清质感",
            "家居生活": "明亮整洁家居空间，北欧简约风，温柔治愈氛围，浅色系，干净通透，高级质感",
            "职场知识": "极简商务高级风，冷淡轻奢质感，留白充足，线条干净，柔和配色，简约大气",
            "健身减脂": "运动健康氛围感，明亮干净，阳光活力，简约背景，高级低饱和，清新自然",
            "探店": "温暖治愈探店氛围，明亮柔和光线，环境整洁舒适，ins风，生活感高级画面"
        }

        base_style = style_prompts.get(track, "高级简约，明亮干净，小红书爆款封面")
        prompt = f"""
{base_style}，{visual_prompt}，整体风格：{style}，
竖版构图，高清8K，细节丰富，质感细腻，无任何文字，无标题，无logo，无水印，无字体
""".strip()

        # 负面提示：严禁出现任何文字！严禁扭曲！
        negative_prompt = """
任何文字，汉字，英文，数字，水印，logo，标题，
丑陋，变形，模糊，扭曲，歪斜，错位，杂乱，低分辨率，
刺眼颜色，土味，噪点，低质，复杂背景
"""

        res = requests.post(
            api_url,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "ep-20260409015419-drrlz",
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "size": "1024x1792",
                "steps": 28
            },
            timeout=60
        )
        res.raise_for_status()
        data = res.json()
        if "data" in data and len(data["data"]) > 0:
            return data["data"][0]["url"]
        return None
    except Exception as e:
        print(f"图片生成错误: {e}")
        return None

# ==================== 执行逻辑 ====================
if run_btn and keyword.strip():
    with st.spinner("正在生成文案..."):
        # 1. 先生成文案
        caption = gen_caption(keyword.strip())
        st.subheader("✅ 文案")
        st.write(caption)

        # 2. 再根据文案生成图片
        if gen_mode == "文案 + 封面图":
            with st.spinner("正在根据文案生成封面图..."):
                st.divider()
                st.subheader("🖼️ 封面图")
                img_url = gen_image_from_caption(caption)  # 传入文案！
                if img_url:
                    st.image(img_url, use_container_width=True)
                else:
                    st.info("⚠️ 图片生成失败（检查API_KEY/模型权限）")

st.divider()
st.caption("💡 生成后可直接复制用于小红书发布")

if __name__ == "__main__":
    import sys
    import os
    from streamlit.web import cli as stcli

    # 防止在打包环境中重复启动
    if getattr(sys, 'frozen', False):
        if hasattr(sys, '_streamlit_started'):
            sys.exit(0)
        sys._streamlit_started = True
        temp_dir = sys._MEIPASS
        os.chdir(temp_dir)
        script_path = "app.py"
        sys.argv = ["streamlit", "run", script_path, "--server.address", "0.0.0.0", "--server.port", "8501"]
    else:
        script_path = __file__
        sys.argv = ["streamlit", "run", script_path, "--server.address", "0.0.0.0", "--server.port", "8501"]
    sys.exit(stcli.main())