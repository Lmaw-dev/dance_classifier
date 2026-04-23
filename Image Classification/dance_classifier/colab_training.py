"""
Dance Classifier - Google Colab Training Script
Run this directly in Google Colab (https://colab.research.google.com)

Instructions:
1. Go to https://colab.research.google.com
2. Create new notebook
3. Copy-paste this entire script into a cell
4. Run it!
5. Download model.tflite and labels.txt
6. Add to Flutter assets/
"""

# Install required packages
! pip install - q tensorflow scikit - learn matplotlib pillow numpy

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from PIL import Image
import io
from google.colab import files
import zipfile

print("\n" + "="*60)
print("DANCE CLASSIFIER - COLAB TRAINING")
print("="*60)

# ============================================================
# STEP 1: UPLOAD TRAINING DATA
# ============================================================
print("\n1. UPLOADING TRAINING DATA")
print("-" * 60)
print("Click 'Choose Files' and upload your training data ZIP file")
print("Structure should be:")
print("  data.zip")
print("  ├── folk_dance/")
print("  ├── contemporary/") 
print("  └── street_dance/")
print()

uploaded = files.upload()
zip_file = list(uploaded.keys())[0]

print(f"Extracting {zip_file}...")
with zipfile.ZipFile(zip_file, 'r') as zip_ref:
    zip_ref.extractall('training_data')

# Get class names from directory
DATA_DIR = 'training_data'
classes = sorted([d for d in os.listdir(DATA_DIR) 
                 if os.path.isdir(os.path.join(DATA_DIR, d))])
print(f"\nFound {len(classes)} classes: {classes}")

# ============================================================
# STEP 2: LOAD TRAINING DATA
# ============================================================
print("\n2. LOADING IMAGES")
print("-" * 60)

IMG_SIZE = 224
BATCH_SIZE = 32


def load_data():
    """Load images using Keras utility"""
    dataset = keras.utils.image_dataset_from_directory(
        DATA_DIR,
        seed=42,
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        label_mode='categorical'
    )
    
    # Normalize to [0, 1]
    dataset = dataset.map(lambda x, y: (x / 255.0, y))
    return dataset


dataset = load_data()
total_samples = sum([len(y) for x, y in dataset])
print(f"Loaded {total_samples} images")

# ============================================================
# STEP 3: BUILD MODEL
# ============================================================
print("\n3. BUILDING MODEL")
print("-" * 60)

# Use MobileNetV2 for efficient mobile inference
base_model = keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)

# Freeze base model
base_model.trainable = False

# Create model
model = keras.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.3),
    layers.Dense(len(classes), activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print("Model built successfully!")
model.summary()

# ============================================================
# STEP 4: TRAIN MODEL
# ============================================================
print("\n4. TRAINING MODEL")
print("-" * 60)

history = model.fit(
    dataset,
    epochs=10,
    verbose=1
)

# ============================================================
# STEP 5: EVALUATE
# ============================================================
print("\n5. EVALUATING MODEL")
print("-" * 60)

y_true_all = []
y_pred_all = []

for images, labels in dataset:
    predictions = model.predict(images, verbose=0)
    y_true_all.extend(np.argmax(labels.numpy(), axis=1))
    y_pred_all.extend(np.argmax(predictions, axis=1))

accuracy = accuracy_score(y_true_all, y_pred_all)
precision = precision_score(y_true_all, y_pred_all, average='weighted', zero_division=0)
recall = recall_score(y_true_all, y_pred_all, average='weighted', zero_division=0)
f1 = f1_score(y_true_all, y_pred_all, average='weighted', zero_division=0)

print(f"\n{'OVERALL METRICS':^60}")
print("-" * 60)
print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
print(f"Recall:    {recall:.4f} ({recall*100:.2f}%)")
print(f"F1-Score:  {f1:.4f}")
print("-" * 60)

print(f"\n{'PER-CLASS METRICS':^60}")
print("-" * 60)
print(classification_report(y_true_all, y_pred_all, target_names=classes))

# ============================================================
# STEP 6: CONVERT TO TFLITE
# ============================================================
print("\n6. CONVERTING TO TENSORFLOW LITE")
print("-" * 60)

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.target_spec.supported_ops = [
    tf.lite.OpsSet.TFLITE_BUILTINS,
    tf.lite.OpsSet.SELECT_TF_OPS
]
converter.optimizations = [tf.lite.Optimize.DEFAULT]

tflite_model = converter.convert()

# Save model
with open('model.tflite', 'wb') as f:
    f.write(tflite_model)

file_size = len(tflite_model) / (1024 * 1024)
print(f"✓ TFLite model saved: model.tflite")
print(f"  Size: {file_size:.2f} MB")

# Save labels
with open('labels.txt', 'w') as f:
    for label in classes:
        f.write(f"{label}\n")

print(f"✓ Labels saved: labels.txt")

# ============================================================
# STEP 7: DOWNLOAD
# ============================================================
print("\n7. DOWNLOADING FILES")
print("-" * 60)
print("Downloading model.tflite and labels.txt...")

files.download('model.tflite')
files.download('labels.txt')

print("\n" + "="*60)
print("✓ TRAINING COMPLETE!")
print("="*60)
print("\nNext steps:")
print("1. Download model.tflite and labels.txt")
print("2. Copy to: flutter_app/assets/")
print("3. Update pubspec.yaml:")
print("   assets:")
print("     - assets/model.tflite")
print("     - assets/labels.txt")
print("4. Run: flutter pub get && flutter run")
print("\n" + "="*60)
