import dlib
import numpy as np
import face_recognition_models
import streamlit as st

from src.database.db import get_all_students


@st.cache_resource
def load_dlib_models():

    detector = dlib.get_frontal_face_detector()

    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec


def get_face_embeddings(image_np):

    detector, sp, facerec = load_dlib_models()

    image_np = np.ascontiguousarray(
        image_np, dtype=np.uint8
    )

    faces = detector(image_np, 1)

    # Retry with additional upsampling
    if len(faces) == 0:
        faces = detector(image_np, 2)

    print("Total faces detected:", len(faces))

    encodings = []

    for face in faces:

        shape = sp(image_np, face)

        face_descriptor = facerec.compute_face_descriptor(
            image_np, shape, 1
        )

        encodings.append(np.array(face_descriptor))

    return encodings


@st.cache_resource(show_spinner=False)
def get_trained_model():

    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:

        embedding = student.get("face_embedding")

        if embedding:

            X.append(np.array(embedding))

            y.append(int(student["student_id"]))

    if len(X) == 0:
        return None

    print("Registered face IDs:", y)

    return {
        "clf": None,
        "X": X,
        "y": y
    }


def train_classifier():

    get_trained_model.clear()

    model_data = get_trained_model()

    return bool(model_data)


def predict_attendance(
    class_image_np,
    include_unknown=False
):

    encodings = get_face_embeddings(class_image_np)

    detected_student = {}

    unknown_faces = []

    model_data = get_trained_model()

    if not model_data:

        for i in range(len(encodings)):

            unknown_faces.append({
                "face_number": i + 1
            })

        if include_unknown:

            return (
                detected_student,
                [],
                len(encodings),
                unknown_faces
            )

        return detected_student, [], len(encodings)

    X_train = np.array(model_data["X"])

    y_train = model_data["y"]

    all_students = sorted(list(set(y_train)))

    resemblance_threshold = 0.6

    for face_index, encoding in enumerate(encodings):

        # Compare against every registered face
        distances = np.linalg.norm(
            X_train - encoding,
            axis=1
        )

        best_index = int(np.argmin(distances))

        best_match_score = float(
            distances[best_index]
        )

        predicted_id = int(y_train[best_index])

        print(
            "Face:", face_index + 1,
            "Matched ID:", predicted_id,
            "Distance:", best_match_score
        )

        if best_match_score <= resemblance_threshold:

            detected_student[predicted_id] = True

        else:

            unknown_faces.append({
                "face_number": face_index + 1,
                "distance": best_match_score
            })

    if include_unknown:

        return (
            detected_student,
            all_students,
            len(encodings),
            unknown_faces
        )

    return (
        detected_student,
        all_students,
        len(encodings)
    )