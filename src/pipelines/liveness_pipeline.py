import dlib
import numpy as np
import face_recognition_models
import random
import time
import av
import threading

from functools import lru_cache
from streamlit_webrtc import VideoProcessorBase


# ==========================================
# SETTINGS
# ==========================================

PROCESSING_INTERVAL = 0.25
IDENTITY_CHECK_INTERVAL = 2.0
IDENTITY_THRESHOLD = 0.45
MAX_FRAME_AGE = 3.5
CHALLENGE_TIMEOUT = 45


# ==========================================
# LOAD MODELS
# ==========================================

@lru_cache(maxsize=1)
def load_liveness_models():

    detector = dlib.get_frontal_face_detector()

    predictor = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    recognizer = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, predictor, recognizer


# ==========================================
# EYE ASPECT RATIO
# ==========================================

def eye_aspect_ratio(eye):

    a = np.linalg.norm(eye[1] - eye[5])
    b = np.linalg.norm(eye[2] - eye[4])
    c = np.linalg.norm(eye[0] - eye[3])

    if c == 0:
        return 0.0

    return (a + b) / (2.0 * c)


# ==========================================
# FACE ANALYSIS
# ==========================================

def analyze_liveness(
    image_rgb,
    include_embedding=False
):

    detector, predictor, recognizer = (
        load_liveness_models()
    )

    image_rgb = np.ascontiguousarray(
        image_rgb,
        dtype=np.uint8
    )

    # Lightweight detection for routine checks.
    # Full resolution for identity verification.

    if include_embedding:

        faces = detector(image_rgb, 0)

    else:

        small_image = np.ascontiguousarray(
            image_rgb[::2, ::2]
        )

        small_faces = detector(small_image, 0)

        faces = [
            dlib.rectangle(
                face.left() * 2,
                face.top() * 2,
                face.right() * 2,
                face.bottom() * 2
            )
            for face in small_faces
        ]

    result = {
        "face_count": len(faces),
        "ear": None,
        "head_position": None,
        "embedding": None
    }

    if len(faces) != 1:
        return result

    landmarks = predictor(
        image_rgb,
        faces[0]
    )

    points = np.array([
        (
            landmarks.part(i).x,
            landmarks.part(i).y
        )
        for i in range(68)
    ])

    left_ear = eye_aspect_ratio(
        points[36:42]
    )

    right_ear = eye_aspect_ratio(
        points[42:48]
    )

    ear = (left_ear + right_ear) / 2.0

    nose = points[30]
    left_face = points[0]
    right_face = points[16]

    face_width = (
        right_face[0] - left_face[0]
    )

    head_position = None

    if face_width > 0:

        head_position = (
            nose[0] - left_face[0]
        ) / face_width

    result["ear"] = float(ear)

    result["head_position"] = (
        float(head_position)
        if head_position is not None
        else None
    )

    if include_embedding:

        descriptor = (
            recognizer.compute_face_descriptor(
                image_rgb,
                landmarks,
                0
            )
        )

        result["embedding"] = np.array(
            descriptor,
            dtype=np.float32
        )

    return result


# ==========================================
# COMPARE IDENTITIES
# ==========================================

def same_identity(first, second):

    if first is None or second is None:
        return False

    distance = np.linalg.norm(
        first - second
    )

    return bool(
        np.isfinite(distance)
        and distance <= IDENTITY_THRESHOLD
    )


# ==========================================
# RANDOM LIVENESS CHALLENGE
# ==========================================

class LivenessChallenge:

    def __init__(self):

        self.challenge = random.choice([
            "blink",
            "turn_head"
        ])

        self.verified = False
        self.started_at = time.monotonic()

        self.baseline_ear = None
        self.baseline_head = None

        self.eyes_closed = False
        self.head_turned = False

        self.timeout = CHALLENGE_TIMEOUT

    def get_instruction(self):

        if self.challenge == "blink":

            return (
                "Look straight and blink "
                "your eyes."
            )

        return (
            "Look straight, turn your head, "
            "then return."
        )

    def update(self, result):

        if (
            time.monotonic() - self.started_at
            > self.timeout
        ):

            self.verified = False

            return (
                "Verification expired. "
                "Click Retry Verification."
            )

        if result["face_count"] != 1:

            self.verified = False

            self.baseline_ear = None
            self.baseline_head = None

            self.eyes_closed = False
            self.head_turned = False

            return (
                "Keep exactly one face "
                "inside the camera."
            )

        ear = result["ear"]
        head = result["head_position"]

        if ear is None or head is None:

            return "Position your face clearly."

        # Establish initial face position

        if self.baseline_ear is None:

            if (
                ear < 0.20
                or not 0.40 < head < 0.60
            ):

                return (
                    "Look straight with "
                    "your eyes open."
                )

            self.baseline_ear = ear
            self.baseline_head = head

            return self.get_instruction()

        # Blink challenge

        if self.challenge == "blink":

            if ear < self.baseline_ear * 0.65:

                self.eyes_closed = True

                return "Now open your eyes."

            if (
                self.eyes_closed
                and ear > self.baseline_ear * 0.85
            ):

                self.verified = True

        # Head movement challenge

        elif self.challenge == "turn_head":

            movement = abs(
                head - self.baseline_head
            )

            if movement > 0.12:

                self.head_turned = True

                return "Now look straight again."

            if (
                self.head_turned
                and movement < 0.05
            ):

                self.verified = True

        if self.verified:

            return "Verification successful!"

        return self.get_instruction()


