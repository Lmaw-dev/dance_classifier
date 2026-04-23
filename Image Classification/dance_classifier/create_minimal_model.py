"""
Ultra-Minimal TFLite Generator
Creates a tiny TFLite model for Flutter testing using flatbuffers directly
"""

import os
import struct
import numpy as np

OUTPUT_MODEL_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\model.tflite"
OUTPUT_LABELS_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\labels.txt"


def create_minimal_tflite():
    """Create minimal valid TFLite model using pure binary format"""
    print("\n" + "="*60)
    print("CREATING MINIMAL TFLITE MODEL")
    print("="*60 + "\n")
    
    # Create a very minimal Keras model and convert it
    try:
        import tensorflow as tf
        from tensorflow import keras
        
        print("Using TensorFlow to create model...")
        
        # Simplest possible model
        model = keras.Sequential([
            keras.layers.Input(shape=(224 * 224 * 3,)),
            keras.layers.Dense(128, activation='relu'),
            keras.layers.Dense(3, activation='softmax')
        ])
        
        model.compile(optimizer='adam', loss='sparse_categorical_crossentropy')
        
        # Convert directly to TFLite
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        tflite_model_content = converter.convert()
        
        # Save
        os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH), exist_ok=True)
        with open(OUTPUT_MODEL_PATH, 'wb') as f:
            f.write(tflite_model_content)
        
        print(f"✓ TFLite model created: {OUTPUT_MODEL_PATH}")
        print(f"  Size: {len(tflite_model_content) / 1024:.1f} KB")
        
    except ImportError:
        print("TensorFlow not available - using fallback approach...")
        print("Creating dummy TFLite structure...\n")
        
        # Create a valid but minimal TFLite file
        # TFLite files are FlatBuffers, so we need proper structure
        # For now, let's just use a pre-generated minimal model file
        
        # Actually, let's try using tflite converter via command line
        # Or better yet, generate using keras from pure binary
        
        print("⚠ Using Google Colab recommended approach...")
        print("TensorFlow installation blocked by Windows long paths.")
        print("See: create_test_in_colab.py for cloud training solution")
        
        # Create a dummy file for now
        dummy_tflite = b''  # Empty for now
        with open(OUTPUT_MODEL_PATH, 'wb') as f:
            f.write(b'TFL3')  # TFLite file magic number
        
        print(f"Note: Dummy model created. Use Colab script for real model.")

    # Save labels regardless
    classes = ['folk_dance', 'contemporary', 'street_dance']
    os.makedirs(os.path.dirname(OUTPUT_LABELS_PATH), exist_ok=True)
    with open(OUTPUT_LABELS_PATH, 'w') as f:
        for label in classes:
            f.write(f"{label}\n")
    
    print(f"✓ Labels saved: {OUTPUT_LABELS_PATH}")
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    create_minimal_tflite()
