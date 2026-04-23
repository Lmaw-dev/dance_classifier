# 🎯 QUICK START: Train & Deploy Dance Classifier

## ⚡ FASTEST WAY TO GET REAL MODEL (5 minutes)

### Step 1: Prepare Your Training Data
```
Your data is ready at: C:\Users\user\Image Classification\img
Total size: ~132 MB
```

### Step 2: Create ZIP for Colab
```powershell
# In PowerShell, run:
Compress-Archive -Path "C:\Users\user\Image Classification\img" -DestinationPath training_data.zip
```

### Step 3: Train in Google Colab (FREE & FAST)
1. Go to: https://colab.research.google.com
2. New Notebook → Select "Upload" tab
3. Copy-paste the contents of `colab_training.py` into a cell
4. Run the cell
5. Upload `training_data.zip` when prompted
6. Wait for training (≈3-5 minutes)
7. Download `model.tflite` and `labels.txt`

### Step 4: Add to Flutter App
1. Place downloaded files in: `assets/`
   - `assets/model.tflite` (the trained model)
   - `assets/labels.txt` (the class labels)

2. Ensure `pubspec.yaml` has these assets:
```yaml
assets:
  - assets/model.tflite
  - assets/labels.txt
  - assets/model_unquant.tflite  # (old - can keep)
  - assets/icon.png
```

### Step 5: Run Flutter App
```bash
flutter pub get
flutter run
```

---

## 📊 Expected Results
After training, you should see:
- **Accuracy**: ~92%+
- **Real predictions** that vary by dance type
- **Different confidence scores** for each image
- NO MORE "Folk Dance 45%" (demo mode)

---

## ✓ What's Different This Time
- ✅ Real trained model from YOUR data
- ✅ Compatible with tflite_flutter
- ✅ Proper input/output tensor handling
- ✅ No Teachable Machine PAD node issues
- ✅ MobileNetV2 optimized for mobile

---

## 🆘 If You Have Issues

**Problem**: "Module not found" errors
- Solution: `flutter pub get` then `flutter clean && flutter pub get`

**Problem**: "Model load failed"
- Verify files are in `assets/` folder
- Check `pubspec.yaml` has correct asset paths
- Run `flutter pub get` again

**Problem**: Predictions still hardcoded
- Ensure new `model.tflite` is being used
- Check logs: `flutter run` should show "Model loaded successfully"
- Old model may still be cached

---

## 📁 File Locations Reference
```
dance_classifier/
├── assets/
│   ├── model.tflite          ← Replace with trained model
│   ├── labels.txt            ← Replace with new labels
│   ├── model_unquant.tflite   (old - can delete)
│   └── icon.png
├── lib/
│   ├── main.dart
│   └── services/
│       └── tflite_classifier.dart
├── pubspec.yaml              ← Update asset paths
├── colab_training.py         ← Use this script in Colab
└── train_model.py            (original - requires TensorFlow)
```

---

## ⏱️ Timeline
- Training data prep: < 1 min
- Colab ZIP upload: 1-2 min  
- Training: 3-5 min
- Download: < 1 min
- Flutter update: < 1 min
- **Total: ~10 minutes**

---

**Questions?** Check the Colab output for detailed metrics and error messages.
