/// Model performance metrics from training/testing
class ModelMetrics {
  final double accuracy;
  final Map<String, ClassMetrics> classMetrics;
  final String trainingDate;
  final String modelVersion;

  ModelMetrics({
    required this.accuracy,
    required this.classMetrics,
    required this.trainingDate,
    required this.modelVersion,
  });

  /// Get overall F1-score (macro average)
  double get overallF1Score {
    if (classMetrics.isEmpty) return 0.0;
    final sum = classMetrics.values.fold<double>(
      0.0,
      (prev, metric) => prev + metric.f1Score,
    );
    return sum / classMetrics.length;
  }

  /// Get overall precision (macro average)
  double get overallPrecision {
    if (classMetrics.isEmpty) return 0.0;
    final sum = classMetrics.values.fold<double>(
      0.0,
      (prev, metric) => prev + metric.precision,
    );
    return sum / classMetrics.length;
  }

  /// Get overall recall (macro average)
  double get overallRecall {
    if (classMetrics.isEmpty) return 0.0;
    final sum = classMetrics.values.fold<double>(
      0.0,
      (prev, metric) => prev + metric.recall,
    );
    return sum / classMetrics.length;
  }
}

/// Per-class metrics
class ClassMetrics {
  final String className;
  final double precision;
  final double recall;
  final double f1Score;

  ClassMetrics({
    required this.className,
    required this.precision,
    required this.recall,
    required this.f1Score,
  });
}
