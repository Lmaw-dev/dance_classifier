import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'dart:io';
import 'services/tflite_classifier.dart';
import 'services/classification_history_service.dart';
import 'models/classification_record.dart';
import 'screens/classification_history_screen.dart';
import 'screens/model_metrics_screen.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Dance Classifier',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xFF1A1A2E),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF1A1A2E),
          elevation: 0,
        ),
        bottomNavigationBarTheme: const BottomNavigationBarThemeData(
          backgroundColor: Color(0xFF262641),
        ),
      ),
      home: const DanceClassifierPage(),
    );
  }
}

class DanceClassifierPage extends StatefulWidget {
  const DanceClassifierPage({super.key});

  @override
  State<DanceClassifierPage> createState() => _DanceClassifierPageState();
}

class _DanceClassifierPageState extends State<DanceClassifierPage> {
  late TFLiteClassifier _classifier;
  late ClassificationHistoryService _historyService;
  File? _selectedImage;
  Map<String, double> _classificationResults = {};
  bool _isLoading = true;
  bool _isClassifying = false;
  int _currentIndex = 0;

  @override
  void initState() {
    super.initState();
    _classifier = TFLiteClassifier();
    _historyService = ClassificationHistoryService();
    _loadModel();
    _loadHistory();
  }

  // Load history from storage
  Future<void> _loadHistory() async {
    await _historyService.loadHistory();
  }

  // Load the model and labels
  Future<void> _loadModel() async {
    print('[APP] Starting model load...');
    try {
      print('[APP] Loading NEW model.tflite...');
      await _classifier.loadModel('model.tflite', 'labels.txt');
      print('[APP] ✅ Model.tflite loaded successfully!');

      setState(() {
        _isLoading = false;
      });

      // Automatically open camera after model is loaded
      Future.delayed(const Duration(milliseconds: 500), () {
        if (mounted) {
          _pickImage(ImageSource.camera);
        }
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });

      print('Error loading model: $e');
      // Snackbar removed to debug layout error
      // Future.delayed(const Duration(milliseconds: 100), () {
      //   if (mounted) {
      //     ScaffoldMessenger.of(
      //       context,
      //     ).showSnackBar(SnackBar(content: Text('Error loading model: $e')));
      //   }
      // });
    }
  }

  // Run inference and get classification results
  Future<Map<String, double>> _classify(File imageFile) async {
    return await _classifier.classifyImage(imageFile);
  }

