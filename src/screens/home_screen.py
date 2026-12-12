import streamlit as st
import base64

from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import (
    style_base_layout,
    style_background_home,
    get_theme
)


def portal_card(role, description, icon_type):
    theme = get_theme()

    is_dark = st.session_state.theme == "dark"
    icon_color = "#75BEBB" if is_dark else "#218D8B"

    if icon_type == "student":
        icon_path = """
            <path d="M4 17L24 7L44 17L24 27Z"/>
            <path d="M12 22V34Q24 44 36 34V22"/>
            <path d="M44 17V32"/>
        """
    else:
        icon_path = """
            <rect x="5" y="5" width="38"
                  height="28" rx="4"/>
            <path d="M24 33V43"/>
            <path d="M14 43H34"/>
            <path d="M13 14H35"/>
            <path d="M13 22H28"/>
        """

    svg = f"""
        <svg xmlns="http://www.w3.org/2000/svg"
             width="64" height="64"
             viewBox="0 0 48 48"
             fill="none"
             stroke="{icon_color}"
             stroke-width="2.5"
             stroke-linecap="round"
             stroke-linejoin="round">
            {icon_path}
        </svg>
    """

    icon = base64.b64encode(
        svg.encode("utf-8")
    ).decode("utf-8")

    st.html(f"""
        <div style="
            text-align:center;
            padding:8px 0 16px;
        ">

            <img
                src="data:image/svg+xml;base64,{icon}"
                alt="{role} icon"
                style="width:64px; height:64px;"
            >

            <h3 style="
                color:{theme['text']} !important;
                font-size:24px;
                font-weight:700;
                margin:16px 0 6px;
                padding:0;
            ">
                {role} Portal
            </h3>

            <p style="
                color:{theme['muted']} !important;
                font-size:14px;
                margin:0;
            ">
                {description}
            </p>

        </div>
    """)


def home_screen():

    style_base_layout()
    style_background_home()

    header_home()

    col1, col2 = st.columns(2, gap="medium")

    with col1:

        portal_card(
            "Student",
            "View your attendance",
            "student"
        )

        if st.button(
            "Continue →",
            key="student_portal",
            type="primary",
            use_container_width=True
        ):
            st.session_state["login_type"] = "student"
            st.rerun()

    with col2:

        portal_card(
            "Teacher",
            "Manage your classes",
            "teacher"
        )

        if st.button(
            "Continue →",
            key="teacher_portal",
            type="primary",
            use_container_width=True
        ):
            st.session_state["login_type"] = "teacher"
            st.rerun()

    footer_home()