
import json
import os
import base64
import subprocess
import sys
import tempfile
import calendar as calmod
import time
import http.client
from datetime import date, datetime
import pandas as pd
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode, urlparse
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config"
DATA = ROOT / "data"
CHANNELS_FILE = CONFIG / "channels.json"
CALENDAR_FILE = DATA / "calendar.json"
SCRIPTS_FILE = DATA / "scripts.json"

CONFIG.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)

st.set_page_config(
    page_title="YouTube AI Studio",
    page_icon="▶️",
    layout="wide"
)


# Premium colorful UI theme — Divine Essence Creator Studio
st.markdown(
    """
    <style>
    :root {
        --studio-ink: #251b36;
        --studio-purple: #6d3fd1;
        --studio-pink: #e85d9e;
        --studio-gold: #d6a84f;
        --studio-soft: #fbf7ff;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 5% 0%, rgba(232,93,158,.13), transparent 32%),
            radial-gradient(ellipse at 95% 4%, rgba(109,63,209,.14), transparent 30%),
            linear-gradient(180deg, #fffaff 0%, #f7f5ff 48%, #fff9f4 100%);
        color: var(--studio-ink);
    }

    [data-testid="stHeader"] {
        background: rgba(255,250,255,.78);
        backdrop-filter: blur(12px);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(165deg, #2b1d45 0%, #49266e 48%, #733c78 100%);
        border-right: 1px solid rgba(255,255,255,.14);
    }
    [data-testid="stSidebar"] * {
        color: #fff8ff;
    }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        color: #f5dff4;
    }
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        color: #2b1d45 !important;
        background: #fffaff !important;
        border-radius: 12px !important;
    }

    h1, h2, h3 {
        color: #34204e !important;
        letter-spacing: -.025em;
    }
    h1 {
        background: linear-gradient(90deg, #6d3fd1 0%, #e85d9e 58%, #b8892f 100%);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
    }
    h2, h3 {
        font-weight: 750 !important;
    }

    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 7px;
        padding: 8px 9px;
        background: rgba(255,255,255,.78);
        border: 1px solid rgba(109,63,209,.12);
        border-radius: 16px;
        box-shadow: 0 8px 24px rgba(52,32,78,.06);
    }
    [data-testid="stTabs"] button[data-baseweb="tab"] {
        border-radius: 11px;
        padding: 8px 14px;
        color: #6c5b83;
        font-weight: 650;
        transition: all .18s ease;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:hover {
        background: #f4eaff;
        color: #6d3fd1;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        background: linear-gradient(110deg, #6d3fd1, #b14db4);
        color: white !important;
        box-shadow: 0 5px 14px rgba(109,63,209,.22);
    }
    [data-testid="stTabs"] button[aria-selected="true"] p {
        color: white !important;
    }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background: transparent;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(255,255,255,.96), rgba(255,246,252,.95));
        border: 1px solid rgba(214,168,79,.24);
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 10px 26px rgba(52,32,78,.07);
    }
    [data-testid="stMetricLabel"] {
        color: #7d668f !important;
        font-weight: 650;
    }
    [data-testid="stMetricValue"] {
        color: #6d3fd1 !important;
        font-weight: 800;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 18px !important;
        border-color: rgba(109,63,209,.16) !important;
        box-shadow: 0 8px 24px rgba(52,32,78,.045);
    }
    [data-testid="stAlert"] {
        border-radius: 14px;
    }

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        border-radius: 13px;
        border: 1px solid rgba(109,63,209,.18);
        font-weight: 700;
        transition: transform .15s ease, box-shadow .15s ease;
    }
    .stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        color: white;
        background: linear-gradient(110deg, #6d3fd1 0%, #b14db4 58%, #e85d9e 100%);
        border: 0;
        box-shadow: 0 7px 18px rgba(109,63,209,.24);
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 9px 20px rgba(109,63,209,.16);
        border-color: #b98be8;
    }

    input, textarea, [data-baseweb="select"] > div,
    [data-testid="stDateInput"] input {
        border-radius: 12px !important;
        border-color: rgba(109,63,209,.22) !important;
    }
    input:focus, textarea:focus {
        border-color: #9b6be2 !important;
        box-shadow: 0 0 0 2px rgba(109,63,209,.12) !important;
    }

    [data-testid="stFileUploader"] section {
        background: linear-gradient(135deg, #fff8fd, #f6f0ff);
        border: 1px dashed rgba(109,63,209,.4);
        border-radius: 16px;
    }
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(109,63,209,.15);
        border-radius: 14px;
        overflow: hidden;
    }
    hr {
        border-color: rgba(109,63,209,.13) !important;
    }

    @media (max-width: 768px) {
        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 4px;
            border-radius: 12px;
        }
        [data-testid="stTabs"] button[data-baseweb="tab"] {
            padding: 7px 9px;
            font-size: 13px;
        }
    }
    
    /* Subtle premium motion */
    @keyframes studio-gradient-drift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes studio-soft-glow {
        0%, 100% { opacity: .55; transform: scale(1); }
        50%      { opacity: .9; transform: scale(1.035); }
    }
    @keyframes studio-title-in {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes studio-button-sheen {
        0%   { left: -130%; }
        100% { left: 150%; }
    }

    .stApp {
        background-size: 180% 180%;
        animation: studio-gradient-drift 24s ease-in-out infinite;
    }

    h1 {
        background-size: 220% auto !important;
        animation:
            studio-gradient-drift 12s ease-in-out infinite,
            studio-title-in .65s ease-out both;
    }

    [data-testid="stMetric"] {
        position: relative;
        overflow: hidden;
        transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: rgba(214,168,79,.48);
        box-shadow: 0 14px 32px rgba(52,32,78,.12);
    }
    [data-testid="stMetric"]::after {
        content: "";
        position: absolute;
        inset: -35% -60%;
        pointer-events: none;
        background: linear-gradient(110deg, transparent 42%, rgba(255,255,255,.42) 50%, transparent 58%);
        transform: translateX(-70%) rotate(8deg);
        opacity: 0;
        transition: opacity .25s ease;
    }
    [data-testid="stMetric"]:hover::after {
        opacity: 1;
        animation: studio-button-sheen 1.1s ease forwards;
    }

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        position: relative;
        overflow: hidden;
    }
    .stButton > button[kind="primary"]::after,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]::after {
        content: "";
        position: absolute;
        top: -20%;
        bottom: -20%;
        left: -130%;
        width: 55%;
        background: linear-gradient(100deg, transparent, rgba(255,255,255,.32), transparent);
        transform: skewX(-18deg);
        pointer-events: none;
    }
    .stButton > button[kind="primary"]:hover::after,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover::after {
        animation: studio-button-sheen .85s ease;
    }

    [data-testid="stTabs"] button[data-baseweb="tab"] {
        transition: color .18s ease, background .18s ease, transform .18s ease;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:hover {
        transform: translateY(-1px);
    }

    [data-testid="stSidebar"] {
        background-size: 200% 200%;
        animation: studio-gradient-drift 28s ease-in-out infinite;
    }

    @media (prefers-reduced-motion: reduce) {
        .stApp, h1, [data-testid="stSidebar"] {
            animation: none !important;
        }
        *, *::before, *::after {
            transition-duration: .01ms !important;
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
        }
    }

    .studio-brand {
        display: flex;
        align-items: center;
        gap: 14px;
        margin: 0 0 8px 0;
    }
    .studio-play-logo {
        width: 56px;
        height: 56px;
        flex: 0 0 56px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 12px;
        background: linear-gradient(135deg, #b64db5 0%, #e85d9e 100%);
        box-shadow: 0 8px 20px rgba(182,77,181,.22);
    }
    .studio-play-logo svg {
        width: 28px;
        height: 28px;
        display: block;
        fill: #ffffff;
    }
    .studio-brand-title {
        margin: 0;
        font-size: clamp(30px, 4vw, 44px);
        line-height: 1.12;
        font-weight: 800;
        letter-spacing: -.025em;
        background: linear-gradient(90deg, #6d3fd1 0%, #e85d9e 58%, #b8892f 100%);
        background-size: 200% auto;
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: studio-gradient-shift 8s ease-in-out infinite;
    }
    @keyframes studio-gradient-shift {
        0%, 100% { background-position: 0% center; }
        50% { background-position: 100% center; }
    }
    @media (max-width: 600px) {
        .studio-play-logo { width: 44px; height: 44px; flex-basis: 44px; }
        .studio-brand { gap: 10px; }
    }
    </style>
    """,
    unsafe_allow_html=True
)


def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def open_saved_script_callback(chosen):
    """Queue a saved script and request scrolling to the editor."""
    st.session_state["_scroll_to_script_editor"] = True
    st.session_state["_pending_saved_script"] = {
        "id": chosen.get("id"),
        "content": chosen.get("content", ""),
        "channel": chosen.get("channel", ""),
        "topic": chosen.get("topic", ""),
        "duration": chosen.get("duration", ""),
        "tone": chosen.get("tone", ""),
        "language": chosen.get("language", "")
    }


