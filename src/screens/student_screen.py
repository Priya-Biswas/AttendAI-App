import streamlit as st
import numpy as np
import time
from PIL import Image

from src.ui.base_layout import (
    style_background_dashboard,
    style_base_layout
)

from src.components.footer import footer_dashboard
from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card

from src.pipelines.face_pipeline import (
    predict_attendance,
    get_face_embeddings,
    train_classifier
)

from src.pipelines.voice_pipeline import get_voice_embedding

from src.database.db import (
    get_all_students,
    create_student,
    get_student_subjects,
    get_student_attendance,
    unenroll_student_to_subject,
    update_student_voice
)


# ==========================================
# STUDENT DASHBOARD
# ==========================================

def student_dashboard():

    student_data = st.session_state.student_data
    student_id = student_data["student_id"]

    st.subheader(f"Welcome, {student_data['name']}")

    # VOICE PROFILE ENROLLMENT

    with st.expander("Register Voice Profile"):

        st.info(
            "Record your own voice for voice attendance."
        )

        voice_audio = st.audio_input(
            "Say: I am present",
            key="voice_enrollment"
        )

        if st.button("Save Voice Profile"):

            if voice_audio is not None:

                voice_emb = get_voice_embedding(
                    voice_audio.getvalue()
                )

                if voice_emb is not None:

                    result = update_student_voice(
                        student_id,
                        voice_emb
                    )

                    if result:

                        st.session_state.student_data[
                            "voice_embedding"
                        ] = voice_emb

                        st.success(
                            "Voice profile saved successfully!"
                        )

                    else:
                        st.error(
                            "Could not save voice profile."
                        )

                else:
                    st.error("Voice processing failed.")

            else:
                st.warning(
                    "Please record your voice first."
                )

    st.space()

    # ENROLLED SUBJECTS

    c1, c2 = st.columns(2)

    with c1:
        st.header("Your Enrolled Subjects")

    with c2:

        if st.button(
            "Enroll in Subject",
            type="primary",
            width="stretch"
        ):
            enroll_dialog()

    st.divider()

    with st.spinner("Loading your enrolled subjects..."):

        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:

        sid = log["subject_id"]

        if sid not in stats_map:

            stats_map[sid] = {
                "total": 0,
                "attended": 0
            }

        stats_map[sid]["total"] += 1

        if log.get("is_present"):

            stats_map[sid]["attended"] += 1

    cols = st.columns(2)

    for i, sub_node in enumerate(subjects):

        sub = sub_node["subjects"]
        sid = sub["subject_id"]

        stats = stats_map.get(
            sid,
            {
                "total": 0,
                "attended": 0
            }
        )

        def unenroll_button(
            subject_id=sid,
            subject_name=sub["name"]
        ):

            if st.button(
                "Unenroll from this course",
                type="tertiary",
                width="stretch",
                icon=":material/delete_forever:",
                key=f"unenroll_{subject_id}"
            ):

                unenroll_student_to_subject(
                    student_id,
                    subject_id
                )

                st.toast(
                    f"Unenrolled from {subject_name} successfully!"
                )

                st.rerun()

        with cols[i % 2]:

            subject_card(
                name=sub["name"],
                code=sub["subject_code"],
                section=sub["section"],
                stats=[
                    ("📅", "Total", stats["total"]),
                    ("✅", "Attended", stats["attended"])
                ],
                footer_callback=unenroll_button
            )

    footer_dashboard()


# ==========================================
# STUDENT LOGIN
# ==========================================

