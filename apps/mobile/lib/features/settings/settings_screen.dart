import 'package:material_ui/material_ui.dart';

import '../../app/session.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key, required this.session});
  final ReviewSession session;
  String directionLabel(OrbitDirection d) => switch (d) {
    OrbitDirection.up => 'أعلى',
    OrbitDirection.right => 'يمين',
    OrbitDirection.left => 'يسار',
    OrbitDirection.down => 'أسفل',
  };
  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: session,
    builder: (context, _) => Scaffold(
      appBar: AppBar(title: const Text('الإعدادات')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          DropdownButtonFormField<ThemeMode>(
            initialValue: session.theme,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'المظهر'),
            items: const [
              DropdownMenuItem(value: ThemeMode.system, child: Text('النظام')),
              DropdownMenuItem(value: ThemeMode.light, child: Text('نهاري')),
              DropdownMenuItem(value: ThemeMode.dark, child: Text('ليلي')),
            ],
            onChanged: (v) {
              if (v != null) session.setTheme(v);
            },
          ),
          const SizedBox(height: 16),
          SwitchListTile(
            title: const Text('محاكاة انقطاع الاتصال'),
            value: session.offline,
            onChanged: session.setOffline,
          ),
          const SizedBox(height: 12),
          const Text('اختصارات الدائرة (اتجاهات فعلية)'),
          for (final d in OrbitDirection.values)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 8),
              child: DropdownButtonFormField<Destination>(
                key: ValueKey('${d.name}-${session.shortcuts[d]!.name}'),
                initialValue: session.shortcuts[d],
                isExpanded: true,
                decoration: InputDecoration(labelText: directionLabel(d)),
                items: [
                  for (final dest in Destination.values.where(
                    (v) => v != Destination.home,
                  ))
                    DropdownMenuItem(
                      value: dest,
                      child: Text(destinationLabel(dest)),
                    ),
                ],
                onChanged: (v) {
                  if (v != null) session.setShortcut(d, v);
                },
              ),
            ),
          TextButton(
            onPressed: session.resetShortcuts,
            child: const Text('استعادة الاتجاهات الافتراضية'),
          ),
          const Text(
            'الإعدادات والطلبات مؤقتة في الذاكرة. لا يوجد حساب أو مزامنة حقيقية.',
          ),
        ],
      ),
    ),
  );
}