def generate_with_fallback(client, prompt):
    """
    Use the already-tested Groq provider first for faster generation.
    If Groq is unavailable, try Gemini models as a backup.
    Both providers return an object with an output_text attribute.
    """
    groq_error = None

    # Primary provider: Groq (verified by the standalone connection test).
    try:
        from groq import Groq

        groq_api_key = st.secrets.get("GROQ_API_KEY")
        if groq_api_key:
            groq_client = Groq(
                api_key=groq_api_key,
                timeout=60.0,
                max_retries=1
            )
            groq_response = groq_client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert YouTube content strategist and "
                            "scriptwriter. Follow the user's instructions carefully. "
                            "Write accurate content and do not invent statistics, "
                            "sources, or guaranteed results."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=6000
            )

            generated_text = groq_response.choices[0].message.content or ""
            if generated_text.strip():
                return SimpleNamespace(output_text=generated_text)
            groq_error = RuntimeError("Groq returned an empty response.")
        else:
            groq_error = RuntimeError(
                "GROQ_API_KEY is missing from .streamlit/secrets.toml."
            )
    except Exception as exc:
        groq_error = exc

    # Backup provider: Gemini, when a Gemini client is configured.
    if client is None:
        raise RuntimeError(
            "Groq generation failed and Gemini is not configured. "
            "Check GROQ_API_KEY, or add GEMINI_API_KEY for fallback."
            f" Groq error: {groq_error}"
        )

    gemini_errors = []
    for model in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"):
        try:
            response = client.interactions.create(
                model=model,
                input=prompt
            )
            generated_text = getattr(response, "output_text", "") or ""
            if generated_text.strip():
                return SimpleNamespace(output_text=generated_text)
            gemini_errors.append(f"{model}: empty response")
        except Exception as exc:
            gemini_errors.append(f"{model}: {exc}")

    raise RuntimeError(
        "AI generation failed with both providers. "
        f"Groq error: {groq_error}. "
        f"Gemini errors: {'; '.join(gemini_errors)}"
    )

