import streamlit as st
from html import escape


def subject_card(name, code, section, stats=None, footer_callback=None):

    html = f"""
<div style="background:var(--theme-card); border:1px solid var(--theme-border); border-left:5px solid var(--theme-primary); padding:25px; border-radius:20px; margin-bottom:20px; color:var(--theme-text);">
<h3 style="margin:0; color:var(--theme-text); font-size:1.5rem;">{escape(str(name))}</h3>
<p style="color:var(--theme-text); margin:10px 0;">Code: <span style="background:var(--theme-accent); color:var(--theme-text); padding:3px 8px; border-radius:5px;">{escape(str(code))}</span> | Section: {escape(str(section))}</p>
"""

    if stats:
        html += '<div style="display:flex; gap:8px; flex-wrap:wrap;">'

        for icon, label, value in stats:
            html += f'<div style="background:var(--theme-accent); color:var(--theme-text); padding:5px 12px; border-radius:12px; font-size:0.9rem;">{escape(str(icon))} <b>{escape(str(value))}</b> {escape(str(label))}</div>'

        html += "</div>"

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()