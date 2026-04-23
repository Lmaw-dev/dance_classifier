import 'package:flutter/material.dart';
import 'package:dance_classifier/services/model_metrics_service.dart';

class ModelMetricsScreen extends StatefulWidget {
  const ModelMetricsScreen({super.key});

  @override
  State<ModelMetricsScreen> createState() => _ModelMetricsScreenState();
}

class _ModelMetricsScreenState extends State<ModelMetricsScreen> {
  late ModelMetricsService _metricsService;

  @override
  void initState() {
    super.initState();
    _metricsService = ModelMetricsService();
    _loadMetrics();
  }

  Future<void> _loadMetrics() async {
    try {
      await _metricsService.loadMetrics();
      setState(() {});
    } catch (e) {
      // Snackbar removed to debug layout error
      print('Error loading metrics: $e');
      // Future.delayed(const Duration(milliseconds: 100), () {
      //   if (mounted) {
      //     ScaffoldMessenger.of(context).showSnackBar(
      //       SnackBar(content: Text('Error loading metrics: $e')),
      //     );
      //   }
      // });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!_metricsService.isLoaded) {
      return const Scaffold(
        backgroundColor: Color(0xFF1A1A2E),
        body: Center(
          child: CircularProgressIndicator(color: Color(0xFF9D4EDD)),
        ),
      );
    }

    final metrics = _metricsService.metrics;

    return Scaffold(
      backgroundColor: const Color(0xFF1A1A2E),
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        title: const Text(
          'Model Performance',
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Overall Metrics Card
            _buildOverallMetricsCard(metrics),
            const SizedBox(height: 24),

            // Per-Class Metrics
            const Text(
              'Per-Class Metrics',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 12),
            ...metrics.classMetrics.entries.map(
              (entry) => _buildClassMetricCard(entry.value),
            ),

            const SizedBox(height: 24),

            // Model Info
            _buildModelInfoCard(metrics),
          ],
        ),
      ),
    );
  }

  Widget _buildOverallMetricsCard(dynamic metrics) {
    return Container(
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [Color(0xFF9D4EDD), Color(0xFF5A189A)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(12),
      ),
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Overall Performance',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.w600,
              color: Colors.white70,
            ),
          ),
          const SizedBox(height: 16),
          _buildMetricRow(
            'Accuracy',
            _metricsService.formatPercentage(metrics.accuracy),
          ),
          const SizedBox(height: 12),
          _buildMetricRow(
            'Precision (Macro)',
            _metricsService.formatPercentage(metrics.overallPrecision),
          ),
          const SizedBox(height: 12),
          _buildMetricRow(
            'Recall (Macro)',
            _metricsService.formatPercentage(metrics.overallRecall),
          ),
          const SizedBox(height: 12),
          _buildMetricRow(
            'F1-Score (Macro)',
            _metricsService.formatPercentage(metrics.overallF1Score),
          ),
        ],
      ),
    );
  }

  Widget _buildClassMetricCard(dynamic classMetric) {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFF262641),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFF9D4EDD).withOpacity(0.3)),
      ),
      padding: const EdgeInsets.all(16),
      margin: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            classMetric.className,
            style: const TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
              color: Color(0xFF9D4EDD),
            ),
          ),
          const SizedBox(height: 12),
          _buildMetricRow(
            'Precision',
            _metricsService.formatPercentage(classMetric.precision),
          ),
          const SizedBox(height: 8),
          _buildMetricRow(
            'Recall',
            _metricsService.formatPercentage(classMetric.recall),
          ),
          const SizedBox(height: 8),
          _buildMetricRow(
            'F1-Score',
            _metricsService.formatPercentage(classMetric.f1Score),
          ),
        ],
      ),
    );
  }

  Widget _buildModelInfoCard(dynamic metrics) {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFF262641),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFF9D4EDD).withOpacity(0.3)),
      ),
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Model Information',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
              color: Color(0xFF9D4EDD),
            ),
          ),
          const SizedBox(height: 12),
          _buildInfoRow('Model Version', metrics.modelVersion),
          const SizedBox(height: 8),
          _buildInfoRow('Training Date', metrics.trainingDate),
        ],
      ),
    );
  }

  Widget _buildMetricRow(String label, String value) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(
          label,
          style: const TextStyle(color: Colors.white70, fontSize: 14),
        ),
        Text(
          value,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 14,
            fontWeight: FontWeight.bold,
          ),
        ),
      ],
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(
          label,
          style: const TextStyle(color: Colors.white70, fontSize: 13),
        ),
        Text(
          value,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 13,
            fontWeight: FontWeight.w500,
          ),
        ),
      ],
    );
  }
}