def youtube_api_get(endpoint, params, api_key):
    """Call YouTube Data API v3 with a clear user-agent and brief retries."""
    query = dict(params)
    query["key"] = api_key
    url = "https://www.googleapis.com/youtube/v3/" + endpoint + "?" + urlencode(query)
    request = Request(
        url,
        headers={
            "User-Agent": "YouTubeAIStudio/1.0 (Streamlit; public-data-client)",
            "Accept": "application/json"
        }
    )
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=35) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            try:
                detail = json.loads(exc.read().decode("utf-8"))
                message = detail.get("error", {}).get("message", str(exc))
            except Exception:
                message = str(exc)
            # API errors such as invalid key or quota are meaningful; don't retry them.
            raise RuntimeError(f"YouTube API error (HTTP {exc.code}): {message}") from exc
        except (URLError, TimeoutError, ConnectionError, http.client.HTTPException, OSError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(
        "YouTube connection was interrupted after 3 attempts. "
        "Check internet/VPN/proxy and try again. Details: " + str(last_error)
    ) from last_error


def normalize_youtube_channel_input(value):
    """Accept a channel ID, @handle, or common YouTube channel URL."""
    raw = (value or "").strip()
    if not raw:
        return "", ""

    if raw.startswith("http://") or raw.startswith("https://"):
        path = urlparse(raw).path.strip("/")
        parts = path.split("/") if path else []
        if len(parts) >= 2 and parts[0].lower() == "channel":
            return "id", parts[1]
        if parts and parts[0].startswith("@"):
            return "forHandle", parts[0].lstrip("@")
        if parts and parts[0].lower() == "user" and len(parts) > 1:
            return "forUsername", parts[1]
        return "", raw

    if raw.startswith("UC"):
        return "id", raw
    if raw.startswith("@"):
        return "forHandle", raw.lstrip("@")
    return "forHandle", raw


def run_skill(script, *args):
    script_path = ROOT / script

    if not script_path.exists():
        return f"Script not found: {script_path}", 1

    try:
        # Force UTF-8 in the child process and decode its output consistently.
        child_env = os.environ.copy()
        child_env["PYTHONIOENCODING"] = "utf-8"
        child_env["PYTHONUTF8"] = "1"

        result = subprocess.run(
            [sys.executable, str(script_path), *map(str, args)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=child_env,
            timeout=60
        )
        output = result.stdout.strip()
        if result.stderr.strip():
            output = (output + "\\n\\n" if output else "") + result.stderr.strip()

        if not output:
            output = (
                f"The tool returned no text (exit code {result.returncode}). "
                "Check the script's error output or run it directly in PowerShell."
            )
        return output, result.returncode
    except subprocess.TimeoutExpired:
        return "The tool timed out after 60 seconds.", 1
    except Exception as exc:
        return f"Could not run {script_path}: {exc}", 1


channels = load_json(CHANNELS_FILE, [])
calendar = load_json(CALENDAR_FILE, [])

st.markdown(
    """<div class="studio-brand">
      <div class="studio-play-logo" aria-label="YouTube play logo">
        <svg viewBox="0 0 24 24" role="img" aria-hidden="true"><path d="M8 5.5v13l10-6.5z"/></svg>
      </div>
      <div class="studio-brand-title">YouTube AI Studio</div>
    </div>""",
    unsafe_allow_html=True,
)
st.caption("One workspace. Multiple YouTube channels.")

# Sidebar: channel management
with st.sidebar:
    st.header("Channel Manager")

    with st.form("add_channel", clear_on_submit=True):
        new_name = st.text_input("Channel name")
        niche = st.text_input("Channel niche")
        language = st.selectbox(
            "Primary language",
            ["English", "Hindi", "Kannada", "Other"]
        )
        audience = st.text_input("Target audience")
        add = st.form_submit_button("Add channel")

        if add:
            if not new_name.strip():
                st.error("Enter a channel name.")
            elif any(c["name"].lower() == new_name.strip().lower()
                     for c in channels):
                st.error("This channel already exists.")
            else:
                channels.append({
                    "name": new_name.strip(),
                    "niche": niche.strip(),
                    "language": language,
                    "audience": audience.strip()
                })
                save_json(CHANNELS_FILE, channels)
                st.success("Channel added.")
                st.rerun()

    if channels:
        selected_name = st.selectbox(
            "Active channel",
            [c["name"] for c in channels]
        )
        active_channel = next(
            c for c in channels if c["name"] == selected_name
        )
        st.caption(f"Niche: {active_channel['niche'] or 'Not set'}")
        st.caption(f"Language: {active_channel['language']}")
    else:
        active_channel = None
        st.info("Add your first channel to get started.")

    st.divider()
    st.caption("YouTube AI Studio · Local development")

# Dashboard
if active_channel:
    st.subheader(f"Welcome to {active_channel['name']}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Managed channels", len(channels))
    col2.metric("Planned content", len(calendar))
    col3.metric("Available skills", 11)
else:
    st.subheader("Welcome to your creator workspace")
    st.write("Add a channel in the sidebar to get started.")

tabs = st.tabs([
    "Dashboard",
    "AI Script Studio",
    "AI SEO Studio",
    "Content Repurposer",
    "Title & Thumbnail",
    "Hook Scorer",
    "Viral Research",
    "Content Calendar",
    "Analytics Analyzer",
    "Thumbnail Studio",
    "Live Channel Stats",
    "Video Performance Dashboard",
    "YouTube Topic Research",
    "AI Thumbnail Generator"
])



# AI Script Studio V2
with tabs[1]:
    st.subheader("AI Script Studio")
    st.caption("Generate, edit, save and manage scripts with Gemini AI and Groq backup.")

    # Load saved scripts
    saved_scripts = load_json(SCRIPTS_FILE, [])

    if not isinstance(saved_scripts, list):
        saved_scripts = []

    # Current channel
    if active_channel:
        channel_name = active_channel["name"]
        st.write(f"**Channel:** {channel_name}")
        st.write(f"**Niche:** {active_channel['niche']}")
    else:
        channel_name = None
        st.warning("Please add or select a channel first.")

    # Script creation
    st.divider()
    st.subheader("Create a new script")

    topic = st.text_input("Video topic", key="script_topic")

    duration = st.selectbox(
        "Video format",
        ["30-second Short", "60-second Short",
         "3-minute video", "5-minute video", "10-minute video"]
    )

    tone = st.selectbox(
        "Content tone",
        ["Educational", "Emotional", "Conversational",
         "Professional", "Storytelling"]
    )

    languages = ["English", "Hindi", "Kannada"]
    channel_language = (
        active_channel.get("language", "English")
        if active_channel else "English"
    )
    if channel_language not in languages:
        channel_language = "English"

    language = st.selectbox(
        "Script language",
        languages,
        index=languages.index(channel_language)
    )

    instructions = st.text_area(
        "Additional instructions",
        placeholder="Example: Use simple language and relatable examples."
    )

    if st.button("Generate AI Script", type="primary"):
        if not active_channel:
            st.warning("Please add or select a channel first.")
        elif not topic.strip():
            st.warning("Please enter a video topic.")
        elif not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
            st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
        else:
            try:
                client = None
                if st.secrets.get("GEMINI_API_KEY"):
                    from google import genai
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

                prompt = f"""
You are an expert YouTube scriptwriter and content strategist.

Create a complete YouTube script using these details:

Channel: {channel_name}
Niche: {active_channel['niche']}
Target audience: {active_channel['audience']}
Topic: {topic}
Duration: {duration}
Tone: {tone}
Language: {language}
Additional instructions: {instructions}

Write the entire script in {language}.

Include:
1. Engaging video title.
2. Five attention-grabbing opening hooks.
3. The strongest selected hook.
4. Complete narration suited to the requested duration.
5. Scene-by-scene directions with timestamps.
6. Visual suggestions and on-screen text.
7. Natural call to action.
8. YouTube description.
9. Relevant hashtags.

Keep the content engaging, accurate and suitable for the audience.
Avoid fabricated statistics, unsupported medical claims and
guaranteed skincare or haircare results.
"""

                with st.spinner("Generating your script with Groq (Gemini backup)..."):
                   response = generate_with_fallback(client, prompt)
                script = response.output_text

                if script:
                    st.session_state["script_editor"] = script
                    st.session_state["current_script_id"] = None
                    st.session_state["current_script_meta"] = {
                        "channel": channel_name,
                        "topic": topic,
                        "duration": duration,
                        "tone": tone,
                        "language": language
                    }
                    st.success("Your script has been generated!")
                else:
                    st.warning("The AI provider returned an empty response.")

            except Exception as e:
                st.error(f"Script generation failed: {e}")

    # Apply a queued library selection before creating the text_area widget.
    # This avoids modifying the widget's session-state key after instantiation.
    pending_script = st.session_state.pop("_pending_saved_script", None)
    if pending_script is not None:
        st.session_state["script_editor"] = pending_script.get("content", "")
        st.session_state["current_script_id"] = pending_script.get("id")
        st.session_state["current_script_meta"] = {
            "channel": pending_script.get("channel", ""),
            "topic": pending_script.get("topic", ""),
            "duration": pending_script.get("duration", ""),
            "tone": pending_script.get("tone", ""),
            "language": pending_script.get("language", "")
        }

    # Editable script workspace
    if st.session_state.get("script_editor"):
        st.divider()
        st.markdown('<div id="script-editor-anchor" style="scroll-margin-top: 24px;"></div>', unsafe_allow_html=True)
        st.subheader("Edit your script")

        edited_script = st.text_area(
            "You can edit the generated script here",
            key="script_editor",
            height=550
        )

        # After opening a saved script, scroll the parent Streamlit page to the editor.
        if st.session_state.pop("_scroll_to_script_editor", False):
            components.html(
                """
                <script>
                const target = window.parent.document.getElementById('script-editor-anchor');
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
                </script>
                """,
                height=0,
            )

        # Save script
        if st.button("Save Script", type="primary"):
            meta = st.session_state.get("current_script_meta", {})
            script_id = st.session_state.get("current_script_id")

            if not meta:
                st.warning("Generate or load a script first.")
            else:
                if script_id:
                    existing = next(
                        (s for s in saved_scripts if s.get("id") == script_id),
                        None
                    )
                else:
                    existing = None

                if existing:
                    existing["content"] = edited_script
                    existing["updated_at"] = datetime.now().isoformat(
                        timespec="seconds"
                    )
                else:
                    script_id = datetime.now().strftime("%Y%m%d%H%M%S%f")
                    saved_scripts.append({
                        "id": script_id,
                        "channel": meta.get("channel", channel_name),
                        "topic": meta.get("topic", "Untitled script"),
                        "duration": meta.get("duration", ""),
                        "tone": meta.get("tone", ""),
                        "language": meta.get("language", ""),
                        "content": edited_script,
                        "created_at": datetime.now().isoformat(
                            timespec="seconds"
                        ),
                        "updated_at": datetime.now().isoformat(
                            timespec="seconds"
                        )
                    })

                save_json(SCRIPTS_FILE, saved_scripts)
                st.session_state["current_script_id"] = script_id
                st.success("Script saved to your library!")

        # Regenerate hooks
        st.divider()
        st.subheader("Regenerate hooks")

        hook_request = st.text_input(
            "What kind of hook do you want?",
            value="More emotional and curiosity-driven",
            key="hook_request"
        )

        if st.button("Generate 5 new hooks"):
            if not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
                st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
            else:
                try:
                    client = None
                    if st.secrets.get("GEMINI_API_KEY"):
                        from google import genai
                        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

                    meta = st.session_state.get("current_script_meta", {})

                    hook_prompt = f"""
Generate exactly five alternative YouTube opening hooks.

Topic: {meta.get('topic', topic)}
Channel niche: {active_channel['niche'] if active_channel else 'General'}
Language: {meta.get('language', language)}
Style requested: {hook_request}

Make them natural, specific and engaging.
Avoid misleading claims and exaggerated promises.
Number each hook from 1 to 5.
"""

                    with st.spinner("Generating alternative hooks with Groq (Gemini backup)..."):
                     hook_response = generate_with_fallback(client, hook_prompt)

                    st.session_state["new_hooks"] = (
                        hook_response.output_text or ""
                    )

                except Exception as e:
                    st.error(f"Hook generation failed: {e}")

        if st.session_state.get("new_hooks"):
            st.text_area(
                "Alternative hooks",
                key="new_hooks",
                height=180
            )

            st.caption(
                "Copy your preferred hook and replace the opening hook "
                "in the editable script above."
            )

        # Download edited script
        st.download_button(
            "Download edited script",
            data=st.session_state["script_editor"],
            file_name="youtube_script.txt",
            mime="text/plain"
        )

    # Saved script library
    st.divider()
    st.subheader("My Script Library")

    if saved_scripts:
        channel_options = ["All channels"] + sorted(
            set(s.get("channel", "Unknown") for s in saved_scripts)
        )

        selected_channel = st.selectbox(
            "Filter scripts by channel",
            channel_options,
            key="script_library_filter"
        )

        filtered_scripts = [
            s for s in saved_scripts
            if selected_channel == "All channels"
            or s.get("channel") == selected_channel
        ]

        script_options = {
            (
                f"{s.get('topic', 'Untitled')} | "
                f"{s.get('channel', 'Unknown')} | "
                f"{s.get('created_at', '')[:10]}"
            ): s["id"]
            for s in reversed(filtered_scripts)
        }

        if script_options:
            selected_label = st.selectbox(
                "Choose a saved script",
                list(script_options.keys()),
                key="saved_script_choice"
            )

            col1, col2 = st.columns(2)

            with col1:
                chosen_id = script_options[selected_label]
                chosen = next(
                    s for s in saved_scripts
                    if s.get("id") == chosen_id
                )
                st.button(
                    "Open saved script",
                    on_click=open_saved_script_callback,
                    args=(chosen,)
                )

            with col2:
                if st.button("Delete saved script"):
                    delete_id = script_options[selected_label]
                    saved_scripts = [
                        s for s in saved_scripts
                        if s.get("id") != delete_id
                    ]
                    save_json(SCRIPTS_FILE, saved_scripts)
                    st.success("Saved script deleted.")
                    st.rerun()

            st.caption(f"{len(filtered_scripts)} saved script(s) shown.")
    else:
        st.info("No saved scripts yet. Generate your first script above.")

# AI SEO Studio
with tabs[2]:
    st.subheader("AI SEO Studio")
    st.caption("Create YouTube titles, descriptions, tags, hashtags and search keywords.")

    if active_channel:
        seo_channel = active_channel["name"]
        seo_niche = active_channel.get("niche", "")
        seo_audience = active_channel.get("audience", "")
    else:
        seo_channel = "General YouTube channel"
        seo_niche = ""
        seo_audience = ""

    seo_topic = st.text_input("Video topic", key="seo_topic")
    seo_keywords = st.text_input(
        "Main keyword or phrases (optional)",
        placeholder="Example: hair fall routine, healthy scalp"
    )
    seo_language = st.selectbox(
        "SEO language",
        ["English", "Hindi", "Kannada"],
        key="seo_language"
    )
    seo_format = st.selectbox(
        "Video format",
        ["YouTube Short", "Long-form video"],
        key="seo_format"
    )
    seo_notes = st.text_area(
        "Extra details (optional)",
        placeholder="Product or service details, audience questions, video angle..."
    )

    if st.button("Generate YouTube SEO Pack", type="primary", key="generate_seo_pack"):
        if not seo_topic.strip():
            st.warning("Please enter your video topic.")
        elif not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
            st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
        else:
            try:
                client = None
                if st.secrets.get("GEMINI_API_KEY"):
                    from google import genai
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

                seo_prompt = f"""
You are a careful YouTube SEO and audience-growth specialist.

Create a complete, practical YouTube SEO pack for this video.

Channel: {seo_channel}
Niche: {seo_niche}
Target audience: {seo_audience}
Video topic: {seo_topic}
Main keyword(s): {seo_keywords}
Video format: {seo_format}
Language: {seo_language}
Additional details: {seo_notes}

Return clearly labeled sections:
1. 5 compelling, accurate YouTube title options (avoid clickbait and keep them concise).
2. One recommended title and a short reason.
3. A natural, useful YouTube description with the main keyword near the beginning,
   a clear summary, a viewer call-to-action, and a brief channel-related closing.
4. 15-25 relevant YouTube tags, comma-separated.
5. 3-5 relevant hashtags.
6. 10-15 search keyword phrases, including a mix of broad and specific phrases.
7. 3 thumbnail text ideas (short, readable, and not merely repeating the title).

Do not claim these are live Google or YouTube search-volume results.
Do not invent search volumes, rankings, performance guarantees, product results,
medical claims, or facts not supplied. Make the output relevant to the topic and language.
"""
                with st.spinner("Generating your SEO pack with Groq (Gemini backup)..."):
                    seo_response = generate_with_fallback(client, seo_prompt)

                seo_result = seo_response.output_text or ""
                if seo_result.strip():
                    st.session_state["seo_pack_result"] = seo_result
                    st.success("Your YouTube SEO pack is ready.")
                else:
                    st.warning("The AI provider returned an empty response.")
            except Exception as exc:
                st.error(f"SEO pack generation failed: {exc}")

    if st.session_state.get("seo_pack_result"):
        st.divider()
        st.subheader("Your SEO Pack")
        seo_edited = st.text_area(
            "Review and edit your SEO pack",
            key="seo_pack_result",
            height=450
        )
        st.download_button(
            "Download SEO pack",
            data=seo_edited,
            file_name="youtube_seo_pack.txt",
            mime="text/plain",
            key="download_seo_pack"
        )


# Content Repurposer
with tabs[3]:
    st.subheader("AI Content Repurposer")
    st.caption("Turn one video script into several short-form and community content pieces.")

    repurpose_source = st.text_area(
        "Paste your video script or main video notes",
        height=260,
        placeholder="Paste your YouTube script here...",
        key="repurpose_source"
    )
    repurpose_outputs = st.multiselect(
        "What should I create?",
        [
            "3 YouTube Shorts scripts",
            "YouTube Community post",
            "Instagram Reel caption",
            "Instagram carousel outline",
            "Facebook post"
        ],
        default=["3 YouTube Shorts scripts", "YouTube Community post", "Instagram Reel caption"],
        key="repurpose_outputs"
    )
    repurpose_language = st.selectbox(
        "Output language",
        ["English", "Hindi", "Kannada", "English + Hindi", "English + Kannada"],
        key="repurpose_language"
    )
    repurpose_style = st.selectbox(
        "Content style",
        ["Helpful and educational", "Emotional storytelling", "Friendly and conversational", "Premium and professional", "Fun and engaging"],
        key="repurpose_style"
    )
    repurpose_notes = st.text_input(
        "Optional CTA or brand details",
        placeholder="Example: Follow Divine Essence for skin and hair tips",
        key="repurpose_notes"
    )

    if st.button("Repurpose my content", type="primary", key="generate_repurpose"):
        if not repurpose_source.strip():
            st.warning("Paste a video script or some video notes first.")
        elif not repurpose_outputs:
            st.warning("Choose at least one content type to create.")
        elif not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
            st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
        else:
            try:
                client = None
                if st.secrets.get("GEMINI_API_KEY"):
                    from google import genai
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

                repurpose_prompt = f"""
You are an experienced video content repurposing strategist.
Use only the facts and ideas in the source. Do not add unsupported claims,
statistics, promises, or results. Make every output platform-appropriate,
engaging, and ready to edit or publish.

Channel: {active_channel['name'] if active_channel else 'General channel'}
Channel niche: {active_channel.get('niche', '') if active_channel else ''}
Target audience: {active_channel.get('audience', '') if active_channel else ''}
Language: {repurpose_language}
Style: {repurpose_style}
Requested deliverables: {', '.join(repurpose_outputs)}
CTA / brand details: {repurpose_notes}

Source script or notes:
{repurpose_source}

Create only the requested deliverables. For each short video, include a hook,
spoken script, suggested on-screen text, and closing CTA. Keep each Short
approximately 30-60 seconds. For posts, use a natural platform-specific
format and avoid excessive hashtags. Use clear headings.
"""
                with st.spinner("Creating your repurposed content with Groq (Gemini backup)..."):
                    repurpose_response = generate_with_fallback(client, repurpose_prompt)
                repurpose_result = repurpose_response.output_text or ""
                if repurpose_result.strip():
                    st.session_state["repurpose_result"] = repurpose_result
                    st.success("Your repurposed content is ready.")
                else:
                    st.warning("The AI provider returned an empty response.")
            except Exception as exc:
                st.error(f"Content repurposing failed: {exc}")

    if st.session_state.get("repurpose_result"):
        st.divider()
        st.subheader("Your Repurposed Content")
        repurpose_edited = st.text_area(
            "Review and edit the generated content",
            key="repurpose_result",
            height=480
        )
        st.download_button(
            "Download repurposed content",
            data=repurpose_edited,
            file_name="repurposed_youtube_content.txt",
            mime="text/plain",
            key="download_repurposed_content"
        )


# Title and Thumbnail
with tabs[4]:
    st.subheader("Title & Thumbnail Analyzer")
    title = st.text_input("YouTube title", key="video_title")
    thumbnail = st.text_input("Thumbnail text", key="thumbnail_text")

    if st.button("Analyze title and thumbnail"):
        if not title.strip() or not thumbnail.strip():
            st.warning("Enter both title and thumbnail text.")
        else:
            output, code = run_skill(
                "skills/yt-package/title.py",
                "--title", title,
                "--thumb", thumbnail
            )
            st.code(output)
            if code != 0:
                st.error("The analyser returned an error.")

# Hook Scorer
with tabs[5]:
    st.subheader("Opening Hook Scorer")
    hook = st.text_area(
        "Enter your first line or video hook",
        height=100
    )

    if st.button("Score my hook"):
        if not hook.strip():
            st.warning("Enter a hook first.")
        else:
            output, code = run_skill(
                "skills/yt-script/hookscore.py",
                "--hook", hook
            )
            st.code(output)
            if code != 0:
                st.error("The hook scorer returned an error.")

# Viral Research
with tabs[6]:
    st.subheader("Viral Video Research")
    st.write(
        "Upload a JSON collection of public video data. "
        "The original tool compares videos against their own channel median."
    )

    uploaded = st.file_uploader(
        "Upload collected video data",
        type=["json"]
    )

    minimum = st.number_input(
        "Minimum performance multiple",
        min_value=1.0,
        max_value=20.0,
        value=2.0,
        step=0.5
    )

    if st.button("Analyze viral videos"):
        if uploaded is None:
            st.warning("Upload a JSON file first.")
        else:
            try:
                json.loads(uploaded.getvalue())
                with tempfile.NamedTemporaryFile(
                    mode="wb", suffix=".json", delete=False
                ) as temp:
                    temp.write(uploaded.getvalue())
                    temp_path = Path(temp.name)

                try:
                    output, code = run_skill(
                        "skills/yt-viral/swipe.py",
                        temp_path,
                        "--min", minimum
                    )
                    st.code(output)
                    if code != 0:
                        st.error("Research tool returned an error.")
                finally:
                    temp_path.unlink(missing_ok=True)

            except (json.JSONDecodeError, OSError) as exc:
                st.error(f"Invalid JSON or file error: {exc}")


# Content Calendar V2
with tabs[7]:
    st.subheader("Content Calendar V2")

    if not channels:
        st.info("Add a channel before planning content.")
    else:
        # Channel filter
        channel_options = ["All channels"] + [
            c["name"] for c in channels
        ]

        selected_filter = st.selectbox(
            "Filter by channel",
            channel_options,
            index=(
                channel_options.index(active_channel["name"])
                if active_channel and active_channel["name"] in channel_options
                else 0
            ),
            key="calendar_channel_filter"
        )

        # Add content
        with st.expander("➕ Add new content", expanded=True):
            with st.form("calendar_add_v2", clear_on_submit=True):
                channel_names = [c["name"] for c in channels]

                add_channel = st.selectbox(
                    "YouTube channel",
                    channel_names
                )

                add_date = st.date_input(
                    "Publishing date",
                    value=date.today()
                )

                add_topic = st.text_input("Content topic")

                add_type = st.selectbox(
                    "Content type",
                    [
                        "YouTube Short",
                        "Long-form video",
                        "Community post"
                    ]
                )

                add_status = st.selectbox(
                    "Production status",
                    [
                        "Idea",
                        "Script pending",
                        "In production",
                        "Ready",
                        "Published"
                    ]
                )

                add_submitted = st.form_submit_button(
                    "Save content"
                )

                if add_submitted:
                    if not add_topic.strip():
                        st.error("Please enter a content topic.")
                    else:
                        calendar.append({
                            "channel": add_channel,
                            "date": add_date.isoformat(),
                            "topic": add_topic.strip(),
                            "type": add_type,
                            "status": add_status
                        })

                        save_json(CALENDAR_FILE, calendar)
                        st.success("Content saved successfully!")
                        st.rerun()

        # Filter records
        filtered = [
            (i, item)
            for i, item in enumerate(calendar)
            if (
                selected_filter == "All channels"
                or item["channel"] == selected_filter
            )
        ]

        st.divider()

        # Summary metrics
        st.subheader("Content Overview")

        total = len(filtered)
        in_progress = sum(
            item["status"] == "In production"
            for _, item in filtered
        )
        published = sum(
            item["status"] == "Published"
            for _, item in filtered
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Total planned", total)
        c2.metric("In production", in_progress)
        c3.metric("Published", published)

        # Monthly calendar
        st.divider()
        st.subheader("Monthly Calendar")

        selected_month = st.date_input(
            "Select month",
            value=date.today().replace(day=1),
            key="calendar_month"
        )

        year = selected_month.year
        month = selected_month.month

        month_days = calmod.monthcalendar(year, month)
        weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        headers = st.columns(7)
        for col, day_name in zip(headers, weekdays):
            col.markdown(f"**{day_name}**")

        for week in month_days:
            cols = st.columns(7)

            for col, day_number in zip(cols, week):
                with col:
                    if day_number == 0:
                        st.write(" ")
                    else:
                        day_items = [
                            item for _, item in filtered
                            if item["date"] == date(
                                year, month, day_number
                            ).isoformat()
                        ]

                        st.markdown(f"**{day_number}**")

                        for item in day_items:
                            st.caption(
                                f"📌 {item['topic'][:35]}"
                            )
                            st.caption(item["status"])

        # Content table
        st.divider()
        st.subheader("All Planned Content")

        if filtered:
            table_data = [
                {
                    "Channel": item["channel"],
                    "Date": item["date"],
                    "Topic": item["topic"],
                    "Type": item["type"],
                    "Status": item["status"]
                }
                for _, item in filtered
            ]

            st.dataframe(
                table_data,
                use_container_width=True,
                hide_index=True
            )

            # CSV export
            csv_data = pd.DataFrame(table_data).to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Export to Excel-compatible CSV",
                csv_data,
                file_name="youtube_content_calendar.csv",
                mime="text/csv"
            )

            # Edit and delete
            st.divider()
            st.subheader("Manage Content")

            selected_index = st.selectbox(
                "Select content to edit or delete",
                [i for i, _ in filtered],
                format_func=lambda i: (
                    f"{calendar[i]['date']} | "
                    f"{calendar[i]['channel']} | "
                    f"{calendar[i]['topic']}"
                )
            )

            item = calendar[selected_index]

            try:
                existing_date = date.fromisoformat(item["date"])
            except (ValueError, KeyError):
                existing_date = date.today()

            with st.form("edit_calendar_entry"):
                edit_topic = st.text_input(
                    "Edit topic",
                    value=item["topic"],
                    key=f"edit_topic_{selected_index}"
                )

                edit_date = st.date_input(
                    "Edit publishing date",
                    value=existing_date,
                    key=f"edit_date_{selected_index}"
                )

                edit_type = st.selectbox(
                    "Edit content type",
                    [
                        "YouTube Short",
                        "Long-form video",
                        "Community post"
                    ],
                    index=[
                        "YouTube Short",
                        "Long-form video",
                        "Community post"
                    ].index(item["type"]),
                    key=f"edit_type_{selected_index}"
                )

                statuses = [
                    "Idea",
                    "Script pending",
                    "In production",
                    "Ready",
                    "Published"
                ]

                edit_status = st.selectbox(
                    "Edit status",
                    statuses,
                    index=statuses.index(item["status"]),
                    key=f"edit_status_{selected_index}"
                )

                update = st.form_submit_button("Update content")

                if update:
                    if not edit_topic.strip():
                        st.error("Topic cannot be empty.")
                    else:
                        calendar[selected_index].update({
                            "topic": edit_topic.strip(),
                            "date": edit_date.isoformat(),
                            "type": edit_type,
                            "status": edit_status
                        })

                        save_json(CALENDAR_FILE, calendar)
                        st.success("Content updated!")
                        st.rerun()

            if st.button(
                "🗑️ Delete selected content",
                type="secondary"
            ):
                calendar.pop(selected_index)
                save_json(CALENDAR_FILE, calendar)
                st.success("Content deleted.")
                st.rerun()

        else:
            st.info("No planned content found for this filter.")


# YouTube Analytics CSV Analyzer
with tabs[8]:
    st.subheader("YouTube Analytics Analyzer")
    st.caption("Upload a YouTube Studio CSV export to review performance and get AI-generated improvement ideas.")
    st.info("In YouTube Studio, open Analytics → Advanced mode → Export current view, then upload the CSV here. This analyzes the file you provide; it does not connect to your YouTube account or fetch live analytics.")

    analytics_file = st.file_uploader(
        "Upload YouTube Analytics CSV",
        type=["csv"],
        key="youtube_analytics_csv"
    )

    if analytics_file is not None:
        try:
            analytics_df = pd.read_csv(analytics_file, encoding="utf-8-sig")
            if analytics_df.empty:
                st.warning("The CSV file has no data rows.")
            else:
                st.success(f"Loaded {len(analytics_df):,} rows and {len(analytics_df.columns):,} columns.")
                st.dataframe(analytics_df, use_container_width=True, hide_index=True)

                # Match common YouTube Studio metric names without requiring exact capitalization.
                normalized = {str(col).strip().lower(): col for col in analytics_df.columns}
                metric_aliases = {
                    "Views": ["views", "video views"],
                    "Watch time (hours)": ["watch time (hours)", "watch time (hrs)", "watch time"],
                    "Impressions": ["impressions"],
                    "Impressions click-through rate (%)": ["impressions click-through rate", "impressions ctr", "ctr"],
                    "Subscribers gained": ["subscribers gained", "subscribers"],
                    "Likes": ["likes"],
                    "Comments": ["comments"],
                    "Shares": ["shares"]
                }
                summary = {}
                for display_name, aliases in metric_aliases.items():
                    matched_col = next((normalized[a] for a in aliases if a in normalized), None)
                    if matched_col is None:
                        continue
                    series = analytics_df[matched_col].astype(str).str.replace(",", "", regex=False).str.replace("%", "", regex=False)
                    numeric = pd.to_numeric(series, errors="coerce")
                    if numeric.notna().any():
                        summary[display_name] = float(numeric.mean() if "click-through rate" in display_name.lower() else numeric.sum())

                if summary:
                    st.markdown("#### Summary of detected metrics")
                    metric_cols = st.columns(min(4, len(summary)))
                    for idx, (metric_name, metric_value) in enumerate(summary.items()):
                        metric_cols[idx % len(metric_cols)].metric(metric_name, f"{metric_value:,.2f}".rstrip("0").rstrip("."))
                else:
                    st.warning("I couldn't identify common numeric YouTube metrics in this CSV. You can still ask AI to review the column names and sample rows.")

                if st.button("Generate AI performance insights", type="primary", key="analytics_insights_btn"):
                    if not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
                        st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
                    else:
                        try:
                            client = None
                            if st.secrets.get("GEMINI_API_KEY"):
                                from google import genai
                                client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                            preview = analytics_df.head(40).to_csv(index=False)
                            prompt = f"""You are a practical YouTube channel analytics coach. Review the supplied YouTube Studio CSV excerpt and calculated metric totals. Do not claim causal certainty or invent benchmarks. Explain only what the data supports. If the data is aggregate or lacks dates/video names, state that limitation. Give: 1) plain-English summary, 2) strongest signals, 3) possible issues to investigate, 4) three prioritized actions, 5) what additional report would help next. Distinguish observed data from hypotheses.\n\nDetected totals: {json.dumps(summary, ensure_ascii=False)}\nCSV columns: {list(analytics_df.columns)}\nCSV sample (up to 40 rows):\n{preview}"""
                            with st.spinner("Reviewing your analytics..."):
                                result = generate_with_fallback(client, prompt)
                            insights = result.output_text
                            st.session_state["youtube_analytics_insights"] = insights
                        except Exception as exc:
                            st.error(f"Could not generate insights: {exc}")

                if st.session_state.get("youtube_analytics_insights"):
                    st.markdown("#### AI Performance Insights")
                    st.markdown(st.session_state["youtube_analytics_insights"])
                    st.download_button(
                        "Download analytics insights",
                        data=st.session_state["youtube_analytics_insights"],
                        file_name="youtube_analytics_insights.txt",
                        mime="text/plain",
                        key="download_analytics_insights"
                    )
        except Exception as exc:
            st.error(f"Unable to read this CSV file: {exc}")
            st.caption("Please export a CSV directly from YouTube Studio and try again.")

# Thumbnail Studio
with tabs[9]:
    st.subheader("YouTube Thumbnail Studio")
    st.caption("Create a clear thumbnail concept and a ready-to-use image-generation prompt. This builds the prompt; it does not generate an image inside this app.")

    if active_channel:
        thumb_channel = active_channel.get("name", "YouTube channel")
        thumb_niche = active_channel.get("niche", "")
        thumb_audience = active_channel.get("audience", "")
    else:
        thumb_channel = "YouTube channel"
        thumb_niche = ""
        thumb_audience = ""

    thumb_topic = st.text_input("Video topic", key="thumb_studio_topic", placeholder="Example: 5 skincare mistakes")
    thumb_title = st.text_input("Video title (optional)", key="thumb_studio_title", placeholder="Paste your planned YouTube title")
    thumb_words = st.text_input("Thumbnail words (2-5 words recommended)", key="thumb_studio_words", placeholder="Example: STOP THESE MISTAKES")
    thumb_subject = st.text_area("Main visual or subject", key="thumb_studio_subject", placeholder="Who or what should appear? Describe the subject, product, or scene.")
    thumb_style = st.selectbox("Visual style", ["Premium cinematic", "Bold creator-style", "Clean educational", "Beauty and skincare luxury", "Minimal modern", "Photorealistic"], key="thumb_studio_style")
    thumb_layout = st.selectbox("Composition", ["Subject on left, text on right", "Subject on right, text on left", "Centered subject with short text", "Close-up face with product", "Before-and-after split layout"], key="thumb_studio_layout")
    thumb_color = st.text_input("Preferred colors (optional)", key="thumb_studio_colors", placeholder="Example: black, gold and warm cream")
    thumb_notes = st.text_area("Extra instructions (optional)", key="thumb_studio_notes", placeholder="Brand colors, mood, what to avoid, specific props...")

    if st.button("Create thumbnail concept", type="primary", key="create_thumb_studio"):
        if not thumb_topic.strip():
            st.warning("Enter your video topic first.")
        elif not st.secrets.get("GROQ_API_KEY") and not st.secrets.get("GEMINI_API_KEY"):
            st.error("Add GROQ_API_KEY or GEMINI_API_KEY to .streamlit/secrets.toml first.")
        else:
            try:
                client = None
                if st.secrets.get("GEMINI_API_KEY"):
                    from google import genai
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                thumb_prompt = f"""You are an expert YouTube thumbnail art director. Create a practical thumbnail brief and an image-generation prompt.
Channel: {thumb_channel}
Niche: {thumb_niche}
Audience: {thumb_audience}
Video topic: {thumb_topic}
Video title: {thumb_title}
Exact thumbnail text if supplied: {thumb_words}
Main visual: {thumb_subject}
Style: {thumb_style}
Composition: {thumb_layout}
Preferred colors: {thumb_color}
Additional instructions: {thumb_notes}

Return these sections: 1) Thumbnail concept (one sentence), 2) Layout plan (foreground, background, subject placement, text placement, contrast), 3) Exact on-image text (very short; preserve supplied text if provided), 4) Detailed image-generation prompt for a 16:9 YouTube thumbnail at 1280x720, 5) Negative prompt (avoid clutter, tiny text, extra fingers/objects, watermarks, logos unless supplied, and misleading visual claims), 6) Three alternate short thumbnail text options.
Prioritize one focal point, strong contrast, mobile readability, and a truthful representation of the video. Do not add unsupported claims or pretend text rendering will be perfect; advise adding final typography in an editor if needed."""
                with st.spinner("Designing your thumbnail concept..."):
                    response = generate_with_fallback(client, thumb_prompt)
                thumb_result = response.output_text or ""
                if thumb_result.strip():
                    st.session_state["thumb_studio_result"] = thumb_result
                    st.success("Thumbnail concept created.")
                else:
                    st.warning("The AI provider returned an empty response.")
            except Exception as exc:
                st.error(f"Thumbnail concept generation failed: {exc}")

    if st.session_state.get("thumb_studio_result"):
        st.divider()
        st.subheader("Your Thumbnail Brief")
        thumb_edited = st.text_area("Review and edit the concept and image prompt", key="thumb_studio_result", height=440)
        st.download_button(
            "Download thumbnail brief",
            data=thumb_edited,
            file_name="youtube_thumbnail_brief.txt",
            mime="text/plain",
            key="download_thumb_studio"
        )



# YouTube Live Channel Stats
with tabs[10]:
    st.subheader("YouTube Live Channel Stats")
    st.caption("Fetch public channel and recent-video statistics from the YouTube Data API. This does not access private YouTube Analytics reports.")

    youtube_api_key = st.secrets.get("YOUTUBE_API_KEY", "")
    if not youtube_api_key:
        st.info("Add your YouTube Data API key to .streamlit/secrets.toml to enable this feature.")
        st.code('YOUTUBE_API_KEY = "paste_your_key_here"', language="toml")
        st.markdown("Create a key in Google Cloud Console → APIs & Services → Credentials, and enable **YouTube Data API v3** for that project. Keep the key private.")

    channel_query = st.text_input(
        "YouTube channel ID, @handle, or channel URL",
        placeholder="Example: @YourChannel or https://www.youtube.com/@YourChannel",
        key="live_stats_channel_input"
    )

    if st.button("Fetch live channel stats", type="primary", key="fetch_live_youtube_stats"):
        if not youtube_api_key:
            st.error("YOUTUBE_API_KEY is missing from .streamlit/secrets.toml.")
        elif not channel_query.strip():
            st.warning("Enter a channel ID, @handle, or channel URL.")
        else:
            try:
                lookup_type, lookup_value = normalize_youtube_channel_input(channel_query)
                if not lookup_type or not lookup_value:
                    st.error("I couldn't recognize that channel input. Try a channel ID beginning with UC or a channel @handle.")
                else:
                    lookup_params = {"part": "snippet,statistics,contentDetails"}
                    lookup_params[lookup_type] = lookup_value
                    with st.spinner("Fetching public channel details..."):
                        channel_response = youtube_api_get("channels", lookup_params, youtube_api_key)

                    channel_items = channel_response.get("items", [])
                    if not channel_items:
                        st.warning("No channel was found. Check the channel ID or @handle and try again.")
                    else:
                        channel_item = channel_items[0]
                        channel_snippet = channel_item.get("snippet", {})
                        channel_stats = channel_item.get("statistics", {})
                        channel_details = channel_item.get("contentDetails", {})
                        uploads_playlist = channel_details.get("relatedPlaylists", {}).get("uploads", "")

                        st.session_state["live_youtube_channel"] = {
                            "title": channel_snippet.get("title", "YouTube channel"),
                            "channel_id": channel_item.get("id", ""),
                            "description": channel_snippet.get("description", ""),
                            "published_at": channel_snippet.get("publishedAt", ""),
                            "subscriber_count": channel_stats.get("subscriberCount"),
                            "view_count": channel_stats.get("viewCount", "0"),
                            "video_count": channel_stats.get("videoCount", "0"),
                            "uploads_playlist": uploads_playlist
                        }

                        recent_videos = []
                        if uploads_playlist:
                            playlist_response = youtube_api_get(
                                "playlistItems",
                                {"part": "snippet,contentDetails", "playlistId": uploads_playlist, "maxResults": 10},
                                youtube_api_key
                            )
                            video_ids = [
                                item.get("contentDetails", {}).get("videoId", "")
                                for item in playlist_response.get("items", [])
                            ]
                            video_ids = [video_id for video_id in video_ids if video_id]

                            if video_ids:
                                video_response = youtube_api_get(
                                    "videos",
                                    {"part": "snippet,statistics", "id": ",".join(video_ids)},
                                    youtube_api_key
                                )
                                stats_by_id = {
                                    item.get("id"): item.get("statistics", {})
                                    for item in video_response.get("items", [])
                                }
                                for item in playlist_response.get("items", []):
                                    snippet = item.get("snippet", {})
                                    video_id = item.get("contentDetails", {}).get("videoId", "")
                                    if not video_id:
                                        continue
                                    video_stats = stats_by_id.get(video_id, {})
                                    recent_videos.append({
                                        "Video title": snippet.get("title", "Untitled"),
                                        "Published": snippet.get("publishedAt", "")[:10],
                                        "Views": int(video_stats.get("viewCount", 0) or 0),
                                        "Likes": int(video_stats.get("likeCount", 0) or 0),
                                        "Comments": int(video_stats.get("commentCount", 0) or 0),
                                        "Video link": f"https://www.youtube.com/watch?v={video_id}"
                                    })

                        st.session_state["live_youtube_recent_videos"] = recent_videos
                        st.success("Live public channel stats loaded.")
            except Exception as exc:
                st.error(f"Could not fetch channel stats: {exc}")
                st.caption("If you see quota or access errors, verify that YouTube Data API v3 is enabled and your API key is valid.")

    live_channel = st.session_state.get("live_youtube_channel")
    if live_channel:
        st.divider()
        st.markdown(f"### {live_channel.get('title', 'YouTube channel')}")
        st.caption(f"Channel ID: {live_channel.get('channel_id', '')}")

        stat_cols = st.columns(3)
        subscribers = live_channel.get("subscriber_count")
        stat_cols[0].metric("Subscribers", f"{int(subscribers):,}" if subscribers is not None else "Hidden")
        stat_cols[1].metric("Total views", f"{int(live_channel.get('view_count', 0) or 0):,}")
        stat_cols[2].metric("Total videos", f"{int(live_channel.get('video_count', 0) or 0):,}")

        if subscribers is None:
            st.caption("This channel has chosen to hide its subscriber count.")

        recent = st.session_state.get("live_youtube_recent_videos", [])
        if recent:
            st.markdown("#### Latest 10 public videos")
            recent_df = pd.DataFrame(recent)
            st.dataframe(
                recent_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Video link": st.column_config.LinkColumn("Open video", display_text="Watch")
                }
            )
        else:
            st.info("No recent public videos were returned for this channel.")

        if live_channel.get("description"):
            with st.expander("Channel description"):
                st.write(live_channel["description"])

        st.caption("Stats are public YouTube Data API figures. They are not real-time minute-by-minute and may be rounded or delayed by YouTube.")



# Video Performance Dashboard
with tabs[11]:
    st.subheader("Video Performance Dashboard")
    st.caption("Compare the public statistics of videos loaded in Live Channel Stats. Engagement rate here is (likes + comments) divided by views.")
    dashboard_videos = st.session_state.get("live_youtube_recent_videos", [])

    if not dashboard_videos:
        st.info("First open Live Channel Stats, enter your channel, and click **Fetch live channel stats**. The fetched videos will appear here.")
    else:
        performance_df = pd.DataFrame(dashboard_videos).copy()
        for metric_col in ["Views", "Likes", "Comments"]:
            if metric_col not in performance_df:
                performance_df[metric_col] = 0
            performance_df[metric_col] = pd.to_numeric(performance_df[metric_col], errors="coerce").fillna(0).astype(int)

        safe_views = performance_df["Views"].replace(0, pd.NA)
        performance_df["Engagement rate (%)"] = (
            (performance_df["Likes"] + performance_df["Comments"]) / safe_views * 100
        ).fillna(0).round(2)

        total_views = int(performance_df["Views"].sum())
        total_likes = int(performance_df["Likes"].sum())
        total_comments = int(performance_df["Comments"].sum())
        avg_engagement = float(performance_df["Engagement rate (%)"].mean()) if len(performance_df) else 0.0

        metric_cols = st.columns(4)
        metric_cols[0].metric("Videos compared", f"{len(performance_df):,}")
        metric_cols[1].metric("Views in this list", f"{total_views:,}")
        metric_cols[2].metric("Likes in this list", f"{total_likes:,}")
        metric_cols[3].metric("Average engagement", f"{avg_engagement:.2f}%")

        sort_metric = st.selectbox(
            "Rank videos by",
            ["Views", "Likes", "Comments", "Engagement rate (%)"],
            key="video_performance_sort_metric"
        )
        ranked_df = performance_df.sort_values(sort_metric, ascending=False).reset_index(drop=True)
        st.markdown(f"#### Videos ranked by {sort_metric.lower()}")
        chart_df = ranked_df[["Video title", sort_metric]].set_index("Video title")
        st.bar_chart(chart_df, height=360)

        display_cols = ["Video title", "Published", "Views", "Likes", "Comments", "Engagement rate (%)"]
        st.dataframe(
            ranked_df[display_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Views": st.column_config.NumberColumn(format="%d"),
                "Likes": st.column_config.NumberColumn(format="%d"),
                "Comments": st.column_config.NumberColumn(format="%d"),
                "Engagement rate (%)": st.column_config.NumberColumn(format="%.2f%%")
            }
        )
        st.caption("Engagement rate is a simple public interaction rate, not YouTube's official analytics metric. Videos with zero views are shown with 0% engagement.")


# YouTube Topic Research
with tabs[12]:
    st.subheader("YouTube Topic Research")
    st.caption("Search public YouTube videos around a topic and compare visible view/like/comment counts. This is search-based research, not an official trending feed.")
    trend_api_key = st.secrets.get("YOUTUBE_API_KEY", "")
    if not trend_api_key:
        st.info("Add YOUTUBE_API_KEY to .streamlit/secrets.toml to enable topic research.")
    with st.form("youtube_topic_research_form"):
        topic_query = st.text_input(
            "Topic or keyword",
            value=(active_channel.get("niche", "") if active_channel else ""),
            placeholder="Example: hair fall remedies, skincare routine, chemical peel"
        )
        research_cols = st.columns(3)
        region_code = research_cols[0].selectbox(
            "Region", ["IN", "US", "GB", "CA", "AU"], index=0,
            format_func=lambda code: {"IN":"India", "US":"United States", "GB":"United Kingdom", "CA":"Canada", "AU":"Australia"}[code]
        )
        sort_order = research_cols[1].selectbox(
            "Search order", ["relevance", "viewCount", "date"],
            format_func=lambda value: {"relevance":"Relevance", "viewCount":"Most viewed", "date":"Newest"}[value]
        )
        result_count = research_cols[2].selectbox("Results", [10, 15, 25], index=1)
        run_topic_research = st.form_submit_button("Research topic", type="primary")

    if run_topic_research:
        if not trend_api_key:
            st.error("YOUTUBE_API_KEY is missing from .streamlit/secrets.toml.")
        elif not topic_query.strip():
            st.warning("Enter a topic or keyword to research.")
        else:
            try:
                with st.spinner("Searching public YouTube videos..."):
                    search_response = youtube_api_get(
                        "search",
                        {
                            "part": "snippet",
                            "q": topic_query.strip(),
                            "type": "video",
                            "maxResults": int(result_count),
                            "regionCode": region_code,
                            "order": sort_order
                        },
                        trend_api_key
                    )
                    search_items = search_response.get("items", [])
                    research_ids = [
                        item.get("id", {}).get("videoId", "") for item in search_items
                    ]
                    research_ids = [video_id for video_id in research_ids if video_id]
                    research_stats = {}
                    if research_ids:
                        stats_response = youtube_api_get(
                            "videos",
                            {"part": "statistics,contentDetails", "id": ",".join(research_ids)},
                            trend_api_key
                        )
                        research_stats = {
                            item.get("id"): item.get("statistics", {})
                            for item in stats_response.get("items", [])
                        }
                    research_rows = []
                    for item in search_items:
                        video_id = item.get("id", {}).get("videoId", "")
                        snippet = item.get("snippet", {})
                        stats = research_stats.get(video_id, {})
                        views = int(stats.get("viewCount", 0) or 0)
                        likes = int(stats.get("likeCount", 0) or 0)
                        comments = int(stats.get("commentCount", 0) or 0)
                        research_rows.append({
                            "Video title": snippet.get("title", "Untitled"),
                            "Channel": snippet.get("channelTitle", ""),
                            "Published": snippet.get("publishedAt", "")[:10],
                            "Views": views,
                            "Likes": likes,
                            "Comments": comments,
                            "Video link": f"https://www.youtube.com/watch?v={video_id}"
                        })
                    st.session_state["youtube_topic_research_results"] = research_rows
                    st.session_state["youtube_topic_research_query"] = topic_query.strip()
                    st.session_state["youtube_topic_research_order"] = sort_order
                    st.success(f"Found {len(research_rows)} public videos for your topic.")
            except Exception as exc:
                st.error(f"Topic research failed: {exc}")
                st.caption("Check that YouTube Data API v3 is enabled and your API key is valid.")

    topic_rows = st.session_state.get("youtube_topic_research_results", [])
    if topic_rows:
        st.markdown(f"### Results for: {st.session_state.get('youtube_topic_research_query', '')}")
        topic_df = pd.DataFrame(topic_rows)
        if "Views" in topic_df:
            topic_df = topic_df.sort_values("Views", ascending=False)
        st.dataframe(
            topic_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Video link": st.column_config.LinkColumn("Open video", display_text="Watch"),
                "Views": st.column_config.NumberColumn(format="%d"),
                "Likes": st.column_config.NumberColumn(format="%d"),
                "Comments": st.column_config.NumberColumn(format="%d")
            }
        )
        st.download_button(
            "Download topic research CSV",
            data=topic_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="youtube_topic_research.csv",
            mime="text/csv",
            key="download_youtube_topic_research"
        )
        st.caption("Use these results as topic inspiration. Search rankings and public engagement counts can change, and view counts alone do not prove a video is viral.")


