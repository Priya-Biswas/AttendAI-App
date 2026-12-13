
import streamlit as st

from src.ui.base_layout import (
    style_background_dashboard,
    style_base_layout
)

from src.components.footer import footer_dashboard
from src.components.subject_card import subject_card

from src.database.db import (
    check_teacher_exists,
    create_teacher,
    teacher_login,
    get_teacher_subjects,
    get_attendance_for_teacher
)

from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_attendance_results import attendance_result_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog

from src.pipelines.face_pipeline import predict_attendance
from src.database.config import supabase

import numpy as np
import pandas as pd
import time

from datetime import datetime, timezone, timedelta


# ==========================================
# TEACHER SCREEN
# ==========================================

def teacher_screen():

    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()

    elif (
        "teacher_login_type" not in st.session_state
        or st.session_state.teacher_login_type == "login"
    ):
        teacher_screen_login()

    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


# ==========================================
# TEACHER DASHBOARD
# ==========================================

def teacher_dashboard():

    teacher_data = st.session_state.teacher_data

    st.subheader(f"Welcome, {teacher_data['name']}")

    st.space()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = "take_attendance"

    tab1, tab2, tab3 = st.columns(3)

    with tab1:

        type1 = (
            "primary"
            if st.session_state.current_teacher_tab == "take_attendance"
            else "tertiary"
        )

        if st.button(
            "Take Attendance",
            type=type1,
            width="stretch",
            icon=":material/ar_on_you:"
        ):
            st.session_state.current_teacher_tab = "take_attendance"
            st.rerun()

    with tab2:

        type2 = (
            "primary"
            if st.session_state.current_teacher_tab == "manage_subjects"
            else "tertiary"
        )

        if st.button(
            "Manage Subjects",
            type=type2,
            width="stretch",
            icon=":material/book_ribbon:"
        ):
            st.session_state.current_teacher_tab = "manage_subjects"
            st.rerun()

    with tab3:

        type3 = (
            "primary"
            if st.session_state.current_teacher_tab == "attendance_records"
            else "tertiary"
        )

        if st.button(
            "Attendance Records",
            type=type3,
            width="stretch",
            icon=":material/cards_stack:"
        ):
            st.session_state.current_teacher_tab = "attendance_records"
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()

    elif st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()

    elif st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()

    footer_dashboard()


# ==========================================
# TAKE AI ATTENDANCE
# ==========================================

def teacher_tab_take_attendance():

    teacher_id = st.session_state.teacher_data["teacher_id"]

    st.header("Take AI Attendance", anchor=False)

    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:

        st.warning(
            "You haven't created any subjects yet! "
            "Please create one to begin!"
        )

        return

    subject_options = {
        f"{s['name']} - {s['subject_code']}": s["subject_id"]
        for s in subjects
    }

    col1, col2 = st.columns(
        [3, 1],
        vertical_alignment="bottom"
    )

    with col1:

        selected_subject_label = st.selectbox(
            "Select Subject",
            options=list(subject_options.keys())
        )

    with col2:

        if st.button(
            "Add Photos",
            type="primary",
            icon=":material/photo_prints:",
            width="stretch"
        ):
            add_photos_dialog()

    selected_subject_id = subject_options[
        selected_subject_label
    ]

    st.divider()

    # DISPLAY ADDED PHOTOS

    if st.session_state.attendance_images:

        st.header("Added Photos", anchor=False)

        gallery_cols = st.columns(4)

        for idx, img in enumerate(
            st.session_state.attendance_images
        ):

            with gallery_cols[idx % 4]:

                st.image(
                    img,
                    width="stretch",
                    caption=f"Photo {idx + 1}"
                )

    has_photos = bool(
        st.session_state.attendance_images
    )

    c1, c2, c3 = st.columns(3)

    # CLEAR PHOTOS

    with c1:

        if st.button(
            "Clear all photos",
            width="stretch",
            type="tertiary",
            icon=":material/delete:",
            disabled=not has_photos
        ):

            st.session_state.attendance_images = []

            st.rerun()

    # FACE RECOGNITION

    with c2:

        if st.button(
            "Run Face Analysis",
            width="stretch",
            type="secondary",
            icon=":material/analytics:",
            disabled=not has_photos
        ):

            with st.spinner(
                "Deep scanning classroom photos..."
            ):

                all_detected_ids = {}
                all_unknown_faces = []

                for idx, img in enumerate(
                    st.session_state.attendance_images
                ):

                    img_np = np.array(
                        img.convert("RGB")
                    )

                    detected, _, _, unknown_faces = (
                        predict_attendance(
                            img_np,
                            include_unknown=True
                        )
                    )

                    # UNKNOWN FACES

                    for face in unknown_faces:

                        all_unknown_faces.append({
                            "photo": f"Photo {idx + 1}",
                            **face
                        })

                    # RECOGNIZED STUDENTS

                    if detected:

                        for sid in detected.keys():

                            student_id = int(sid)

                            all_detected_ids.setdefault(
                                student_id,
                                []
                            ).append(
                                f"Photo {idx + 1}"
                            )

                # FETCH ENROLLED STUDENTS

                enrolled_res = (
                    supabase.table("subject_students")
                    .select("*, students(*)")
                    .eq("subject_id", selected_subject_id)
                    .execute()
                )

                enrolled_students = enrolled_res.data

                if not enrolled_students:

                    st.warning(
                        "No students enrolled in this course"
                    )

                    return

                results = []
                attendance_to_log = []

                current_timestamp = datetime.now(timezone.utc).isoformat()

                for node in enrolled_students:

                    student = node["students"]

                    sources = all_detected_ids.get(
                        int(student["student_id"]),
                        []
                    )

                    is_present = len(sources) > 0

                    results.append({

                        "Name": student["name"],

                        "ID": student["student_id"],

                        "Source": (
                            ", ".join(sources)
                            if is_present
                            else "-"
                        ),

                        "Status": (
                            "✅ Present"
                            if is_present
                            else "❌ Absent"
                        )
                    })

                    attendance_to_log.append({

                        "student_id": student["student_id"],

                        "subject_id": selected_subject_id,

                        "timestamp": current_timestamp,

                        "is_present": bool(is_present)
                    })

                st.session_state["unknown_faces"] = (
                    all_unknown_faces
                )

                attendance_result_dialog(
                    pd.DataFrame(results),
                    attendance_to_log
                )

    # VOICE ATTENDANCE

    with c3:

        if st.button(
            "Use Voice Attendance",
            type="primary",
            width="stretch",
            icon=":material/mic:"
        ):

            voice_attendance_dialog(
                selected_subject_id
            )


