import 'package:dance_classifier/models/classification_record.dart';
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';

class ClassificationHistoryService {
  static final ClassificationHistoryService _instance =
      ClassificationHistoryService._internal();

  static const String _historyKey = 'classification_history';
  List<ClassificationRecord> _history = [];

  factory ClassificationHistoryService() {
    return _instance;
  }

  ClassificationHistoryService._internal();

  /// Load history from local storage
  Future<void> loadHistory() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final historyJson = prefs.getString(_historyKey);

      if (historyJson != null) {
        final List<dynamic> decoded = jsonDecode(historyJson);
        _history = decoded
            .map((item) => ClassificationRecord.fromJson(
                Map<String, dynamic>.from(item as Map)))
            .toList();
        print('Loaded ${_history.length} classification records');
      }
    } catch (e) {
      print('Error loading history: $e');
    }
  }

  /// Add a new classification record
  Future<void> addRecord(ClassificationRecord record) async {
    try {
      _history.insert(0, record); // Add to beginning (most recent first)
      await _saveHistory();
      print('Classification record saved: ${record.danceType}');
    } catch (e) {
      print('Error adding record: $e');
    }
  }

  /// Save history to local storage
  Future<void> _saveHistory() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final historyJson =
          jsonEncode(_history.map((r) => r.toJson()).toList());
      await prefs.setString(_historyKey, historyJson);
    } catch (e) {
      print('Error saving history: $e');
    }
  }

  /// Get all history records
  List<ClassificationRecord> get history => _history;

  /// Get history records for a specific dance type
  List<ClassificationRecord> getHistoryByDanceType(String danceType) {
    return _history.where((r) => r.danceType == danceType).toList();
  }

  /// Get confirmed classifications only
  List<ClassificationRecord> getConfirmedOnly() {
    return _history.where((r) => r.userConfirmed).toList();
  }

  /// Clear all history
  Future<void> clearHistory() async {
    try {
      _history.clear();
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove(_historyKey);
      print('History cleared');
    } catch (e) {
      print('Error clearing history: $e');
    }
  }

  /// Get statistics
  Map<String, dynamic> getStatistics() {
    final confirmedCount = _history.where((r) => r.userConfirmed).length;
    final totalCount = _history.length;

    final danceTypeCounts = <String, int>{};
    for (final record in _history) {
      danceTypeCounts[record.danceType] =
          (danceTypeCounts[record.danceType] ?? 0) + 1;
    }

    double averageConfidence = 0.0;
    if (_history.isNotEmpty) {
      averageConfidence = _history.map((r) => r.confidence).reduce((a, b) => a + b) /
          _history.length;
    }

    return {
      'totalClassifications': totalCount,
      'confirmedClassifications': confirmedCount,
      'averageConfidence': averageConfidence,
      'danceTypeDistribution': danceTypeCounts,
    };
  }
}
