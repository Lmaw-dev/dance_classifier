"""
Quick Test Model Generator
Creates a minimal TFLite model for testing Flutter integration
Uses pre-trained MobileNetV2 from Keras without retraining
"""

import os
import numpy as np

# Try importing TensorFlow
try:
    import tensorflow as tf
    from tensorflow import keras
    TF_READY = True
    print("✓ TensorFlow available")
except ImportError:
    print("✗ TensorFlow not available, trying minimal approach...")
    TF_READY = False

OUTPUT_MODEL_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\model.tflite"
OUTPUT_LABELS_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\labels.txt"


def create_test_model_keras():
    """Create a minimal test model using Keras MobileNetV2"""
    print("\n" + "="*60)
    print("CREATING TEST TFLITE MODEL")
    print("="*60)
    
    # Load pre-trained MobileNetV2 (top 3 classes only for our use case)
    base_model = keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Create simple model
    model = keras.Sequential([
        base_model,
        keras.layers.GlobalAveragePooling2D(),
        keras.layers.Dense(3, activation='softmax')  # 3 classes
    ])
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("Model created successfully")
    print("\nModel summary:")
    model.summary()
    
    # Convert to TFLite
    print("\nConverting to TensorFlow Lite...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.target_spec.supported_ops = [
        tf.lite.OpsSet.TFLITE_BUILTINS,
        tf.lite.OpsSet.SELECT_TF_OPS
    ]
    
    tflite_model = converter.convert()
    
    # Save model
    os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH), exist_ok=True)
    with open(OUTPUT_MODEL_PATH, 'wb') as f:
        f.write(tflite_model)
    
    file_size = os.path.getsize(OUTPUT_MODEL_PATH) / (1024 * 1024)
    print(f"\n✓ TFLite model saved: {OUTPUT_MODEL_PATH}")
    print(f"  Model size: {file_size:.2f} MB")
    
    # Save labels
    classes = ['folk_dance', 'contemporary', 'street_dance']
    with open(OUTPUT_LABELS_PATH, 'w') as f:
        for label in classes:
            f.write(f"{label}\n")
    
    print(f"✓ Labels saved: {OUTPUT_LABELS_PATH}")
    print("\n✓ Test model ready for Flutter!")
    print("="*60)


def create_test_model_onnx():
    """Fallback: Create model using ONNX if TensorFlow fails"""
    try:
        import skl2onnx
        import onnx
        from skl2onnx.common.data_types import FloatTensorType
        from sklearn.ensemble import RandomForestClassifier
        
        print("Creating test model with scikit-learn + ONNX...")
        
        # Create dummy data for model
        X_dummy = np.random.randn(100, 224 * 224 * 3).astype(np.float32)
        y_dummy = np.random.randint(0, 3, 100)
        
        # Train simple model
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        model.fit(X_dummy, y_dummy)
        
        print("✓ Sklearn model created")
        
        # Note: Converting sklearn to TFLite directly requires intermediate conversion
        # For now, just save the sklearn model
        import pickle
        with open('test_model.pkl', 'wb') as f:
            pickle.dump(model, f)
        
        print(f"✓ Model saved (requires bridge for Flutter)")
        
    except Exception as e:
        print(f"ONNX approach failed: {e}")
        print("Please install TensorFlow for full functionality")


if __name__ == "__main__":
    if TF_READY:
        try:
            create_test_model_keras()
        except Exception as e:
            print(f"Keras approach failed: {e}")
            create_test_model_onnx()
    else:
        print("\nAttempting ONNX-based approach...")
        create_test_model_onnx()
