import streamlit as st
import numpy as np
import time
from twilio.rest import Client

@st.cache_data(ttl=3000)
def get_ice_servers():
    client = Client(
        st.secrets["TWILIO_ACCOUNT_SID"],
        st.secrets["TWILIO_AUTH_TOKEN"]
    )
    return client.tokens.create(ttl=3600).ice_servers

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

from streamlit_webrtc import (
    webrtc_streamer,
    WebRtcMode
)

from src.pipelines.liveness_pipeline import (
    LivenessVideoProcessor
)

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
# CAMERA OFF PLACEHOLDER
# ==========================================

def render_camera_placeholder():

    st.html("""
        <div style="
            width:100%;
            max-width:280px;
            aspect-ratio:1 / 1;
            box-sizing:border-box;
            margin:20px auto;
            border:2px dashed #24878A;
            border-radius:50%;
            background:var(--theme-card);
            color:var(--theme-text);
            display:flex;
            flex-direction:column;
            align-items:center;
            justify-content:center;
            gap:12px;
        ">

            <svg
                width="48"
                height="48"
                viewBox="0 0 24 24"
                fill="none"
                stroke="#24878A"
                stroke-width="1.5"
                stroke-linecap="round"
                stroke-linejoin="round"
            >

                <rect
                    x="2"
                    y="5"
                    width="14"
                    height="14"
                    rx="3"
                />

                <path d="M16 10 L22 6 V18 L16 14"/>

            </svg>

            <span style="
                font-size:16px;
                font-weight:600;
            ">
                Camera is off
            </span>

            <span style="
                font-size:12px;
                opacity:0.65;
            ">
                Ready for verification
            </span>

        </div>
    """)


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
        text_alignment="center"
    )

    st.html("""
        <p style="
            text-align:center;
            color:var(--theme-text);
            opacity:0.75;
            font-size:15px;
            margin-bottom:16px;
        ">
            Verify your identity using facial recognition
            and live presence detection.
        </p>
    """)

    # ======================================
    # SESSION STATE
    # ======================================

    if "liveness_attempt" not in st.session_state:

        st.session_state.liveness_attempt = 0

    if "camera_active" not in st.session_state:

        st.session_state.camera_active = False

    current_theme = st.session_state.get(
        "theme",
        "light"
    )

    def reset_verification():

        for key in [
            "liveness_verified_frame",
            "liveness_verified_photo",
            "liveness_verified_at",
            "liveness_face_result"
        ]:

            st.session_state.pop(key, None)

        st.session_state.liveness_attempt += 1
        st.session_state.camera_active = False

    # ======================================
    # THEME CHANGE HANDLING
    # ======================================

    previous_theme = st.session_state.get(
        "liveness_camera_theme"
    )

    if (
        previous_theme is not None
        and previous_theme != current_theme
        and st.session_state.camera_active
    ):

        reset_verification()

    st.session_state.liveness_camera_theme = (
        current_theme
    )

    # ======================================
    # VERIFICATION EXPIRY
    # ======================================

    verified_at = st.session_state.get(
        "liveness_verified_at"
    )

    if verified_at is not None:

        if time.monotonic() - verified_at > 180:

            reset_verification()

            st.warning(
                "Verification expired. Please verify again."
            )

    verified_frame = st.session_state.get(
        "liveness_verified_frame"
    )

    # ======================================
    # LIVE FACE VERIFICATION
    # ======================================

    if verified_frame is None:

        st.subheader("Live Face Verification")

        status_container = st.container()

        left, center, right = st.columns(
            [1, 5, 1]
        )

        # ==================================
        # CAMERA OFF SCREEN
        # ==================================

        if not st.session_state.camera_active:

            with status_container:

                st.info(
                    "Start your camera to begin verification."
                )

            with center:

                render_camera_placeholder()

                if st.button(
                    "Start Camera",
                    type="primary",
                    width="stretch",
                    icon=":material/videocam:",
                    key="start_liveness_camera"
                ):

                    st.session_state.liveness_attempt += 1
                    st.session_state.camera_active = True

                    st.rerun()

            footer_dashboard()
            return

        # ==================================
        # ACTIVE LIVE CAMERA
        # ==================================

        with center:

            ctx = webrtc_streamer(

                key=(
                    f"student_liveness_"
                    f"{st.session_state.liveness_attempt}_"
                    f"{current_theme}"
                ),

                mode=WebRtcMode.SENDRECV,
                    rtc_configuration={
                        "iceServers": get_ice_servers()
                    },
                

                video_processor_factory=lambda: (
                    LivenessVideoProcessor(
                        theme=current_theme
                    )
                ),

                media_stream_constraints={

                    "video": {

                        "width": {
                            "ideal": 480
                        },

                        "height": {
                            "ideal": 360
                        },

                        "frameRate": {
                            "ideal": 15,
                            "max": 15
                        }
                    },

                    "audio": False
                },

                video_html_attrs={

                    "autoPlay": True,
                    "controls": False,
                    "muted": True,

                    "style": {

                        "width": "100%",
                        "maxWidth": "340px",
                        "height": "auto",
                        "aspectRatio": "1 / 1",
                        "objectFit": "contain",
                        "margin": "0 auto",
                        "display": "block",
                        "borderRadius": "50%",
                        "backgroundColor": "transparent"
                    }
                },

                media_toggle_controls=False,

                async_processing=True,
            )

            # ==================================
            # AUTOMATIC CAMERA THEME AND STYLING
            # ==================================

            st.components.v1.html(
                """
                <script>

                const cameraObservers = new Map();

                function updateCameraTheme() {

                    try {

                        const parentDoc = window.parent.document;

                        const app = parentDoc.querySelector(
                            ".stApp"
                        );

                        if (!app) return;

                        const theme = window.parent.getComputedStyle(
                            app
                        );

                        const bg = theme.getPropertyValue(
                            "--theme-background"
                        ).trim() || theme.backgroundColor;

                        const text = theme.getPropertyValue(
                            "--theme-text"
                        ).trim() || theme.color;

                        const panel = theme.getPropertyValue(
                            "--theme-card"
                        ).trim() || bg;

                        const frames = Array.from(
                            parentDoc.querySelectorAll(
                                'iframe[title="streamlit_webrtc.component.webrtc_streamer"]'
                            )
                        );

                        const active = new Set();

                        frames.forEach(frame => {

                            try {

                                const doc = frame.contentDocument;

                                if (
                                    !doc ||
                                    !doc.head ||
                                    !doc.body
                                ) return;

                                active.add(doc);

                                let style = doc.getElementById(
                                    "attendai-camera-theme"
                                );

                                if (!style) {

                                    style = doc.createElement(
                                        "style"
                                    );

                                    style.id = "attendai-camera-theme";

                                    doc.head.appendChild(style);
                                }

                                const css = `

                                    html, body, #root {

                                        background-color: ${bg} !important;
                                        color: ${text} !important;

                                    }

                                    :root {

                                        --background-color: ${bg};
                                        --text-color: ${text};
                                        --primary-color: #24878A;
                                        --secondary-background-color: ${panel};

                                    }

                                    .MuiPaper-root.MuiPaper-elevation0 {

                                        background-color: ${panel} !important;
                                        background-image: none !important;
                                        border-radius: 12px !important;
                                        color: #24878A !important;
                                        box-shadow: none !important;

                                    }

                                    .MuiPaper-root svg,
                                    .attendai-camera-controls svg {

                                        color: #24878A !important;

                                    }

                                    

                                        button.attendai-camera-button {
                                            background-color: #24878A !important;
                                            color: white !important;
                                            border: 1px solid #24878A !important;
                                            border-radius: 10px !important;
                                            min-width: 110px !important;
                                            padding: 8px 20px !important;
                                            box-shadow: none !important;
                                        }

                                        button.attendai-camera-button:focus {
                                            outline: none !important;
                                            box-shadow: none !important;
                                        }

                                        button.attendai-camera-button:focus-visible {
                                            outline: 2px solid #24878A !important;
                                            outline-offset: 3px !important;
                                        }
                                    

                                    .attendai-camera-controls {

                                        display: flex !important;
                                        justify-content: center !important;
                                        align-items: center !important;
                                        width: 100% !important;
                                        flex: 1 !important;
                                        gap: 10px !important;

                                    }

                                    button.attendai-hidden-device {

                                        display: none !important;

                                    }

                                `;

                                if (style.textContent !== css) {

                                    style.textContent = css;

                                }

                                function styleButtons() {

                                    doc.querySelectorAll(
                                        "button"
                                    ).forEach(button => {

                                        const label = button.textContent
                                            .trim()
                                            .toUpperCase();

                                        button.classList.toggle(
                                            "attendai-hidden-device",
                                            label === "SELECT DEVICE" || label === "STOP"
                                        );

                                        button.classList.toggle(
                                            "attendai-camera-button",
                                            label === "START" ||
                                            label === "STOP"
                                        );

                                        if (
                                            (
                                                label === "START" ||
                                                label === "STOP"
                                            )
                                            && button.parentElement
                                        ) {

                                            button.parentElement.classList.add(
                                                "attendai-camera-controls"
                                            );

                                        }

                                    });

                                }

                                styleButtons();

                                if (!cameraObservers.has(doc)) {

                                    const observer = new MutationObserver(
                                        styleButtons
                                    );

                                    observer.observe(doc.body, {

                                        childList: true,
                                        subtree: true,
                                        characterData: true

                                    });

                                    cameraObservers.set(
                                        doc,
                                        observer
                                    );

                                }

                            } catch (error) {

                                console.warn(
                                    "Camera styling:",
                                    error
                                );

                            }

                        });

                        cameraObservers.forEach(
                            (observer, doc) => {

                                if (!active.has(doc)) {

                                    observer.disconnect();

                                    cameraObservers.delete(doc);

                                }

                            }
                        );

                    } catch (error) {

                        console.warn(
                            "Camera theme:",
                            error
                        );

                    }

                }

                updateCameraTheme();

                const timer = setInterval(
                    updateCameraTheme,
                    50
                );

                window.addEventListener(
                    "pagehide",
                    () => {

                        clearInterval(timer);

                        cameraObservers.forEach(
                            observer => observer.disconnect()
                        );

                        cameraObservers.clear();

                    }
                );

                </script>
                """,
                height=0,
                scrolling=False
            )

        # ==================================
        # LIVE CHALLENGE INSTRUCTIONS
        # ==================================

        @st.fragment(run_every=0.5)
        def show_liveness_status():

            processor = ctx.video_processor

            if (
                processor is None
                or not ctx.state.playing
            ):

                st.info(
                    "Click START to begin live verification."
                )

                return

            status, verified, frame = (
                processor.get_result()
            )

            expired = (

                time.monotonic()
                - processor.challenge.started_at
                > processor.challenge.timeout

            )

            if expired:

                st.warning(
                    "Verification expired. "
                    "Click Retry Verification."
                )

                return

            if verified and frame is not None:

                st.success(
                    "Liveness verification successful!"
                )

                if st.button(

                    "Continue to Face Recognition",

                    type="primary",

                    width="stretch",

                    key="continue_face_recognition"
                ):

                    if (

                        not ctx.state.playing

                        or time.monotonic()
                        - processor.challenge.started_at
                        > processor.challenge.timeout

                    ):

                        reset_verification()

                        st.rerun()

                    # ==================================
                    # FRESH FRAME IDENTITY CONFIRMATION
                    # ==================================

                    fresh_frame = (
                        processor.confirm_verified_frame()
                    )

                    if (
                        fresh_frame is None
                        or not ctx.state.playing
                    ):

                        reset_verification()

                        st.rerun()

                    st.session_state[
                        "liveness_verified_frame"
                    ] = fresh_frame.copy()

                    st.session_state[
                        "liveness_verified_at"
                    ] = time.monotonic()

                    st.session_state.camera_active = False

                    st.rerun()

            else:

                st.info(status)

        with status_container:

            show_liveness_status()

        with center:

            if st.button(
                "Stop Camera",
                type="primary",
                width="stretch",
                key="manual_stop_camera"
            ):

                reset_verification()
                st.rerun()

        # ==================================
        # RETRY VERIFICATION
        # ==================================

        if st.button(

            "Retry Verification",

            width="stretch",

            icon=":material/refresh:",

            key="retry_liveness_verification"
        ):

            reset_verification()

            st.session_state.camera_active = True

            st.rerun()

        footer_dashboard()
        return

    # ======================================
    # FACE RECOGNITION
    # ======================================

    st.success("Live presence verified.")

    img = verified_frame.copy()

    show_registration = False

    if "liveness_face_result" not in st.session_state:

        with st.spinner(
            "AI is recognizing your face..."
        ):

            st.session_state[
                "liveness_face_result"
            ] = predict_attendance(img)

    detected, all_ids, num_faces = (
        st.session_state.liveness_face_result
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
                        "liveness_verified_at",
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