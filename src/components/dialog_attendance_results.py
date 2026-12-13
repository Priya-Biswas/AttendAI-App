import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time

from src.database.db import create_attendance


def show_attendance_result(df, logs, unknown_faces=None):

    st.write("Please review attendance before confirming.")

    st.markdown(
        df.to_html(index=False, escape=True),
        unsafe_allow_html=True
    )

    # ==========================================
    # UNKNOWN FACE DETECTION ALERT
    # ==========================================

    if unknown_faces:

        unknown_count = len(unknown_faces)

        st.divider()

        st.warning(
            f"{unknown_count} unmatched face detection(s) found."
        )

        with st.expander("View detection details"):

            for face in unknown_faces:

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.write(
                        f"📷 {face['photo']} — "
                        f"Face {face['face_number']}"
                    )

                with col2:

                    st.caption("Unmatched")

            st.markdown("""
                <div style="
                    background: var(--theme-card);
                    color: var(--theme-text);
                    border: 1px solid var(--theme-border);
                    border-left: 4px solid #24878A;
                    border-radius: 10px;
                    padding: 14px;
                    margin-top: 12px;
                    font-size: 14px;
                    line-height: 1.7;
                ">
                    <strong>What to do next?</strong><br>
                    Ask unregistered students to register
                    through the Student Portal and join
                    this subject.<br>
                    For registered students, try a clearer photo.
                </div>
            """, unsafe_allow_html=True)

        st.caption(
            "You can continue saving attendance for "
            "recognized students or discard and try again."
        )

    # ==========================================
    # ATTENDANCE CONFIRMATION
    # ==========================================

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Discard", width="stretch"):

            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = []
            st.session_state.pop("unknown_faces", None)

            st.rerun()

    with col2:

        if st.button(
            "Confirm & Save",
            width="stretch",
            type="primary"
        ):

            try:

                create_attendance(logs)

                st.toast("Attendance taken")

                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.session_state.pop("unknown_faces", None)

                st.rerun()

            except Exception as e:

                st.error("Sync failed!")


@st.dialog("Attendance Reports")
def attendance_result_dialog(df, logs):

    show_attendance_result(
        df,
        logs,
        unknown_faces=st.session_state.get(
            "unknown_faces", []
        )
    )