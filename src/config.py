CAMERA_INDEX = 0  # 0 = default webcam

# How often to analyze (e.g., analyze every N frames)
ANALYZE_EVERY_N_FRAMES = 10

# Mapping raw emotions -> satisfaction level
EMOTION_TO_SATISFACTION = {
    "happy": "Satisfied",
    "surprise": "Satisfied",
    "neutral": "Neutral",
    "sad": "Unsatisfied",
    "angry": "Unsatisfied",
    "fear": "Unsatisfied",
    "disgust": "Unsatisfied"
}