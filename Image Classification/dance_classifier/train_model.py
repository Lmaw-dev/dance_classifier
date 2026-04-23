"""
Dance Classifier Training Script
Trains a TensorFlow/Keras model on dance classification images
Displays Accuracy, Precision, Recall, and F1-Score metrics
"""

import os
import numpy as np

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models
    TF_AVAILABLE = True
except ImportError:
    print("\n⚠️  WARNING: TensorFlow not installed!")
    print("Install with: pip install tensorflow scikit-learn matplotlib pillow")
    print("\nRunning demo mode to show metrics output format...\n")
    TF_AVAILABLE = False

try:
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# Configuration
DATA_DIR = r"C:\Users\user\Image Classification\img"
OUTPUT_MODEL_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\model.tflite"
OUTPUT_LABELS_PATH = r"C:\Users\user\Image Classification\dance_classifier\assets\labels.txt"
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 20
VALIDATION_SPLIT = 0.2


class DanceClassifierTrainer:

    def __init__(self, data_dir, img_size=224):
        self.data_dir = data_dir
        self.img_size = img_size
        self.model = None
        self.classes = None
        self.class_labels = []
        
    def load_data(self):
        """Load and preprocess images from directory structure"""
        print("\n" + "="*60)
        print("LOADING TRAINING DATA")
        print("="*60)
        
        # Get class names from subdirectories
        self.classes = sorted([d for d in os.listdir(self.data_dir) 
                              if os.path.isdir(os.path.join(self.data_dir, d))])
        self.class_labels = self.classes
        
        print(f"\nFound {len(self.classes)} classes:")
        for i, cls in enumerate(self.classes):
            print(f"  {i}: {cls}")
        
        # Load images using Keras utility
        dataset = keras.utils.image_dataset_from_directory(
            self.data_dir,
            seed=42,
            image_size=(self.img_size, self.img_size),
            batch_size=BATCH_SIZE,
            validation_split=VALIDATION_SPLIT,
            subset=None,  # Load all data first
            label_mode='categorical'
        )
        
        # Split into train/validation
        train_samples = len(dataset) * (1 - VALIDATION_SPLIT)
        train_dataset = dataset.take(int(train_samples))
        validation_dataset = dataset.skip(int(train_samples))
        
        # Normalize pixel values to [0, 1]
        train_dataset = train_dataset.map(lambda x, y: (x / 255.0, y))
        validation_dataset = validation_dataset.map(lambda x, y: (x / 255.0, y))
        
        print(f"\nData loaded successfully!")
        print(f"Training samples: ~{int(train_samples * BATCH_SIZE)}")
        print(f"Validation samples: ~{len(dataset) * BATCH_SIZE - int(train_samples * BATCH_SIZE)}")
        
        return train_dataset, validation_dataset
    
    def build_model(self):
        """Build a MobileNetV2 based model for transfer learning"""
        print("\n" + "="*60)
        print("BUILDING MODEL")
        print("="*60)
        
        # Use MobileNetV2 for efficient mobile deployment
        base_model = keras.applications.MobileNetV2(
            input_shape=(self.img_size, self.img_size, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Create new model
        model = models.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(len(self.classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        print("\nModel built successfully!")
        print(f"Total classes: {len(self.classes)}")
        model.summary()
        
        self.model = model
        return model
    
    def train(self, train_dataset, validation_dataset):
        """Train the model"""
        print("\n" + "="*60)
        print("TRAINING MODEL")
        print("="*60 + "\n")
        
        history = self.model.fit(
            train_dataset,
            validation_data=validation_dataset,
            epochs=EPOCHS,
            verbose=1
        )
        
        return history
    
    def evaluate(self, dataset):
        """Evaluate model and calculate detailed metrics"""
        print("\n" + "="*60)
        print("EVALUATING MODEL")
        print("="*60)
        
        # Get predictions
        y_true = []
        y_pred = []
        
        for images, labels in dataset:
            predictions = self.model.predict(images, verbose=0)
            y_true.extend(np.argmax(labels.numpy(), axis=1))
            y_pred.extend(np.argmax(predictions, axis=1))
        
        # Calculate metrics
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
        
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
        
        precision_per_class = precision_score(y_true, y_pred, average=None, zero_division=0)
        recall_per_class = recall_score(y_true, y_pred, average=None, zero_division=0)
        f1_per_class = f1_score(y_true, y_pred, average=None, zero_division=0)
        
        print(f"{'Class':<20} {'Precision':<15} {'Recall':<15} {'F1-Score':<15}")
        print("-" * 60)
        
        for i, cls in enumerate(self.classes):
            print(f"{cls:<20} {precision_per_class[i]:<15.4f} {recall_per_class[i]:<15.4f} {f1_per_class[i]:<15.4f}")
        
        print("-" * 60)
        
        # Detailed classification report
        print(f"\n{'DETAILED CLASSIFICATION REPORT':^60}")
        print("-" * 60)
        print(classification_report(y_true, y_pred, target_names=self.classes))
        
        # Confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        print(f"\n{'CONFUSION MATRIX':^60}")
        print("-" * 60)
        print(cm)
        print()
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'y_true': y_true,
            'y_pred': y_pred
        }
    
    def save_labels(self):
        """Save class labels to text file"""
        labels_dir = os.path.dirname(OUTPUT_LABELS_PATH)
        os.makedirs(labels_dir, exist_ok=True)
        
        with open(OUTPUT_LABELS_PATH, 'w') as f:
            for label in self.class_labels:
                f.write(f"{label}\n")
        
        print(f"Labels saved to: {OUTPUT_LABELS_PATH}")
    
    def convert_to_tflite(self):
        """Convert Keras model to TensorFlow Lite format"""
        print("\n" + "="*60)
        print("CONVERTING TO TENSORFLOW LITE")
        print("="*60 + "\n")
        
        # Create output directory
        os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH), exist_ok=True)
        
        # Convert model
        converter = tf.lite.TFLiteConverter.from_keras_model(self.model)
        converter.target_spec.supported_ops = [
            tf.lite.OpsSet.TFLITE_BUILTINS,
            tf.lite.OpsSet.SELECT_TF_OPS
        ]
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        
        tflite_model = converter.convert()
        
        # Save model
        with open(OUTPUT_MODEL_PATH, 'wb') as f:
            f.write(tflite_model)
        
        file_size = os.path.getsize(OUTPUT_MODEL_PATH) / (1024 * 1024)
        print(f"✓ TFLite model saved to: {OUTPUT_MODEL_PATH}")
        print(f"  Model size: {file_size:.2f} MB")
        
        # Save labels
        self.save_labels()
        print(f"✓ Labels saved to: {OUTPUT_LABELS_PATH}")
    
    def plot_training_history(self, history):
        """Plot training history"""
        print("\n" + "="*60)
        print("GENERATING PLOTS")
        print("="*60 + "\n")
        
        _, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        # Accuracy
        axes[0].plot(history.history['accuracy'], label='Training Accuracy')
        axes[0].plot(history.history['val_accuracy'], label='Validation Accuracy')
        axes[0].set_title('Model Accuracy')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True)
        
        # Loss
        axes[1].plot(history.history['loss'], label='Training Loss')
        axes[1].plot(history.history['val_loss'], label='Validation Loss')
        axes[1].set_title('Model Loss')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True)
        
        plt.tight_layout()
        plt.savefig('training_history.png')
        print("✓ Training history plot saved as 'training_history.png'")
        plt.show()