# ==========================================
# CACHED CIRCULAR MASK
# ==========================================

@lru_cache(maxsize=8)
def create_camera_mask(size):

    yy, xx = np.ogrid[:size, :size]

    center = (size - 1) / 2
    radius = size * 0.46

    distance_squared = (
        (xx - center) ** 2
        + (yy - center) ** 2
    )

    outside = (
        distance_squared > radius ** 2
    )

    ring = (
        (distance_squared >= (radius - 3) ** 2)
        & (distance_squared <= radius ** 2)
    )

    return outside, ring


# ==========================================
# CIRCULAR CAMERA PREVIEW
# ==========================================

def circular_camera_preview(
    image_rgb,
    verified=False,
    theme="light"
):

    height, width = image_rgb.shape[:2]

    size = min(height, width)

    x = (width - size) // 2
    y = (height - size) // 2

    preview = image_rgb[
        y:y + size,
        x:x + size
    ].copy()

    outside, ring = create_camera_mask(size)

    # Theme-based background

    if theme == "dark":

        preview[outside] = [18, 28, 45]

    else:

        preview[outside] = [230, 240, 249]

    # Verification border

    if verified:

        preview[ring] = [46, 160, 110]

    else:

        preview[ring] = [36, 135, 138]

    return np.ascontiguousarray(preview)


# ==========================================
# LIVE CAMERA PROCESSOR
# ==========================================

