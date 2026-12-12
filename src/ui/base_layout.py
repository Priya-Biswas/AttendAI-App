import streamlit as st


# ==========================================
# ATTENDAI THEME CONFIGURATION
# ==========================================

THEMES = {
    "light": {
        "background": "#E8F1FA",
        "navigation": "#162A43",
        "primary": "#217F80",
        "card": "#F8FBFF",
        "text": "#162A43",
        "muted": "#526B80",
        "border": "#D0DFEB",
        "accent": "#D4E6EE"
    },
    "dark": {
        "background": "#101C2E",
        "navigation": "#0B1422",
        "primary": "#256E76",
        "card": "#1D2C40",
        "text": "#EAF2FA",
        "muted": "#AABDD1",
        "border": "#30445B",
        "accent": "#234052"
    }
}


# ==========================================
# THEME MANAGEMENT
# ==========================================

def get_theme():

    if "theme" not in st.session_state:
        st.session_state.theme = "light"

    return THEMES[st.session_state.theme]


def toggle_theme():

    if st.session_state.theme == "light":
        st.session_state.theme = "dark"
    else:
        st.session_state.theme = "light"


def render_theme_toggle():

    get_theme()

    if st.session_state.theme == "light":

        label = "Dark Mode"
        icon = ":material/dark_mode:"

    else:

        label = "Light Mode"
        icon = ":material/light_mode:"

    st.button(
        label,
        icon=icon,
        key="theme_toggle",
        on_click=toggle_theme,
        width="stretch"
    )


# ==========================================
# HOMEPAGE BACKGROUND
# ==========================================

def style_background_home():

    theme = get_theme()

    st.markdown(f"""
        <style>

            .stApp.stApp {{
                background-color: {theme["background"]} !important;

                background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 900' preserveAspectRatio='none'%3E%3Cpath d='M0 350 Q360 150 720 350 T1440 350 V900 H0Z' fill='%236BAEBC' opacity='0.08'/%3E%3Cpath d='M0 650 Q360 450 720 650 T1440 650 V900 H0Z' fill='%236BAEBC' opacity='0.09'/%3E%3C/svg%3E") !important;

                background-size: 100% 100% !important;
                background-position: center !important;
                background-repeat: no-repeat !important;
                background-attachment: fixed !important;
            }}

            .stApp div[data-testid="stColumn"] {{
                background-color: {theme["card"]} !important;
                border: 1px solid {theme["border"]} !important;
                padding: 1.5rem !important;
                border-radius: 1rem !important;
            }}

        </style>
    """, unsafe_allow_html=True)


# ==========================================
# DASHBOARD BACKGROUND
# ==========================================

def style_background_dashboard():

    theme = get_theme()

    st.markdown(f"""
        <style>

            .stApp.stApp {{
                background: {theme["background"]} !important;
            }}

        </style>
    """, unsafe_allow_html=True)


# ==========================================
# GLOBAL APPLICATION STYLING
# ==========================================