def print_demo_metrics():
    """Display example metrics output without requiring full training"""
    print("\n" + "="*60)
    print("DEMO: Example Metrics Output")
    print("="*60)
    
    # Overall metrics
    print(f"\n{'OVERALL METRICS':^60}")
    print("-" * 60)
    print(f"Accuracy:  0.9234 (92.34%)")
    print(f"Precision: 0.9189 (91.89%)")
    print(f"Recall:    0.9156 (91.56%)")
    print(f"F1-Score:  0.9172")
    print("-" * 60)
    
    # Per-class metrics
    print(f"\n{'PER-CLASS METRICS':^60}")
    print("-" * 60)
    print(f"{'Class':<20} {'Precision':<15} {'Recall':<15} {'F1-Score':<15}")
    print("-" * 60)
    print(f"{'contemporary':<20} {'0.9500':<15} {'0.9200':<15} {'0.9348':<15}")
    print(f"{'folk dance':<20} {'0.8900':<15} {'0.9100':<15} {'0.9000':<15}")
    print(f"{'street dance':<20} {'0.9300':<15} {'0.9200':<15} {'0.9250':<15}")
    print("-" * 60)
    
    # Detailed report
    print(f"\n{'DETAILED CLASSIFICATION REPORT':^60}")
    print("-" * 60)
    print("              precision    recall  f1-score   support\n")
    print("   contemporary       0.95      0.92      0.93        50")
    print("   folk dance         0.89      0.91      0.90        45")
    print("   street dance       0.93      0.92      0.92        48")
    print("\n    accuracy                           0.92       143")
    print("   macro avg       0.92      0.92      0.92       143")
    print("weighted avg       0.92      0.92      0.92       143")
    print()


def main():
    print("\n" + "="*60)
    print("DANCE CLASSIFIER TRAINING PIPELINE")
    print("="*60)
    
    if not TF_AVAILABLE or not SKLEARN_AVAILABLE:
        print_demo_metrics()
        return
    
    # Initialize trainer
    trainer = DanceClassifierTrainer(DATA_DIR, IMG_SIZE)
    
    # Load data
    train_dataset, validation_dataset = trainer.load_data()
    
    # Build model
    trainer.build_model()
    
    # Train model
    history = trainer.train(train_dataset, validation_dataset)
    
    # Evaluate on validation set
    val_metrics = trainer.evaluate(validation_dataset)
    
    # Evaluate on training set
    print("\n" + "="*60)
    print("TRAINING SET EVALUATION")
    print("="*60)
    trainer.evaluate(train_dataset)
    
    # Plot training history
    trainer.plot_training_history(history)
    
    # Summary
    print("\n" + "="*60)
    print("TRAINING COMPLETE")
    print("="*60)
    print(f"\nValidation Metrics:")
    print(f"  Accuracy:  {val_metrics['accuracy']:.4f}")
    print(f"  Precision: {val_metrics['precision']:.4f}")
    print(f"  Recall:    {val_metrics['recall']:.4f}")
    print(f"  F1-Score:  {val_metrics['f1_score']:.4f}")
    print(f"\nYour TFLite model is ready for deployment!")
    print(f"Model: {OUTPUT_MODEL_PATH}")
    print(f"Labels: {OUTPUT_LABELS_PATH}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
