# src/evaluate_model.py

import os
import cv2
from analyzer import detect_emotion

# root folder for evaluation images
EVAL_ROOT = os.path.join("evaluation_images")

# map full DeepFace emotions to 3 groups we care about
def map_emotion_to_group(emotion):
    if emotion is None:
        return None

    emotion = emotion.lower()

    if emotion in ["happy", "surprise"]:
        return "happy"
    elif emotion in ["neutral"]:
        return "neutral"
    else:
        # angry, sad, fear, disgust, etc.
        return "sad"


def main():
    true_labels = []
    pred_labels = []

    # walk through evaluation_images/<label>/<image>
    for label_name in ["happy", "neutral", "sad"]:
        label_folder = os.path.join(EVAL_ROOT, label_name)
        if not os.path.isdir(label_folder):
            continue

        for fname in os.listdir(label_folder):
            fpath = os.path.join(label_folder, fname)
            if not os.path.isfile(fpath):
                continue

            # load image
            img = cv2.imread(fpath)
            if img is None:
                print("Could not read image:", fpath)
                continue

            # predict emotion using same function as camera
            raw_emotion = detect_emotion(img)
            pred_group = map_emotion_to_group(raw_emotion)

            print(f"File: {fpath}")
            print(f"  True: {label_name}, Raw: {raw_emotion}, Pred group: {pred_group}")

            if pred_group is None:
                continue

            true_labels.append(label_name)
            pred_labels.append(pred_group)

    # compute accuracy
    total = len(true_labels)
    correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == p)

    if total == 0:
        print("No valid images evaluated.")
        return

    overall_acc = correct / total
    print("\n=== Overall accuracy ===")
    print(f"{correct} / {total} = {overall_acc:.2f}")

    # per-class accuracy
    print("\n=== Accuracy per class ===")
    for cls in ["happy", "neutral", "sad"]:
        cls_indices = [i for i, t in enumerate(true_labels) if t == cls]
        if not cls_indices:
            print(f"{cls}: no samples")
            continue

        cls_total = len(cls_indices)
        cls_correct = sum(
            1
            for i in cls_indices
            if true_labels[i] == pred_labels[i]
        )
        cls_acc = cls_correct / cls_total
        print(f"{cls}: {cls_correct} / {cls_total} = {cls_acc:.2f}")


if __name__ == "__main__":
    main()