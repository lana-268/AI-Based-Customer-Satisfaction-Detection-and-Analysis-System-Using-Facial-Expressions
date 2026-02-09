# src/main.py

import cv2
import time
from analyzer import detect_emotion
from config import CAMERA_INDEX, EMOTION_TO_SATISFACTION, ANALYZE_EVERY_N_FRAMES
from storage import init_storage, save_record


DISPLAY_DURATION = 1.0  # seconds text stays visible


def main():
    init_storage()

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    frame_count = 0

    current_text = None
    text_start_time = 0

    print("Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # Analyze only every N frames
        if frame_count % ANALYZE_EVERY_N_FRAMES == 0:
            emotion = detect_emotion(frame)

            if emotion:
                satisfaction = EMOTION_TO_SATISFACTION.get(emotion, "Unknown")
                current_text = f"{emotion} ({satisfaction})"
                text_start_time = time.time()

                print(f"Detected emotion: {emotion} -> Satisfaction: {satisfaction}")
                save_record(emotion, satisfaction)

        # Show text WITHOUT stopping camera
        if current_text:
            elapsed = time.time() - text_start_time
            if elapsed <= DISPLAY_DURATION:
                cv2.putText(
                    frame, current_text, (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    (0, 255, 0), 2
                )
            else:
                current_text = None

        cv2.imshow("Customer Satisfaction Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()