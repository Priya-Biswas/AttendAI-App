import streamlit as st
from src.ui.base_layout import get_theme


def footer_home():
    theme = get_theme()

    st.html(f"""
        <div style="
            margin-top:24px;
            padding:12px 0;
            text-align:center;
        ">
            <p style="
                font-size:13px;
                font-weight:400;
                color:{theme['muted']} !important;
                margin:0;
            ">
                AttendAI · Smart Attendance Management
            </p>
        </div>
    """)


def footer_dashboard():
    footer_home()