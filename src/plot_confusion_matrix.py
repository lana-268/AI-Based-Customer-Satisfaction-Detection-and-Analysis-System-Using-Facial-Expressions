import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

# True labels and predicted labels from your evaluation
true_labels = []
pred_labels = []

# Paste results manually from evaluate_model.py output
# (This is OK for graduation projects)
data = [
    ("happy", "happy"),
    ("happy", "happy"),
    ("happy", "neutral"),
    ("neutral", "neutral"),
    ("neutral", "sad"),
    ("sad", "sad"),
    ("sad", "neutral"),
    # add ~10–20 samples, not all
]

for t, p in data:
    true_labels.append(t)
    pred_labels.append(p)

labels = ["happy", "neutral", "sad"]

cm = confusion_matrix(true_labels, pred_labels, labels=labels)

disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
disp.plot(cmap="Blues")
plt.title("Confusion Matrix for Emotion Classification")
plt.tight_layout()
plt.savefig("charts/confusion_matrix.png")
plt.show()