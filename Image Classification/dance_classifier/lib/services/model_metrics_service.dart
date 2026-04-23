import 'package:dance_classifier/models/model_metrics.dart';

class ModelMetricsService {
  static final ModelMetricsService _instance = ModelMetricsService._internal();

  late ModelMetrics _metrics;
  bool _isLoaded = false;

  factory ModelMetricsService() {
    return _instance;
  }

  ModelMetricsService._internal();

  /// Load metrics from your training data
  /// Replace these with your actual model metrics
  Future<void> loadMetrics() async {
    try {
      // Example metrics - replace with your actual values from model training
      _metrics = ModelMetrics(
        accuracy: 0.92, // Replace with your accuracy
        classMetrics: {
          'Contemporary': ClassMetrics(
            className: 'Contemporary',
            precision: 0.90,
            recall: 0.94,
            f1Score: 0.92,
          ),
          'Folk Dance': ClassMetrics(
            className: 'Folk Dance',
            precision: 0.88,
            recall: 0.92,
            f1Score: 0.90,
          ),
          'Street Dance': ClassMetrics(
            className: 'Street Dance',
            precision: 0.93,
            recall: 0.89,
            f1Score: 0.91,
          ),
        },
        trainingDate: '2025-12-15',
        modelVersion: '1.0.0',
      );

      _isLoaded = true;
      print('Model metrics loaded successfully');
    } catch (e) {
      print('Error loading metrics: $e');
      rethrow;
    }
  }

  ModelMetrics get metrics => _metrics;

  bool get isLoaded => _isLoaded;

  /// Format percentage for display
  String formatPercentage(double value) {
    return '${(value * 100).toStringAsFixed(1)}%';
  }
}