def style_base_layout():

    theme = get_theme()

    st.markdown(f"""
        <style>

            :root {{
                --theme-background: {theme["background"]};
                --theme-text: {theme["text"]};
                --theme-primary: {theme["primary"]};
                --theme-navigation: {theme["navigation"]};
                --theme-accent: {theme["accent"]};
                --theme-border: {theme["border"]};
                --theme-card: {theme["card"]};
                --theme-muted: {theme["muted"]};
            }}

        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <style>

        @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&display=swap');

        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&display=swap');


        /* =================================
           STREAMLIT DEFAULT ELEMENTS
        ================================= */

        #MainMenu, footer, header {
            visibility: hidden;
        }

        .block-container {
            padding-top: 1.5rem !important;
        }


        /* =================================
           TYPOGRAPHY
        ================================= */

        h1 {
            font-family: 'Outfit', sans-serif !important;
            font-weight: 700 !important;
            font-size: 3.5rem !important;
            line-height: 1.1 !important;
            margin-bottom: 0rem !important;
            color: var(--theme-text) !important;
        }

        h2 {
            font-family: 'Outfit', sans-serif !important;
            font-weight: 700 !important;
            font-size: 2rem !important;
            line-height: 1.2 !important;
            margin-bottom: 0rem !important;
            color: var(--theme-text) !important;
        }

        h3, h4, p {
            font-family: 'Outfit', sans-serif;
        }

        h3, h4 {
            color: var(--theme-text) !important;
        }


        /* =================================
           DIALOGS
        ================================= */

        div[data-testid="stDialog"] div[role="dialog"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 1rem !important;
        }

        div[data-testid="stDialog"] h1,
        div[data-testid="stDialog"] h2,
        div[data-testid="stDialog"] h3,
        div[data-testid="stDialog"] h4,
        div[data-testid="stDialog"] p {
            color: var(--theme-text) !important;
        }


        /* =================================
           WIDGET LABELS
        ================================= */

        .stApp [data-testid="stWidgetLabel"] p,
        div[data-testid="stDialog"] [data-testid="stWidgetLabel"] p {
            color: var(--theme-text) !important;
        }


        /* =================================
           EXPANDERS
        ================================= */

        .stApp [data-testid="stExpander"] summary,
        .stApp [data-testid="stExpander"] summary p {
            color: var(--theme-text) !important;
        }


        /* =================================
           TEXT INPUTS
        ================================= */

        .stApp [data-testid="stTextInput"] div[data-baseweb="base-input"] {
            background-color: var(--theme-card) !important;
            border-radius: 0.75rem !important;
            border: none !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stTextInput"] div[data-baseweb="input"] {
            background-color: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stTextInput"] input {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        .stApp [data-testid="stTextInput"] input::placeholder {
            color: var(--theme-muted) !important;
            opacity: 0.8;
        }

        .stApp [data-testid="stTextInput"] button {
            background-color: transparent !important;
            color: var(--theme-text) !important;
            border: none !important;
            box-shadow: none !important;
            padding: 8px !important;
            transform: none !important;
        }

        .stApp [data-testid="stTextInputRootElement"] {
            background-color: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 0.75rem !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stTextInputRootElement"]:focus-within {
            border-color: var(--theme-primary) !important;
        }

        .stApp [data-testid="stTextInputRootElement"] button {
            background-color: transparent !important;
            color: var(--theme-text) !important;
        }


        /* =================================
           BUTTONS
        ================================= */

        button {
            border-radius: 0.75rem !important;
            background-color: var(--theme-primary) !important;
            color: white !important;
            padding: 10px 20px !important;
            border: none !important;
            transition: transform 0.25s ease-in-out !important;
        }

        button[kind="secondary"] {
            background-color: var(--theme-accent) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
        }

        button[kind="tertiary"] {
            background-color: var(--theme-accent) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
        }

        button:hover:not(:disabled) {
            transform: scale(1.03);
        }

        button:disabled {
            opacity: 0.55 !important;
            cursor: not-allowed !important;
            transform: none !important;
        }


        /* =================================
           SELECTBOX AND DROPDOWNS
        ================================= */

            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"],
            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
                background: var(--theme-card) !important;
                color: var(--theme-text) !important;
                border-radius: 0.75rem !important;
                box-shadow: none !important;
            }

            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
                border: 1px solid var(--theme-border) !important;
            }

            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] span,
            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] input {
                color: var(--theme-text) !important;
                background-color: transparent !important;
            }

            .stApp [data-testid="stSelectbox"] svg {
                color: var(--theme-text) !important;
                fill: currentColor !important;
            }

            .stApp [data-testid="stSelectbox"] button {
                background: transparent !important;
                color: var(--theme-text) !important;
                border: none !important;
                padding: 8px !important;
                box-shadow: none !important;
                transform: none !important;
            }

            .stApp [data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within > div {
                border-color: var(--theme-primary) !important;
            }
            
            [data-testid="stSelectbox"] [data-baseweb="select"] > div,
            [data-testid="stSelectbox"] [role="combobox"] {
                background-color: var(--theme-card) !important;
                color: var(--theme-text) !important;
                border-color: var(--theme-border) !important;
                box-shadow: none !important;
            }

            [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
                border-color: var(--theme-primary) !important;
                box-shadow: none !important;
            }

            [data-testid="stSelectbox"] [data-baseweb="select"] div {
                color: var(--theme-text) !important;
            }
            
            [data-testid="stSelectbox"] [data-baseweb="select"] div {
                background-color: var(--theme-card) !important;
                border-color: var(--theme-border) !important;
            }

            [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within,
            [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
                border-color: var(--theme-primary) !important;
                outline-color: var(--theme-primary) !important;
                box-shadow: none !important;
            }
            .attendance-table {
            width: 100%;
            overflow-x: auto;
            border: 1px solid var(--theme-border);
            border-radius: 12px;
        }

        .attendance-table table {
            width: 100%;
            border-collapse: collapse;
            background: var(--theme-card) !important;
            color: var(--theme-text) !important;
            margin: 0 !important;
        }

        .attendance-table th {
            background: var(--theme-primary) !important;
            color: white !important;
            padding: 12px !important;
            text-align: left !important;
        }

        .attendance-table td {
            background: var(--theme-card) !important;
            color: var(--theme-text) !important;
            padding: 12px !important;
            border: 1px solid var(--theme-border) !important;
        }
        /* CAMERA, AUDIO AND EXPANDER STYLING */

        [data-testid="stCameraInput"] video,
        [data-testid="stCameraInput"] [data-testid="stImage"],
        [data-testid="stAudioInput"] > div {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border-color: var(--theme-border) !important;
        }

        /* DIALOG THEME STYLING */

        /* ATTENDANCE RESULT TABLE */

        [data-testid="stDialog"] table.dataframe {
            width: 100% !important;
            border-collapse: collapse !important;
            background-color: var(--theme-card) !important;
        }

        [data-testid="stDialog"] table.dataframe th {
            background-color: #207C80 !important;
            color: #FFFFFF !important;
            padding: 12px !important;
            text-align: center !important;
            border: 1px solid var(--theme-border) !important;
        }

        [data-testid="stDialog"] table.dataframe td {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            padding: 12px !important;
            text-align: center !important;
            border: 1px solid var(--theme-border) !important;
        }

        /* DIALOG PRIMARY BUTTON TEXT */

        /* ALERT THEME STYLING */

        [data-testid="stAlert"] {
            background-color: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            border-left: 4px solid #E5A93D !important;
            border-radius: 10px !important;
        }

        [data-testid="stAlert"] div[role="alert"] {
            background-color: transparent !important;
        }

        [data-testid="stAlert"] p {
            color: var(--theme-text) !important;
        }

        [data-testid="stDialog"] button[kind="primary"],
        [data-testid="stDialog"] button[kind="primary"] * {
            color: #FFFFFF !important;
        }

        [data-testid="stDialog"] [role="dialog"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 16px !important;
        }
        /* SELECTBOX THEME STYLING */

        [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border-color: var(--theme-border) !important;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] svg {
            color: var(--theme-text) !important;
            fill: var(--theme-text) !important;
            background-color: transparent !important;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] > div > div {
            background-color: transparent !important;
            color: var(--theme-text) !important;
        }

        [role="listbox"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        [role="option"] {
            color: var(--theme-text) !important;
        }
        /* SELECTBOX ARROW FIX */

        [data-testid="stSelectbox"] [data-baseweb="select"] div {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] svg {
            background: transparent !important;
            color: var(--theme-text) !important;
            fill: var(--theme-text) !important;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] button {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }
        /* REACT ARIA SELECTBOX FIX */

        .stApp [data-testid="stSelectbox"] [role="group"] {
            background: var(--theme-card) !important;
            border-color: var(--theme-border) !important;
        }

        .stApp [data-testid="stSelectbox"] input[role="combobox"] {
            background: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        .stApp [data-testid="stSelectbox"] button[aria-haspopup="listbox"] {
            background: var(--theme-card) !important;
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: none !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stSelectbox"] button[aria-haspopup="listbox"] svg {
            color: var(--theme-text) !important;
            fill: currentColor !important;
            background: transparent !important;
        }
        /* REACT ARIA SELECTBOX FIX */

        .stApp [data-testid="stSelectbox"] [role="group"] {
            background: var(--theme-card) !important;
            border-color: var(--theme-border) !important;
        }

        .stApp [data-testid="stSelectbox"] input[role="combobox"] {
            background: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        .stApp [data-testid="stSelectbox"] button[aria-haspopup="listbox"] {
            background: var(--theme-card) !important;
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: none !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stSelectbox"] button[aria-haspopup="listbox"] svg {
            color: var(--theme-text) !important;
            fill: currentColor !important;
            background: transparent !important;
        }
        /* FILE UPLOADER THEME FIX */

        [data-testid="stFileUploaderDropzone"] {
            background-color: var(--theme-card) !important;
            border: 1px dashed var(--theme-border) !important;
            border-radius: 12px !important;
        }

        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] span {
            color: var(--theme-text) !important;
        }
        /* AUDIO TIMER STYLING */

        [data-testid="stAudioInputWaveformTimeCode"] {
            background: transparent !important;
            background-color: transparent !important;
            color: var(--theme-text) !important;
            border: none !important;
            box-shadow: none !important;
        }
        [data-testid="stExpander"] details {
            background-color: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 12px !important;
        }

        [data-testid="stExpander"] summary {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        [data-testid="stExpander"] summary:hover {
            background-color: var(--theme-accent) !important;
        }

        [data-testid="stExpander"] summary svg {
            color: var(--theme-text) !important;
        }
        /* =================================
           DROPDOWN MENU OPTIONS
        ================================= */

        ul[role="listbox"],
        div[role="listbox"],
        div[data-baseweb="menu"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 0.75rem !important;
        }

        li[role="option"],
        div[role="option"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
        }

        [role="option"]:hover,
        [role="option"][aria-selected="true"] {
            background-color: var(--theme-accent) !important;
            color: var(--theme-text) !important;
        }


        /* =================================
           TOAST NOTIFICATIONS
        ================================= */

        div[data-testid="stToast"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 0.75rem !important;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12) !important;
        }

        div[data-testid="stToast"] p,
        div[data-testid="stToast"] span {
            color: var(--theme-text) !important;
        }

        div[data-testid="stToast"] button {
            background-color: transparent !important;
            color: var(--theme-text) !important;
            padding: 6px !important;
            transform: none !important;
        }


        /* =================================
           DIVIDERS
        ================================= */

        hr {
            border-color: var(--theme-border) !important;
        }
        /* =================================
        FINAL UI CONTRAST FIXES
        ================================= */

        /* ALERT AND WARNING BOXES */

        [data-testid="stAlert"],
        [data-testid="stAlertContainer"],
        [data-testid="stAlert"] [role="alert"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border-radius: 10px !important;
        }

        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div {
            color: var(--theme-text) !important;
        }

        /* DIALOG TEXT INPUTS */

        [data-testid="stDialog"] [data-testid="stTextInput"] input,
        [data-testid="stDialog"] [data-testid="stTextInputRootElement"],
        [data-testid="stDialog"] [data-baseweb="input"],
        [data-testid="stDialog"] [data-baseweb="base-input"] {
            background-color: var(--theme-card) !important;
            color: var(--theme-text) !important;
            border-color: var(--theme-border) !important;
        }

        /* INPUT PLACEHOLDERS */

        [data-testid="stTextInput"] input::placeholder {
            color: var(--theme-muted) !important;
            opacity: 1 !important;
        }

        /* CAPTIONS AND HELPER TEXT */

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        [data-testid="stCaptionContainer"] span {
            color: var(--theme-muted) !important;
            opacity: 1 !important;
        }

        /* LOADING AND SPINNER TEXT */

        [data-testid="stSpinner"],
        [data-testid="stSpinner"] p,
        [data-testid="stSpinner"] span {
            color: var(--theme-text) !important;
        }
        /* INFORMATION ALERT THEME FIX */

        .stApp [data-testid="stAlertContainer"]:has(
            [data-testid="stAlertContentInfo"]
        ) {
            background: var(--theme-card) !important;
            background-color: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            border-left: 4px solid #E5A93D !important;
            border-radius: 10px !important;
        }

        .stApp [data-testid="stAlertContentInfo"],
        .stApp [data-testid="stAlertContentInfo"] div {
            background: transparent !important;
            color: var(--theme-text) !important;
        }

        .stApp [data-testid="stAlertContentInfo"] p,
        .stApp [data-testid="stAlertContentInfo"] span {
            color: var(--theme-text) !important;
        }
        /* SINGLE ALERT BORDER FIX */

        .stApp [data-testid="stAlert"] {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }

        .stApp [data-testid="stAlertContainer"] {
            background: var(--theme-card) !important;
            border: 1px solid var(--theme-border) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }

        .stApp [data-testid="stAlertContainer"]:has(
            [data-testid="stAlertContentInfo"]
        ) {
            border-left: 4px solid #E9AD35 !important;
        }

        .stApp [data-testid="stAlertContentInfo"] {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
        }

        .stApp [data-testid="stAlertContainer"] p {
            color: var(--theme-text) !important;
        }
        /* TOP NAVIGATION FIX */

        .stApp .st-key-top_navigation [data-testid="stColumn"] {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
            min-height: 0 !important;
            border-radius: 0 !important;
            animation: none !important;
            transform: none !important;
        }

        .stApp .st-key-top_navigation button {
            width: 100% !important;
            min-height: 40px !important;
            padding: 8px 12px !important;
            white-space: nowrap !important;
        }

        .stApp .st-key-top_navigation button p {
            white-space: nowrap !important;
            overflow: visible !important;
            text-overflow: clip !important;
        }
        /* TOP RIGHT NAVIGATION */

        .st-key-top_navigation {
            position: fixed !important;
            top: 20px !important;
            right: 25px !important;
            width: 290px !important;
            z-index: 999 !important;
            background: transparent !important;
            padding: 0 !important;
            border: none !important;
            box-shadow: none !important;
        }

        .st-key-top_navigation [data-testid="stColumn"] {
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
            box-shadow: none !important;
        }

        .st-key-top_navigation button {
            border-radius: 12px !important;
            white-space: nowrap !important;
            min-height: 42px !important;
        }

        /* TEAL NAVIGATION ICONS */

        .st-key-top_navigation [data-testid="stIconMaterial"] {
            color: #439C9D !important;
        }

        /* SMALL SCREEN SUPPORT */

        @media (max-width: 600px) {
            .st-key-top_navigation {
                top: 10px !important;
                right: 10px !important;
                width: 250px !important;
            }
        }

        /* HIDE DUPLICATE CAMERA STOP BUTTON */
        .st-key-stop_liveness_camera {
            display: none !important;
        }
        </style>


    """, unsafe_allow_html=True)