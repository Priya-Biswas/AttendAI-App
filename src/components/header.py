import streamlit as st
import base64
from pathlib import Path
import streamlit.components.v1 as components

from src.ui.base_layout import get_theme


def get_logo():
    logo_path = (
        Path(__file__).resolve().parents[2]
        / "assets"
        / "favicon.png"
    )

    return base64.b64encode(
        logo_path.read_bytes()
    ).decode()


def get_theme_logo():
    get_theme()

    is_dark = st.session_state.theme == "dark"

    logo_bg = "#1C3047" if is_dark else "#D3E5F2"
    face_color = "#7FA9D4" if is_dark else "#244B72"
    scan_color = "#75BEBB" if is_dark else "#439C9D"

    return f"""
        <svg width="90" height="90"
             viewBox="0 0 80 80"
             xmlns="http://www.w3.org/2000/svg"
             role="img"
             aria-label="AttendAI logo">

            <rect width="80" height="80"
                  rx="17" fill="{logo_bg}"/>

            <path d="M10 25V17Q10 10 17 10H25
                     M55 10H63Q70 10 70 17V25
                     M10 55V63Q10 70 17 70H25"
                  stroke="{scan_color}"
                  stroke-width="5"
                  fill="none"
                  stroke-linecap="round"/>

            <path d="M25 34Q17 16 40 17
                     Q63 16 55 36L50 48
                     Q40 60 30 48Z"
                  fill="{face_color}"/>

            <path d="M28 30Q40 35 49 26
                     L52 40Q48 52 40 52
                     Q30 52 28 40Z"
                  fill="{logo_bg}"/>

            <path d="M20 66Q23 53 33 53
                     L40 58L47 53Q56 53 59 66Z"
                  fill="{face_color}"/>

            <path d="M16 36H64"
                  stroke="{scan_color}"
                  stroke-width="4"
                  stroke-linecap="round"/>

            <circle cx="64" cy="64" r="12"
                    fill="#439C9D"/>

            <path d="M58 64L62 68L70 60"
                  stroke="white"
                  stroke-width="3"
                  fill="none"
                  stroke-linecap="round"
                  stroke-linejoin="round"/>

        </svg>
    """


def header_home():
    theme = get_theme()

    is_dark = st.session_state.theme == "dark"
    ai_color = "#69BDB9" if is_dark else "#218D8B"

    logo = get_theme_logo()

    html = f"""
        <style>
            body {{
                margin: 0;
                padding: 0;
                background: transparent;
                font-family: Arial, sans-serif;
            }}
        </style>

        <div style="
            display:flex;
            flex-direction:column;
            align-items:center;
            justify-content:center;
            text-align:center;
            padding-top:4px;
        ">

            {logo}

            <h1 style="
                color:{theme['text']};
                font-size:42px;
                font-weight:750;
                margin:12px 0 4px;
                padding:0;
                line-height:1.2;
            ">
                Attend<span style="color:{ai_color};">AI</span>
            </h1>

            <p style="
                color:{theme['muted']};
                font-size:15px;
                margin:4px 0 0;
                padding:0;
            ">
                AI-Powered Attendance System
            </p>

        </div>
    """

    components.html(
        html,
        height=190,
        scrolling=False
    )


def header_dashboard():
    theme = get_theme()

    is_dark = st.session_state.theme == "dark"
    ai_color = "#69BDB9" if is_dark else "#218D8B"

    logo = get_theme_logo()

    html = f"""
        <style>
            body {{
                margin:0;
                padding:0;
                background:transparent;
                font-family:Arial, sans-serif;
            }}

            svg {{
                width:48px;
                height:48px;
            }}
        </style>

        <div style="
            display:flex;
            align-items:center;
            justify-content:center;
            gap:12px;
        ">

            {logo}

            <h2 style="
                color:{theme['text']};
                font-size:30px;
                font-weight:750;
                margin:0;
            ">
                Attend<span style="color:{ai_color};">AI</span>
            </h2>

        </div>
    """

    components.html(
        html,
        height=65,
        scrolling=False
    )