  // Pick image from gallery or camera
  Future<void> _pickImage(ImageSource source) async {
    final ImagePicker picker = ImagePicker();
    final XFile? pickedFile = await picker.pickImage(source: source);

    if (pickedFile != null) {
      setState(() {
        _selectedImage = File(pickedFile.path);
        _classificationResults = {};
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    // Build different screens based on current index
    Widget currentScreen;

    if (_currentIndex == 0) {
      // Classifier screen
      currentScreen = _buildClassifierScreen();
    } else if (_currentIndex == 1) {
      // History screen
      currentScreen = const ClassificationHistoryScreen();
    } else {
      // Metrics screen
      currentScreen = const ModelMetricsScreen();
    }

    return Scaffold(
      backgroundColor: const Color(0xFF1A1A2E),
      body: currentScreen,
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (index) {
          setState(() => _currentIndex = index);
        },
        backgroundColor: const Color(0xFF262641),
        selectedItemColor: const Color(0xFF9D4EDD),
        unselectedItemColor: const Color(0xFF888888),
        type: BottomNavigationBarType.fixed,
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.home), label: 'Classifier'),
          BottomNavigationBarItem(icon: Icon(Icons.history), label: 'History'),
          BottomNavigationBarItem(
            icon: Icon(Icons.info_outline),
            label: 'Metrics',
          ),
        ],
      ),
    );
  }

  Widget _buildClassifierScreen() {
    return Scaffold(
      backgroundColor: const Color(0xFF1A1A2E),
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'AI POWERED',
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w500,
                color: Color(0xFF9D4EDD),
                letterSpacing: 1.5,
              ),
            ),
            Text(
              'Dance Classifier',
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: Colors.white,
              ),
            ),
          ],
        ),
      ),
      body: _isLoading
          ? const Center(
              child: CircularProgressIndicator(color: Color(0xFF9D4EDD)),
            )
          : Stack(
              children: [
                SingleChildScrollView(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    children: [
                      // Image Preview Area
                      Container(
                        width: double.infinity,
                        height: 300,
                        decoration: BoxDecoration(
                          border: Border.all(
                            color: const Color(0xFF9D4EDD),
                            width: 2,
                          ),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Stack(
                          fit: StackFit.expand,
                          children: [
                            if (_selectedImage != null)
                              ClipRRect(
                                borderRadius: BorderRadius.circular(10),
                                child: Image.file(
                                  _selectedImage!,
                                  fit: BoxFit.cover,
                                ),
                              )
                            else
                              Column(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Icon(
                                    Icons.videocam,
                                    size: 48,
                                    color: const Color(
                                      0xFF9D4EDD,
                                    ).withOpacity(0.5),
                                  ),
                                  const SizedBox(height: 12),
                                  const Text(
                                    'Camera opening...\nCapture a dance move',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      color: Color(0xFF888888),
                                      fontSize: 14,
                                    ),
                                  ),
                                ],
                              ),
                            // LIVE Badge
                            Positioned(
                              top: 12,
                              right: 12,
                              child: Container(
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 12,
                                  vertical: 6,
                                ),
                                decoration: BoxDecoration(
                                  color: const Color(0xFF9D4EDD),
                                  borderRadius: BorderRadius.circular(20),
                                  border: Border.all(
                                    color: const Color(0xFF9D4EDD),
                                  ),
                                ),
                                child: const Text(
                                  'LIVE',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontSize: 10,
                                    fontWeight: FontWeight.bold,
                                    letterSpacing: 1,
                                  ),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 24),

                      // Gallery and Camera Buttons
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                        children: [
                          _buildIconButton(
                            icon: Icons.image_outlined,
                            label: 'Gallery',
                            onPressed: () => _pickImage(ImageSource.gallery),
                          ),
                          _buildIconButton(
                            icon: Icons.camera_alt_outlined,
                            label: 'New Photo',
                            onPressed: () => _pickImage(ImageSource.camera),
                          ),
                        ],
                      ),
                      const SizedBox(height: 20),

                      // Classify Dance Button
                      SizedBox(
                        width: double.infinity,
                        child: ElevatedButton(
                          onPressed: _selectedImage != null && !_isClassifying
                              ? _classifyImage
                              : null,
                          style: ElevatedButton.styleFrom(
                            backgroundColor: const Color(0xFF9D4EDD),
                            disabledBackgroundColor: Colors.grey[700],
                            padding: const EdgeInsets.symmetric(vertical: 14),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(8),
                            ),
                          ),
                          child: _isClassifying
                              ? const SizedBox(
                                  height: 20,
                                  width: 20,
                                  child: CircularProgressIndicator(
                                    color: Colors.white,
                                    strokeWidth: 2,
                                  ),
                                )
                              : const Text(
                                  'Classify Dance',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    letterSpacing: 0.5,
                                  ),
                                ),
                        ),
                      ),
                      const SizedBox(height: 24),

                      // Top Detection Result
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            'DETECTION RESULT',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                              color: Color(0xFF888888),
                              letterSpacing: 1,
                            ),
                          ),
                          const SizedBox(height: 12),
                          if (_isClassifying)
                            Padding(
                              padding: const EdgeInsets.symmetric(vertical: 16),
                              child: Row(
                                children: [
                                  const Icon(
                                    Icons.search,
                                    color: Color(0xFF9D4EDD),
                                    size: 20,
                                  ),
                                  const SizedBox(width: 12),
                                  const Text(
                                    'Awaiting scan',
                                    style: TextStyle(
                                      color: Color(0xFF888888),
                                      fontSize: 14,
                                    ),
                                  ),
                                ],
                              ),
                            )
                          else if (_classificationResults.isEmpty)
                            Padding(
                              padding: const EdgeInsets.symmetric(vertical: 16),
                              child: Row(
                                children: [
                                  const Icon(
                                    Icons.search,
                                    color: Color(0xFF9D4EDD),
                                    size: 20,
                                  ),
                                  const SizedBox(width: 12),
                                  const Text(
                                    'Awaiting scan',
                                    style: TextStyle(
                                      color: Color(0xFF888888),
                                      fontSize: 14,
                                    ),
                                  ),
                                ],
                              ),
                            )
                          else
                            Builder(
                              builder: (context) {
                                final sortedResults =
                                    _classificationResults.entries.toList()
                                      ..sort(
                                        (a, b) => b.value.compareTo(a.value),
                                      );

                                return Padding(
                                  padding: const EdgeInsets.symmetric(
                                    vertical: 12,
                                  ),
                                  child: Column(
                                    children: sortedResults.take(3).map((
                                      entry,
                                    ) {
                                      return Container(
                                        margin: const EdgeInsets.only(
                                          bottom: 8,
                                        ),
                                        padding: const EdgeInsets.all(14),
                                        decoration: BoxDecoration(
                                          gradient: LinearGradient(
                                            colors: [
                                              entry.value > 0.3
                                                  ? const Color(0xFF9D4EDD)
                                                  : const Color(0xFF666666),
                                              entry.value > 0.3
                                                  ? const Color(0xFF5A189A)
                                                  : const Color(0xFF444444),
                                            ],
                                            begin: Alignment.topLeft,
                                            end: Alignment.bottomRight,
                                          ),
                                          borderRadius: BorderRadius.circular(
                                            10,
                                          ),
                                        ),
                                        child: Row(
                                          children: [
                                            Container(
                                              width: 12,
                                              height: 12,
                                              decoration: BoxDecoration(
                                                shape: BoxShape.circle,
                                                color: Colors.white.withOpacity(
                                                  0.9,
                                                ),
                                              ),
                                            ),
                                            const SizedBox(width: 12),
                                            Expanded(
                                              child: Column(
                                                crossAxisAlignment:
                                                    CrossAxisAlignment.start,
                                                children: [
                                                  Text(
                                                    entry.key,
                                                    style: const TextStyle(
                                                      color: Colors.white,
                                                      fontSize: 16,
                                                      fontWeight:
                                                          FontWeight.w700,
                                                    ),
                                                  ),
                                                  Text(
                                                    '${(entry.value * 100).toStringAsFixed(1)}%',
                                                    style: const TextStyle(
                                                      color: Colors.white70,
                                                      fontSize: 13,
                                                    ),
                                                  ),
                                                ],
                                              ),
                                            ),
                                            SizedBox(
                                              width: 120,
                                              height: 10,
                                              child: ClipRRect(
                                                borderRadius:
                                                    BorderRadius.circular(5),
                                                child: LinearProgressIndicator(
                                                  value: entry.value,
                                                  backgroundColor:
                                                      Colors.white24,
                                                  valueColor:
                                                      const AlwaysStoppedAnimation<
                                                        Color
                                                      >(Colors.white),
                                                ),
                                              ),
                                            ),
                                          ],
                                        ),
                                      );
                                    }).toList(),
                                  ),
                                );
                              },
                            ),
                        ],
                      ),
                      const SizedBox(height: 100),
                    ],
                  ),
                ),
              ],
            ),
    );
  }

  Widget _buildIconButton({
    required IconData icon,
    required String label,
    required VoidCallback onPressed,
  }) {
    return OutlinedButton.icon(
      onPressed: onPressed,
      icon: Icon(icon, color: const Color(0xFF9D4EDD)),
      label: Text(label, style: const TextStyle(color: Colors.white)),
      style: OutlinedButton.styleFrom(
        side: const BorderSide(color: Color(0xFF9D4EDD), width: 1.5),
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
      ),
    );
  }

  Future<void> _classifyImage() async {
    if (_selectedImage == null) return;

    setState(() {
      _isClassifying = true;
    });

    try {
      final results = await _classify(_selectedImage!);

      // Get the top prediction
      final topPrediction = results.entries.reduce(
        (a, b) => a.value > b.value ? a : b,
      );

      setState(() {
        _classificationResults = results;
        _isClassifying = false;
      });

      // Show confirmation dialog
      _showConfirmationDialog(topPrediction.key, topPrediction.value);
    } catch (e) {
      setState(() {
        _isClassifying = false;
      });

      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('Classification error: $e')));
      }
    }
  }

  // Show confirmation dialog for classification
  void _showConfirmationDialog(String danceType, double confidence) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF262641),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Classification Result',
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 16),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF9D4EDD), Color(0xFF5A189A)],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Column(
                children: [
                  Text(
                    confidence < 0.5
                        ? '⚠️  LOW CONFIDENCE DETECTION'
                        : 'DETECTED DANCE TYPE',
                    style: TextStyle(
                      color: confidence < 0.5
                          ? const Color(0xFFFFA726)
                          : Colors.white70,
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    '${danceType.toUpperCase()} (${(confidence * 100).toStringAsFixed(1)}%)',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: confidence < 0.5 ? 24.0 : 28.0,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 12),
                  if (confidence < 0.5)
                    const Text(
                      'Consider capturing a clearer image or different pose',
                      style: TextStyle(
                        color: Color(0xFFFFA726),
                        fontSize: 11,
                        fontStyle: FontStyle.italic,
                      ),
                    ),
                ],
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.pop(context);
              _recordClassification(danceType, confidence, false);
            },
            child: const Text(
              'No',
              style: TextStyle(
                color: Color(0xFFE74C3C),
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              _recordClassification(danceType, confidence, true);
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF9D4EDD),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(8),
              ),
            ),
            child: const Text(
              'Yes',
              style: TextStyle(
                color: Colors.white,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ],
      ),
    );
  }

  // Record classification to history
  Future<void> _recordClassification(
    String danceType,
    double confidence,
    bool confirmed,
  ) async {
    if (_selectedImage == null) return;

    final record = ClassificationRecord(
      danceType: danceType,
      confidence: confidence,
      imagePath: _selectedImage!.path,
      timestamp: DateTime.now(),
      userConfirmed: confirmed,
    );

    await _historyService.addRecord(record);

    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            confirmed
                ? 'Classification confirmed!'
                : 'Classification rejected.',
          ),
        ),
      );
    }
  }

  @override
  void dispose() {
    _classifier.dispose();
    super.dispose();
  }
}