# ==========================================
# MANAGE SUBJECTS
# ==========================================

def teacher_tab_manage_subjects():

    teacher_id = st.session_state.teacher_data[
        "teacher_id"
    ]

    col1, col2 = st.columns(2)

    with col1:

        st.header(
            "Manage Subjects",
            width="stretch",
            anchor=False
        )

    with col2:

        if st.button(
            "Create New Subject",
            width="stretch"
        ):

            create_subject_dialog(teacher_id)

    subjects = get_teacher_subjects(teacher_id)

    if subjects:

        for sub in subjects:

            stats = [

                ("🫂", "Students", sub["total_students"]),

                ("🕰️", "Classes", sub["total_classes"])

            ]

            def share_btn(
                subject_name=sub["name"],
                subject_code=sub["subject_code"]
            ):

                if st.button(
                    f"Share Code: {subject_name}",
                    key=f"share_{subject_code}",
                    icon=":material/share:"
                ):

                    share_subject_dialog(
                        subject_name,
                        subject_code
                    )

                st.space()

            subject_card(

                name=sub["name"],

                code=sub["subject_code"],

                section=sub["section"],

                stats=stats,

                footer_callback=share_btn
            )

    else:

        st.info(
            "NO SUBJECTS FOUND. CREATE ONE ABOVE"
        )


# ==========================================
# ATTENDANCE RECORDS
# ==========================================

def teacher_tab_attendance_records():

    st.header(
        "Attendance Records",
        anchor=False
    )

    teacher_id = st.session_state.teacher_data[
        "teacher_id"
    ]

    records = get_attendance_for_teacher(
        teacher_id
    )

    if not records:
        return

    data = []

    for r in records:

        ts = r.get("timestamp")

        data.append({

            "ts_group": (
                ts.split(".")[0]
                if ts
                else None
            ),

           "Time": (
                datetime.fromisoformat(ts)
                .astimezone(timezone(timedelta(hours=5, minutes=30)))
                .strftime("%Y-%m-%d %I:%M %p")
                if ts
                else "N/A"
            ),

            "Subject": r["subjects"]["name"],

            "Subject Code": r["subjects"]["subject_code"],

            "is_present": bool(
                r.get("is_present", False)
            )
        })

    df = pd.DataFrame(data)

    summary = (

        df.groupby([
            "ts_group",
            "Time",
            "Subject",
            "Subject Code"
        ])

        .agg(

            Present_Count=("is_present", "sum"),

            Total_Count=("is_present", "count")

        )

        .reset_index()
    )

    summary["Attendance Stats"] = (

        "✅ "

        + summary["Present_Count"].astype(str)

        + " /"

        + summary["Total_Count"].astype(str)

        + " Students"
    )

    display_df = (

        summary.sort_values(
            by="ts_group",
            ascending=False
        )

        [[
            "Time",
            "Subject",
            "Subject Code",
            "Attendance Stats"
        ]]
    )

    table_html = display_df.to_html(
        index=False,
        escape=True
    )

    st.markdown(

        f'<div class="attendance-table">'
        f'{table_html}'
        f'</div>',

        unsafe_allow_html=True
    )


