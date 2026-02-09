import cv2
import os
from deepface import DeepFace

# Load Haar cascade from local folder
cascade_path = os.path.join("models", "haarcascade_frontalface_default.xml")
face_cascade = cv2.CascadeClassifier(cascade_path)


def detect_emotion(frame):
    """
    Detects the emotion on the face by cropping the face first.
    Returns dominant emotion string or None.
    """

    # Convert to grayscale for face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, 1.2, 5)

    # If at least one face is found, crop it
    if len(faces) > 0:
        (x, y, w, h) = faces[0]  # take the first detected face
        cropped_face = frame[y:y+h, x:x+w]

        try:
            result = DeepFace.analyze(
                cropped_face,
                actions=["emotion"],
                enforce_detection=False
            )
            if isinstance(result, list):
                result = result[0]
            return result.get("dominant_emotion", None)
        except:
            pass

    # Fallback: try whole frame if face not detected
    try:
        result = DeepFace.analyze(
            frame,
            actions=["emotion"],
            enforce_detection=False
        )
        if isinstance(result, list):
            result = result[0]
        return result.get("dominant_emotion", None)
    except:
        return None