class LivenessVideoProcessor(VideoProcessorBase):

    def __init__(self, theme="light"):

        self.theme = theme

        self.challenge = LivenessChallenge()

        self.condition = threading.Condition()

        self.status = (
            self.challenge.get_instruction()
        )

        self.verified = False
        self.verified_frame = None

        self.reference_embedding = None
        self.verified_embedding = None

        self.last_processed = 0.0
        self.last_identity_check = 0.0
        self.last_verified_at = 0.0

        self.processing_interval = (
            PROCESSING_INTERVAL
        )

        self.confirm_requested = False
        self.confirm_after = 0.0
        self.confirm_frame = None
        self.confirm_received_at = 0.0

        self.generation = 0
        self.closed = False

    # ======================================
    # RESET VERIFICATION
    # ======================================

    def reset_verification(self, message):

        self.challenge = LivenessChallenge()

        self.verified = False
        self.verified_frame = None

        self.reference_embedding = None
        self.verified_embedding = None

        self.last_identity_check = 0.0
        self.last_verified_at = 0.0

        self.confirm_requested = False
        self.confirm_frame = None
        self.confirm_received_at = 0.0

        self.generation += 1

        self.status = message

        self.condition.notify_all()

    # ======================================
    # PROCESS CAMERA FRAME
    # ======================================

    def recv(self, frame):

        received_at = time.monotonic()

        image_rgb = np.ascontiguousarray(
            frame.to_ndarray(format="rgb24")
        )

        # Decide whether analysis is needed.
        # Do not hold the lock during AI inference.

        with self.condition:

            should_process = (
                not self.closed
                and (
                    received_at - self.last_processed
                    >= self.processing_interval
                    or self.confirm_requested
                )
            )

            if should_process:

                self.last_processed = received_at

                generation = self.generation

                fresh_confirmation = (
                    self.confirm_requested
                    and received_at >= self.confirm_after
                )

                need_embedding = (
                    self.reference_embedding is None
                    or fresh_confirmation
                    or received_at
                    - self.last_identity_check
                    >= IDENTITY_CHECK_INTERVAL
                )

        if should_process:

            try:

                result = analyze_liveness(
                    image_rgb,
                    include_embedding=need_embedding
                )

                with self.condition:

                    if (
                        generation == self.generation
                        and not self.closed
                    ):

                        self.process_result(
                            result,
                            image_rgb,
                            received_at,
                            fresh_confirmation
                        )

            except Exception:

                with self.condition:

                    if generation == self.generation:

                        self.reset_verification(
                            "Face analysis failed. "
                            "Please try again."
                        )

        with self.condition:

            verified = self.verified

        preview = circular_camera_preview(
            image_rgb,
            verified=verified,
            theme=self.theme
        )

        output = av.VideoFrame.from_ndarray(
            preview,
            format="rgb24"
        )

        output.pts = frame.pts

        if frame.time_base is not None:

            output.time_base = frame.time_base

        return output

    # ======================================
    # DROP QUEUED OLD FRAMES
    # ======================================

    async def recv_queued(self, frames):

        if not frames:
            return []

        return [self.recv(frames[-1])]

    # ======================================
    # PROCESS ANALYSIS RESULT
    # ======================================

    def process_result(
        self,
        result,
        image_rgb,
        received_at,
        fresh_confirmation
    ):

        now = time.monotonic()

        if now - received_at > MAX_FRAME_AGE:

            self.reset_verification(
                "Camera frame expired. "
                "Please verify again."
            )

            return

        if (
            now - self.challenge.started_at
            > CHALLENGE_TIMEOUT
        ):

            self.verified = False
            self.verified_frame = None

            self.confirm_requested = False
            self.confirm_frame = None

            self.status = (
                "Verification expired. "
                "Click Retry Verification."
            )

            self.condition.notify_all()

            return

        # No face detected

        if result["face_count"] == 0:

            self.reset_verification(
                "Face not detected. "
                "Please complete a new challenge."
            )

            return

        # Multiple faces detected

        if result["face_count"] > 1:

            self.reset_verification(
                "Multiple faces detected. "
                "Keep exactly one face "
                "inside the camera."
            )

            return

        if (
            result["ear"] is None
            or result["head_position"] is None
        ):

            self.reset_verification(
                "Position your face clearly."
            )

            return

        embedding = result["embedding"]

        # Establish reference identity

        if self.reference_embedding is None:

            if (
                result["ear"] < 0.20
                or not 0.40
                < result["head_position"]
                < 0.60
            ):

                self.status = (
                    "Look straight with "
                    "your eyes open."
                )

                return

            if embedding is None:
                return

            self.reference_embedding = (
                embedding.copy()
            )

            self.last_identity_check = received_at

        # Periodic identity monitoring

        elif embedding is not None:

            reference = (
                self.verified_embedding
                if self.verified
                else self.reference_embedding
            )

            if not same_identity(
                reference,
                embedding
            ):

                self.reset_verification(
                    "Different face detected! "
                    "Please complete a new "
                    "liveness challenge."
                )

                return

            self.last_identity_check = received_at

        # Continue monitoring after verification

        if self.verified:

            if embedding is not None:

                self.verified_frame = (
                    image_rgb.copy()
                )

                self.last_verified_at = received_at

            self.status = (
                "Liveness verification successful! "
                "Keep your face inside the camera."
            )

            if (
                fresh_confirmation
                and self.confirm_requested
                and embedding is not None
                and received_at >= self.confirm_after
            ):

                self.confirm_frame = (
                    image_rgb.copy()
                )

                self.confirm_received_at = received_at

                self.confirm_requested = False

                self.condition.notify_all()

            return

        # Run liveness challenge

        self.status = self.challenge.update(
            result
        )

        if self.challenge.verified:

            # Require an identity check before
            # accepting the completed challenge.

            if embedding is None:

                self.last_identity_check = 0.0

                self.status = (
                    "Checking facial identity..."
                )

                return

            if not same_identity(
                self.reference_embedding,
                embedding
            ):

                self.reset_verification(
                    "Identity changed. "
                    "Please verify again."
                )

                return

            self.verified = True

            self.verified_embedding = (
                embedding.copy()
            )

            self.verified_frame = (
                image_rgb.copy()
            )

            self.last_verified_at = received_at

            self.last_identity_check = received_at

            self.status = (
                "Liveness verification successful! "
                "Keep your face inside the camera."
            )

    # ======================================
    # RETURN VERIFICATION STATUS
    # ======================================

    def get_result(self):

        with self.condition:

            if (
                self.verified
                and time.monotonic()
                - self.last_verified_at
                > MAX_FRAME_AGE
            ):

                self.reset_verification(
                    "Live verification lost. "
                    "Please verify again."
                )

            return (
                self.status,
                self.verified,
                self.verified_frame.copy()
                if self.verified_frame is not None
                else None
            )

    # ======================================
    # FINAL IDENTITY CHECK
    # ======================================

    def confirm_verified_frame(
        self,
        timeout=5.0
    ):

        requested_at = time.monotonic()

        with self.condition:

            if not self.verified or self.closed:

                return None

            if (
                requested_at - self.last_verified_at
                > MAX_FRAME_AGE
            ):

                self.reset_verification(
                    "Verification is no longer fresh."
                )

                return None

            generation = self.generation

            self.confirm_frame = None
            self.confirm_after = requested_at
            self.confirm_requested = True

            deadline = requested_at + timeout

            while self.confirm_requested:

                remaining = (
                    deadline - time.monotonic()
                )

                if remaining <= 0:

                    self.reset_verification(
                        "Final identity check timed out. "
                        "Please verify again."
                    )

                    return None

                self.condition.wait(
                    timeout=remaining
                )

            if (
                not self.verified
                or self.closed
                or self.generation != generation
                or self.confirm_frame is None
                or self.confirm_received_at
                < requested_at
                or time.monotonic()
                - self.confirm_received_at
                > MAX_FRAME_AGE
                or time.monotonic() > deadline
            ):

                return None

            confirmed_frame = (
                self.confirm_frame.copy()
            )

            self.reset_verification(
                "Verification used."
            )

            return confirmed_frame

    # ======================================
    # CAMERA STOPPED
    # ======================================

    def on_ended(self):

        with self.condition:

            self.closed = True

            self.reset_verification(
                "Camera stopped."
            )