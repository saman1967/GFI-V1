import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'config.dart';

void main() => runApp(const GfiApp());

class GfiApp extends StatelessWidget {
  const GfiApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'GFI – Global Future Intelligence',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF1266A8), brightness: Brightness.dark),
      scaffoldBackgroundColor: const Color(0xFF081525),
      useMaterial3: true,
    ),
    home: const DashboardPage(),
  );
}

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});
  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  Map<String, dynamic>? overview;
  List<dynamic> events = [];
  String status = 'Connecting to GFI server...';

  @override
  void initState() {
    super.initState();
    loadData();
  }

  Future<void> loadData() async {
    try {
      final base = Uri.parse(GfiConfig.apiBaseUrl);
      final results = await Future.wait([
        http.get(base.resolve('/api/v1/overview')).timeout(const Duration(seconds: 8)),
        http.get(base.resolve('/api/v1/events?limit=10')).timeout(const Duration(seconds: 8)),
      ]);
      if (results.every((r) => r.statusCode == 200)) {
        setState(() {
          overview = jsonDecode(results[0].body);
          events = jsonDecode(results[1].body) as List<dynamic>;
          status = 'Connected';
        });
      } else {
        setState(() => status = 'Server returned an error');
      }
    } catch (_) {
      setState(() => status = 'Server unavailable – check API connection');
    }
  }

  Widget metric(String title, String value, IconData icon) => Card(
    child: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icon, color: Colors.lightBlueAccent, size: 28),
        const SizedBox(height: 12),
        Text(value, style: const TextStyle(fontSize: 25, fontWeight: FontWeight.bold)),
        Text(title, style: const TextStyle(color: Colors.white70)),
      ]),
    ),
  );

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('GLOBAL FUTURE INTELLIGENCE'),
      actions: [IconButton(onPressed: loadData, icon: const Icon(Icons.refresh))],
    ),
    body: RefreshIndicator(
      onRefresh: loadData,
      child: ListView(padding: const EdgeInsets.all(16), children: [
        Card(
          color: const Color(0xFF102C49),
          child: Padding(
            padding: const EdgeInsets.all(18),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              const Text('GFI COMMAND CENTER', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              const Text('Global monitoring • Sri Lanka focus • Hybrid AI'),
              const SizedBox(height: 12),
              Row(children: [
                const Icon(Icons.circle, color: Colors.greenAccent, size: 10),
                const SizedBox(width: 8),
                Text(status),
              ]),
            ]),
          ),
        ),
        const SizedBox(height: 12),
        GridView.count(
          crossAxisCount: MediaQuery.sizeOf(context).width > 700 ? 4 : 2,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          childAspectRatio: 1.45,
          children: [
            metric('Events', '${overview?['events'] ?? '—'}', Icons.public),
            metric('Predictions', '${overview?['predictions'] ?? '—'}', Icons.psychology),
            metric('Alerts', '${overview?['alerts'] ?? '—'}', Icons.notifications_active),
            metric('Coverage', 'GLOBAL + LK', Icons.language),
          ],
        ),
        const SizedBox(height: 18),
        const Text('LATEST EVENTS', style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        if (events.isEmpty)
          const Card(child: Padding(
            padding: EdgeInsets.all(18),
            child: Text('No events received yet. Configure trusted data sources to begin monitoring.'),
          ))
        else
          ...events.map((e) => Card(
            child: ListTile(
              leading: const Icon(Icons.article_outlined),
              title: Text(e['title']?.toString() ?? 'Untitled event'),
              subtitle: Text('${e['category'] ?? 'other'} • ${e['country_code'] ?? 'Global'}'),
            ),
          )),
        const SizedBox(height: 12),
        const Card(child: Padding(
          padding: EdgeInsets.all(16),
          child: Text('Forecast integrity: No probability is shown until a validated model produces a traceable forecast with evidence. Official emergency alerts take precedence.'),
        )),
      ]),
    ),
  );
}
