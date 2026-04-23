class ClassificationRecord {
  final String danceType;
  final double confidence;
  final String imagePath;
  final DateTime timestamp;
  final bool userConfirmed;

  ClassificationRecord({
    required this.danceType,
    required this.confidence,
    required this.imagePath,
    required this.timestamp,
    required this.userConfirmed,
  });

  /// Convert to JSON for storage
  Map<String, dynamic> toJson() {
    return {
      'danceType': danceType,
      'confidence': confidence,
      'imagePath': imagePath,
      'timestamp': timestamp.toIso8601String(),
      'userConfirmed': userConfirmed,
    };
  }

  /// Create from JSON
  factory ClassificationRecord.fromJson(Map<String, dynamic> json) {
    return ClassificationRecord(
      danceType: json['danceType'] as String,
      confidence: json['confidence'] as double,
      imagePath: json['imagePath'] as String,
      timestamp: DateTime.parse(json['timestamp'] as String),
      userConfirmed: json['userConfirmed'] as bool,
    );
  }
}