def student_screen():

    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:

        student_dashboard()
        return

    # ======================================
    # LOGIN HEADING
    # ======================================

    st.header(
        "Student Login",
        text_alignment="center",
        anchor=False
    )

    st.html("""
        <p style="
            text-align:center;
            color:var(--theme-text);
            opacity:0.75;
            font-size:15px;
            margin-bottom:0;
        ">
            Position your face in the center and take a photo.
        </p>
    """)


    if "photo_attempt" not in st.session_state:
        st.session_state.photo_attempt = 0

    def reset_verification():
        for key in ("photo_frame", "photo_verified_at", "photo_face_result"):
            st.session_state.pop(key, None)
        st.session_state.photo_attempt += 1

    verified_at = st.session_state.get("photo_verified_at")
    if verified_at is not None and time.monotonic() - verified_at > 180:
        reset_verification()
        st.warning("Photo expired. Please capture a new photo.")

    verified_frame = st.session_state.get("photo_frame")
    if verified_frame is None:
        with st.container(key="student_camera_panel"):
            photo = st.camera_input(
                "Capture your face in good lighting",
                key=f"student_photo_{st.session_state.photo_attempt}",
                label_visibility="collapsed"
            )
            if photo is not None:
                if st.button("Verify Face", type="primary", width="stretch"):
                    try:
                        with Image.open(photo) as image:
                            frame = np.array(image.convert("RGB"))
                    except (OSError, ValueError):
                        st.error("Could not read the photo. Please capture it again.")
                    else:
                        st.session_state.photo_frame = frame
                        st.session_state.photo_verified_at = time.monotonic()
                        st.rerun()
            st.html("""<div class="attendai-camera-note" style="text-align:center !important; font-size:12px !important; color:var(--theme-muted) !important; line-height:1.5;">Photo verification only · No liveness check<br>Use consented test profiles only.</div>""")
        footer_dashboard()
        return

    # ======================================
    # FACE RECOGNITION
    # ======================================

    st.info("Photo captured. Checking facial identity.")

    img = verified_frame.copy()

    show_registration = False

    if "photo_face_result" not in st.session_state:

        with st.spinner(
            "AI is recognizing your face..."
        ):

            st.session_state[
                "photo_face_result"
            ] = predict_attendance(img)

    detected, all_ids, num_faces = (
        st.session_state.photo_face_result
    )

    if num_faces == 0:

        st.warning("Face not found!")

    elif num_faces > 1:

        st.warning("Multiple faces found!")

    elif detected:

        student_id = list(detected.keys())[0]

        all_students = get_all_students()

        student = next(

            (
                s for s in all_students

                if int(s["student_id"])
                == int(student_id)
            ),

            None
        )

        if student:

            reset_verification()

            st.session_state.is_logged_in = True

            st.session_state.user_role = "student"

            st.session_state.student_data = student

            st.toast(
                f"Welcome Back, {student['name']}!"
            )

            st.rerun()

        else:

            st.error(
                "Student profile could not be found."
            )

    else:

        st.info(
            "Face not recognized! "
            "You might be a new student."
        )

        show_registration = True

    # ======================================
    # STUDENT REGISTRATION
    # ======================================

    if show_registration:

        with st.container(border=True):

            st.header("Register New Profile")

            new_name = st.text_input(

                "Enter your name",

                placeholder="Enter your full name"
            )

            st.subheader(
                "Optional: Voice Enrollment"
            )

            st.info(
                "Register your voice for voice-based attendance."
            )

            audio_data = None

            try:

                audio_data = st.audio_input(

                    "Record a short phrase: I am present.",

                    key="new_student_voice"
                )

            except Exception:

                st.error("Audio recording failed!")

            st.caption(
                "Complete registration within "
                "3 minutes of verification."
            )

            if st.button(

                "Create Account",

                type="primary",

                width="stretch"
            ):

                if not new_name.strip():

                    st.warning(
                        "Please enter your name!"
                    )

                elif (

                    time.monotonic()

                    - st.session_state.get(
                        "photo_verified_at",
                        0
                    )

                    > 180
                ):

                    reset_verification()

                    st.rerun()

                else:

                    with st.spinner(
                        "Creating profile..."
                    ):

                        encodings = get_face_embeddings(
                            img
                        )

                        if len(encodings) != 1:

                            st.error(
                                "Exactly one face is required "
                                "for registration."
                            )

                        else:

                            face_emb = (
                                encodings[0].tolist()
                            )

                            voice_emb = None

                            if audio_data:

                                voice_emb = (
                                    get_voice_embedding(
                                        audio_data.getvalue()
                                    )
                                )

                            response_data = create_student(

                                new_name.strip(),

                                face_embedding=face_emb,

                                voice_embedding=voice_emb
                            )

                            if response_data:

                                train_classifier()

                                reset_verification()

                                st.session_state.is_logged_in = True

                                st.session_state.user_role = "student"

                                st.session_state.student_data = (
                                    response_data[0]
                                )

                                st.toast(
                                    f"Profile Created! Hi {new_name}!"
                                )

                                st.rerun()

                            else:

                                st.error(
                                    "Could not create your profile."
                                )

    # ======================================
    # RESTART VERIFICATION
    # ======================================

    if st.button(

        "Restart Face Verification",

        width="stretch",

        icon=":material/refresh:"
    ):

        reset_verification()

        st.rerun()

    footer_dashboard()