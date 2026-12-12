import streamlit as st

from src.screens.home_screen import home_screen
from src.screens.teacher_screen import teacher_screen
from src.screens.student_screen import student_screen

from src.components.dialog_auto_enroll import auto_enroll_dialog
from src.components.header import get_theme_logo
from src.ui.base_layout import render_theme_toggle, get_theme


def go_home():

    current_theme = st.session_state.get("theme", "light")

    st.session_state.clear()

    st.session_state["theme"] = current_theme
    st.session_state["login_type"] = None

    st.query_params.clear()


def render_navigation():

    theme = get_theme()

    is_home = st.session_state.get("login_type") is None
    is_logged_in = st.session_state.get("is_logged_in", False)

    is_dark = st.session_state.theme == "dark"

    ai_color = "#69BDB9" if is_dark else "#218D8B"

    if not is_home:

        logo = get_theme_logo()

        st.html(
            f"""
            <style>
                .navigation-brand {{
                    position: fixed;
                    top: 20px;
                    left: 24px;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                    z-index: 999;
                }}

                .navigation-brand svg {{
                    width: 44px;
                    height: 44px;
                }}

                .navigation-brand-name {{
                    font-size: 26px;
                    font-weight: 750;
                    color: {theme['text']};
                }}
            </style>

            <div class="navigation-brand">
                {logo}
                <div class="navigation-brand-name">
                    Attend<span style="color:{ai_color};">AI</span>
                </div>
            </div>
            """,
            
        )

    with st.container(key="top_navigation"):

        home_col, theme_col = st.columns([1, 1.4])

        with home_col:

            if not is_home:

                if is_logged_in:

                    st.button(
                        "Logout",
                        icon=":material/logout:",
                        key="home_navigation",
                        on_click=go_home,
                        width="stretch"
                    )

                else:

                    st.button(
                        "Home",
                        icon=":material/home:",
                        key="home_navigation",
                        on_click=go_home,
                        width="stretch"
                    )

        with theme_col:

            render_theme_toggle()


def main():

    st.set_page_config(
        page_title="AttendAI - AI-Powered Attendance System",
        page_icon="assets/favicon.png"
    )

    if "login_type" not in st.session_state:
        st.session_state["login_type"] = None

    render_navigation()

    match st.session_state["login_type"]:

        case "teacher":
            teacher_screen()

        case "student":
            student_screen()

        case None:
            home_screen()

    join_code = st.query_params.get("join-code")

    if join_code:

        if st.session_state.login_type != "student":

            st.session_state.login_type = "student"
            st.rerun()

        if (
            st.session_state.get("is_logged_in")
            and st.session_state.get("user_role") == "student"
        ):

            auto_enroll_dialog(join_code)


main()