# ==========================================
# TEACHER LOGIN AUTHENTICATION
# ==========================================

def login_teacher(username, password):

    if not username or not password:
        return False

    teacher = teacher_login(
        username,
        password
    )

    if teacher:

        st.session_state.user_role = "teacher"

        st.session_state.teacher_data = teacher

        st.session_state.is_logged_in = True

        return True

    return False


# ==========================================
# TEACHER LOGIN PAGE
# ==========================================

def teacher_screen_login():

    st.header(
        "Teacher Login",
        text_alignment="center",
        anchor=False
    )

    st.html("""
        <p style="
            text-align:center;
            color:var(--theme-text);
            opacity:0.75;
            font-size:15px;
            margin-bottom:16px;
        ">
            Sign in to manage your classes and attendance.
        </p>
    """)

    teacher_username = st.text_input(
        "Username",
        placeholder="Enter your username"
    )

    teacher_pass = st.text_input(
        "Password",
        type="password",
        placeholder="Enter your password"
    )

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:

        if st.button(
            "Login",
            icon=":material/passkey:",
            shortcut="control+enter",
            width="stretch"
        ):

            if login_teacher(
                teacher_username,
                teacher_pass
            ):

                st.toast(
                    "Welcome back!",
                    icon="👋"
                )

                time.sleep(1)

                st.rerun()

            else:

                st.error(
                    "Invalid username and password combo"
                )

    with btnc2:

        if st.button(
            "Register Instead",
            type="primary",
            icon=":material/passkey:",
            width="stretch"
        ):

            st.session_state.teacher_login_type = (
                "register"
            )

            st.rerun()

    footer_dashboard()


# ==========================================
# TEACHER REGISTRATION AUTHENTICATION
# ==========================================

def register_teacher(
    teacher_username,
    teacher_name,
    teacher_pass,
    teacher_pass_confirm
):

    if (
        not teacher_username
        or not teacher_name
        or not teacher_pass
    ):

        return False, "All fields are required!"

    if check_teacher_exists(teacher_username):

        return False, "Username already taken"

    if teacher_pass != teacher_pass_confirm:

        return False, "Passwords do not match"

    try:

        create_teacher(
            teacher_username,
            teacher_pass,
            teacher_name
        )

        return True, "Successfully created! Login now."

    except Exception:

        return False, "Unexpected error!"


# ==========================================
# TEACHER REGISTRATION PAGE
# ==========================================

def teacher_screen_register():

    st.header(
        "Teacher Registration",
        text_alignment="center",
        anchor=False
    )

    st.html("""
        <p style="
            text-align:center;
            color:var(--theme-text);
            opacity:0.75;
            font-size:15px;
            margin-bottom:16px;
        ">
            Create your account to manage classes and attendance.
        </p>
    """)

    teacher_username = st.text_input(
        "Username",
        placeholder="Enter your username"
    )

    teacher_name = st.text_input(
        "Full Name",
        placeholder="Enter your full name"
    )

    teacher_pass = st.text_input(
        "Password",
        type="password",
        placeholder="Create your password"
    )

    teacher_pass_confirm = st.text_input(
        "Confirm Password",
        type="password",
        placeholder="Confirm your password"
    )

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:

        if st.button(
            "Create Account",
            type="primary",
            icon=":material/passkey:",
            shortcut="control+enter",
            width="stretch"
        ):

            success, message = register_teacher(

                teacher_username,

                teacher_name,

                teacher_pass,

                teacher_pass_confirm
            )

            if success:

                st.success(message)

                time.sleep(2)

                st.session_state.teacher_login_type = (
                    "login"
                )

                st.rerun()

            else:

                st.error(message)

    with btnc2:

        if st.button(
            "Sign In Instead",
            type="secondary",
            icon=":material/passkey:",
            width="stretch"
        ):

            st.session_state.teacher_login_type = "login"

            st.rerun()

    footer_dashboard()
