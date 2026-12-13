import streamlit as st
import segno
import io
from urllib.parse import urlencode


@st.dialog("Share Class Link")
def share_subject_dialog(subject_name, subject_code):

    st.html("""
        <style>
        [data-testid="stDialog"] [data-testid="stCode"],
        [data-testid="stDialog"] [data-testid="stCode"] pre {
            background: var(--theme-card) !important;
            border: 1px solid var(--theme-muted);
            border-radius: 10px !important;
        }

        [data-testid="stDialog"] [data-testid="stCode"] code,
        [data-testid="stDialog"] [data-testid="stCode"] span {
            color: var(--theme-text) !important;
        }
        </style>
    """)

    app_domain = "https://attendai-system.streamlit.app"

    query = urlencode({"join-code": subject_code})
    join_url = f"{app_domain}/?{query}"

    st.caption(f"Invite students to join {subject_name}")

    # Generate QR code
    qr = segno.make_qr(join_url)

    out = io.BytesIO()

    qr.save(
        out,
        kind="png",
        scale=10,
        border=4,
        dark="#102A43",
        light="#FFFFFF"
    )

    # Dialog layout
    col1, col2 = st.columns([1.2, 1], gap="medium")

    with col1:

        st.markdown("**Class Code**")

        st.code(
            str(subject_code),
            language=None
        )

        st.markdown("**Invitation Link**")

        st.code(
            join_url,
            language=None,
            wrap_lines=True
        )

    with col2:

        st.markdown("**Scan to Join**")

        st.image(
            out.getvalue(),
            width="stretch"
        )

        st.caption("Scan using your phone camera.")

    st.divider()

    st.caption(
        "Share the invitation link or class code "
        "with your students."
    )