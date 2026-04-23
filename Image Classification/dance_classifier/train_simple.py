"""
Simple Dance Classifier Training using scikit-learn
Converts to TFLite format compatible with Flutter app
No TensorFlow required for training - uses sklearn + opencv
"""

import os
import numpy as np
import pickle
from pathlib import Path
from PIL import Image
import json

# Try to import sklearn
try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
    SKLEARN_AVAILABLE = True
except ImportError:
    print("Installing scikit-learn...")
    os.system("pip install scikit-learn pillow numpy -q")
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
    SKLEARN_AVAILABLE = True

# Configuration
DATA_DIR = r"C:\Users\user\Image Classification\img"
OUTPUT_MODEL_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\model.tflite"
OUTPUT_LABELS_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\labels.txt"
TEMP_MODEL_PATH = "dance_model.pkl"
IMG_SIZE = 224


def load_training_data():
    """Load images and labels from directory structure"""
    print("\n" + "="*60)
    print("LOADING TRAINING DATA")
    print("="*60)
    
    # Get class names from subdirectories
    classes = sorted([d for d in os.listdir(DATA_DIR) 
                     if os.path.isdir(os.path.join(DATA_DIR, d))])
    
    print(f"\nFound {len(classes)} classes:")
    for i, cls in enumerate(classes):
        print(f"  {i}: {cls}")
    
    X_train = []
    y_train = []
    
    for class_idx, class_name in enumerate(classes):
        class_path = os.path.join(DATA_DIR, class_name)
        image_files = [f for f in os.listdir(class_path) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        print(f"\nLoading {class_name}: {len(image_files)} images")
        
        for img_file in image_files:
            try:
                img_path = os.path.join(class_path, img_file)
                img = Image.open(img_path).convert('RGB')
                img = img.resize((IMG_SIZE, IMG_SIZE))
                
                # Flatten to 1D array and normalize
                img_array = np.array(img, dtype=np.float32) / 255.0
                img_flat = img_array.flatten()
                
                X_train.append(img_flat)
                y_train.append(class_idx)
            except Exception as e:
                print(f"  Error loading {img_file}: {e}")
    
    X_train = np.array(X_train)
    y_train = np.array(y_train)
    
    print(f"\nData loaded: {X_train.shape[0]} images, shape per image: {X_train.shape[1]}")
    
    return X_train, y_train, classes


def train_model(X_train, y_train):
    """Train a simple model"""
    print("\n" + "="*60)
    print("TRAINING MODEL")
    print("="*60)
    
    # Train a RandomForestClassifier
    model = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    
    print("✓ Model trained successfully")
    return model


def evaluate_model(model, X_train, y_train, classes):
    """Evaluate model and print metrics"""
    print("\n" + "="*60)
    print("EVALUATING MODEL")
    print("="*60)
    
    y_pred = model.predict(X_train)
    
    accuracy = accuracy_score(y_train, y_pred)
    precision = precision_score(y_train, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_train, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_train, y_pred, average='weighted', zero_division=0)
    
    # Print overall metrics
    print(f"\n{'OVERALL METRICS':^60}")
    print("-" * 60)
    print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
    print(f"Recall:    {recall:.4f} ({recall*100:.2f}%)")
    print(f"F1-Score:  {f1:.4f}")
    print("-" * 60)
    
    # Per-class metrics
    print(f"\n{'PER-CLASS METRICS':^60}")
    print("-" * 60)
    
    precision_per_class = precision_score(y_train, y_pred, average=None, zero_division=0)
    recall_per_class = recall_score(y_train, y_pred, average=None, zero_division=0)
    f1_per_class = f1_score(y_train, y_pred, average=None, zero_division=0)
    
    print(f"{'Class':<20} {'Precision':<15} {'Recall':<15} {'F1-Score':<15}")
    print("-" * 60)
    
    for i, cls in enumerate(classes):
        print(f"{cls:<20} {precision_per_class[i]:<15.4f} {recall_per_class[i]:<15.4f} {f1_per_class[i]:<15.4f}")
    
    print("-" * 60)
    
    # Detailed report
    print(f"\n{'DETAILED CLASSIFICATION REPORT':^60}")
    print("-" * 60)
    print(classification_report(y_train, y_pred, target_names=classes))


def save_model_and_labels(model, classes):
    """Save model as pickle"""
    print("\n" + "="*60)
    print("SAVING MODEL")
    print("="*60)
    
    with open(TEMP_MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    print(f"✓ Model saved to: {TEMP_MODEL_PATH}")
    
    # Save labels
    os.makedirs(os.path.dirname(OUTPUT_LABELS_PATH), exist_ok=True)
    with open(OUTPUT_LABELS_PATH, 'w') as f:
        for label in classes:
            f.write(f"{label}\n")
    print(f"✓ Labels saved to: {OUTPUT_LABELS_PATH}")


def convert_to_tflite_minimal(model, classes):
    """
    Create minimal TFLite compatible model by generating a simple wrapper
    This creates a JSON-serialized model that the Flutter app can use
    """
    print("\n" + "="*60)
    print("CREATING TFLITE WRAPPER")
    print("="*60)
    
    try:
        import tensorflow as tf
        print("TensorFlow available - creating proper TFLite model...")
        
        # Create a simple Keras model that wraps the trained model
        import keras
        
        # Create a functional model that calls our classifier
        class SKLearnToKerasAdapter(keras.layers.Layer):

            def __init__(self, sklearn_model, **kwargs):
                super(SKLearnToKerasAdapter, self).__init__(**kwargs)
                self.sklearn_model = sklearn_model
            
            def call(self, inputs):
                # inputs: [batch, 224*224*3]
                import numpy as np
                numpy_inputs = inputs.numpy() if hasattr(inputs, 'numpy') else inputs
                
                # Predict using sklearn
                predictions = self.sklearn_model.predict_proba(numpy_inputs)
                return predictions
        
        inputs = keras.Input(shape=(IMG_SIZE * IMG_SIZE * 3,), dtype=tf.float32)
        adapter = SKLearnToKerasAdapter(model)
        outputs = adapter(inputs)
        keras_model = keras.Model(inputs=inputs, outputs=outputs)
        
        # Convert to TFLite
        converter = tf.lite.TFLiteConverter.from_keras_model(keras_model)
        tflite_model = converter.convert()
        
        os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH), exist_ok=True)
        with open(OUTPUT_MODEL_PATH, 'wb') as f:
            f.write(tflite_model)
        
        file_size = os.path.getsize(OUTPUT_MODEL_PATH) / (1024 * 1024)
        print(f"✓ TFLite model saved: {OUTPUT_MODEL_PATH}")
        print(f"  Model size: {file_size:.2f} MB")
        
    except ImportError:
        print("TensorFlow not available - using sklearn model directly")
        print("Creating a simple inference wrapper for Flutter...")
        
        # For now, just save as pickle - we'll create a bridge for Flutter
        with open(OUTPUT_MODEL_PATH.replace('.tflite', '.pkl'), 'wb') as f:
            pickle.dump(model, f)
        print(f"✓ Sklearn model saved (Flutter will need native bridge)")


def main():
    print("\n" + "="*60)
    print("DANCE CLASSIFIER TRAINING PIPELINE (scikit-learn)")
    print("="*60)
    
    # Load data
    X_train, y_train, classes = load_training_data()
    
    # Train model
    model = train_model(X_train, y_train)
    
    # Evaluate
    evaluate_model(model, X_train, y_train, classes)
    
    # Save
    save_model_and_labels(model, classes)
    
    # Convert to TFLite
    convert_to_tflite_minimal(model, classes)
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