# Cloudflare Workers AI Thumbnail Generator
with tabs[13]:
    st.subheader("AI Thumbnail Generator")
    st.write("Create a thumbnail image from a text prompt using Cloudflare Workers AI (FLUX.1 Schnell).")
    st.caption("Generate a clean image first, then optionally add a short headline and crop it to your preferred format.")

    cf_account_id = st.secrets.get("CLOUDFLARE_ACCOUNT_ID", "")
    cf_api_token = st.secrets.get("CLOUDFLARE_API_TOKEN", "")

    thumbnail_prompt = st.text_area(
        "Describe your thumbnail",
        placeholder="Example: Premium beauty YouTube thumbnail, close-up of healthy shiny hair, elegant cosmetic serum bottle, warm cinematic lighting, high contrast, clean background, space on the left for headline, professional studio photography.",
        height=140,
        key="cloudflare_thumbnail_prompt"
    )
    avoid_prompt = st.text_input(
        "Things to avoid (optional)",
        placeholder="blurry, distorted hands, watermark, text, logo",
        key="cloudflare_thumbnail_avoid"
    )

    ratio_options = {
        "YouTube thumbnail — 16:9 (1280×720)": (1280, 720),
        "Square post — 1:1 (1080×1080)": (1080, 1080),
        "Vertical Short/Reel — 9:16 (720×1280)": (720, 1280),
        "Instagram portrait — 4:5 (1080×1350)": (1080, 1350),
    }
    selected_ratio = st.selectbox(
        "Image format",
        list(ratio_options.keys()),
        key="cloudflare_thumbnail_ratio"
    )
    headline = st.text_input(
        "Optional thumbnail headline",
        placeholder="Example: STOP HAIR FALL",
        max_chars=45,
        key="cloudflare_thumbnail_headline"
    )
    headline_position = st.selectbox(
        "Headline position",
        ["Bottom", "Top", "Center"],
        key="cloudflare_thumbnail_headline_position"
    )

    if st.button("Generate thumbnail", type="primary", key="cloudflare_generate_thumbnail"):
        if not cf_account_id or not cf_api_token:
            st.error("Cloudflare credentials are missing. Add CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN to .streamlit/secrets.toml, then restart the app.")
        elif not thumbnail_prompt.strip():
            st.warning("Please enter a description for your thumbnail.")
        else:
            with st.spinner("Generating image with Cloudflare Workers AI... this may take a little while."):
                try:
                    endpoint = (
                        "https://api.cloudflare.com/client/v4/accounts/"
                        + str(cf_account_id).strip()
                        + "/ai/run/@cf/black-forest-labs/flux-1-schnell"
                    )
                    full_prompt = thumbnail_prompt.strip()
                    if avoid_prompt.strip():
                        full_prompt += "\nAvoid: " + avoid_prompt.strip()
                    payload = json.dumps({"prompt": full_prompt, "steps": 4}).encode("utf-8")
                    request = Request(
                        endpoint,
                        data=payload,
                        headers={
                            "Authorization": "Bearer " + str(cf_api_token).strip(),
                            "Content-Type": "application/json"
                        },
                        method="POST"
                    )
                    with urlopen(request, timeout=180) as response:
                        result = json.loads(response.read().decode("utf-8"))
                    image_b64 = result.get("result", {}).get("image")
                    if not image_b64:
                        raise RuntimeError("Cloudflare did not return an image. Check the token permissions and model response.")
                    raw_image = base64.b64decode(image_b64)

                    # Crop/resize FLUX output to the selected aspect ratio.
                    target_size = ratio_options[selected_ratio]
                    with Image.open(BytesIO(raw_image)) as source_image:
                        source_image = source_image.convert("RGB")
                        final_image = ImageOps.fit(
                            source_image,
                            target_size,
                            method=Image.Resampling.LANCZOS,
                            centering=(0.5, 0.5)
                        )

                    # Optional readable headline overlay.
                    if headline.strip():
                        draw = ImageDraw.Draw(final_image)
                        font_size = max(36, int(target_size[0] * 0.075))
                        font = None
                        for font_path in ["arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"]:
                            try:
                                font = ImageFont.truetype(font_path, font_size)
                                break
                            except OSError:
                                continue
                        if font is None:
                            font = ImageFont.load_default()

                        # Wrap the headline into at most 2 lines.
                        words = headline.strip().split()
                        lines = []
                        current = ""
                        max_width = int(target_size[0] * 0.88)
                        for word in words:
                            candidate = (current + " " + word).strip()
                            bbox = draw.textbbox((0, 0), candidate, font=font, stroke_width=2)
                            if bbox[2] - bbox[0] <= max_width or not current:
                                current = candidate
                            else:
                                lines.append(current)
                                current = word
                        if current:
                            lines.append(current)
                        if len(lines) > 2:
                            lines = [" ".join(lines[:-1]), lines[-1]]

                        line_heights = []
                        line_widths = []
                        for line in lines:
                            bbox = draw.textbbox((0, 0), line, font=font, stroke_width=3)
                            line_widths.append(bbox[2] - bbox[0])
                            line_heights.append(bbox[3] - bbox[1])
                        total_height = sum(line_heights) + max(0, len(lines) - 1) * int(font_size * 0.15)
                        margin = int(target_size[0] * 0.05)
                        if headline_position == "Top":
                            y = margin
                        elif headline_position == "Center":
                            y = (target_size[1] - total_height) // 2
                        else:
                            y = target_size[1] - total_height - margin

                        # Semi-transparent dark band behind text for contrast.
                        band = Image.new("RGBA", target_size, (0, 0, 0, 0))
                        band_draw = ImageDraw.Draw(band)
                        band_top = max(0, y - int(font_size * 0.25))
                        band_bottom = min(target_size[1], y + total_height + int(font_size * 0.35))
                        band_draw.rectangle((0, band_top, target_size[0], band_bottom), fill=(0, 0, 0, 105))
                        final_image = Image.alpha_composite(final_image.convert("RGBA"), band)
                        draw = ImageDraw.Draw(final_image)
                        for line, line_width, line_height in zip(lines, line_widths, line_heights):
                            x = (target_size[0] - line_width) // 2
                            draw.text(
                                (x, y), line, font=font, fill="white",
                                stroke_width=max(2, int(font_size * 0.04)), stroke_fill="black"
                            )
                            y += line_height + int(font_size * 0.15)
                        final_image = final_image.convert("RGB")
                    else:
                        final_image = final_image.convert("RGB")

                    output_buffer = BytesIO()
                    final_image.save(output_buffer, format="PNG", optimize=True)
                    final_bytes = output_buffer.getvalue()
                    st.session_state["cloudflare_thumbnail_bytes"] = final_bytes
                    st.session_state["cloudflare_thumbnail_prompt_used"] = thumbnail_prompt.strip()
                    st.session_state["cloudflare_thumbnail_size"] = selected_ratio
                    st.success("Thumbnail generated and formatted successfully.")
                except HTTPError as exc:
                    details = exc.read().decode("utf-8", errors="replace")
                    st.error(f"Cloudflare API error ({exc.code}): {details[:1200]}")
                except URLError as exc:
                    st.error(f"Could not connect to Cloudflare: {exc.reason}")
                except Exception as exc:
                    st.error(f"Thumbnail generation failed: {exc}")

    generated_thumbnail = st.session_state.get("cloudflare_thumbnail_bytes")
    if generated_thumbnail:
        st.image(generated_thumbnail, caption="Generated thumbnail", use_container_width=True)
        st.download_button(
            "Download formatted thumbnail (PNG)",
            data=generated_thumbnail,
            file_name="youtube_thumbnail.png",
            mime="image/png",
            key="download_cloudflare_thumbnail"
        )
        st.caption("The image is cropped to your selected aspect ratio. Review it for visual artifacts and check text readability before publishing.")

        # Save generated thumbnails to a persistent local library.
        thumbnail_library_dir = DATA / "thumbnails"
        thumbnail_library_dir.mkdir(parents=True, exist_ok=True)
        thumbnail_library_index = thumbnail_library_dir / "library.json"
        saved_thumbnail_records = load_json(thumbnail_library_index, [])
        if not isinstance(saved_thumbnail_records, list):
            saved_thumbnail_records = []

        if st.button("Save to Thumbnail Library", key="save_cloudflare_thumbnail"):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            image_filename = f"thumbnail_{timestamp}.png"
            image_path = thumbnail_library_dir / image_filename
            image_path.write_bytes(generated_thumbnail)
            saved_thumbnail_records.insert(0, {
                "id": timestamp,
                "filename": image_filename,
                "prompt": st.session_state.get("cloudflare_thumbnail_prompt_used", ""),
                "format": st.session_state.get("cloudflare_thumbnail_size", ""),
                "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            save_json(thumbnail_library_index, saved_thumbnail_records)
            st.success("Thumbnail saved to your local library.")

    # Browse previously saved thumbnails.
    thumbnail_library_dir = DATA / "thumbnails"
    thumbnail_library_index = thumbnail_library_dir / "library.json"
    saved_thumbnail_records = load_json(thumbnail_library_index, [])
    if isinstance(saved_thumbnail_records, list) and saved_thumbnail_records:
        st.divider()
        st.subheader("Saved Thumbnail Library")
        st.caption("Saved images stay in your project folder under data/thumbnails.")
        for record in saved_thumbnail_records[:30]:
            image_path = thumbnail_library_dir / record.get("filename", "")
            if image_path.is_file():
                with st.expander(f"{record.get('saved_at', 'Saved thumbnail')} · {record.get('format', '')}"):
                    st.image(str(image_path), use_container_width=True)
                    st.caption(record.get("prompt", ""))
                    st.download_button(
                        "Download saved thumbnail",
                        data=image_path.read_bytes(),
                        file_name=image_path.name,
                        mime="image/png",
                        key=f"download_saved_thumbnail_{record.get('id', image_path.name)}"
                    )
