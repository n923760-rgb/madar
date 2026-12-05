import 'package:material_ui/material_ui.dart';

import '../../app/session.dart';

class InboxScreen extends StatelessWidget {
  const InboxScreen({super.key, required this.session});
  final ReviewSession session;
  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(16),
    children: [
      const Text('طلبات المحاكاة — لا توجد بيانات محفوظة فعليًا.'),
      if (session.captures.isEmpty)
        const Padding(
          padding: EdgeInsets.all(24),
          child: Text('لا توجد طلبات تجريبية بعد.'),
        ),
      for (final c in session.captures.reversed)
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(c.text),
                const SizedBox(height: 8),
                Text(switch (c.status) {
                  CaptureStatus.localQueued => 'انتظار الاتصال (محاكاة)',
                  CaptureStatus.review => 'بانتظار المراجعة',
                  CaptureStatus.simulatedSaved => 'حفظ تجريبي فقط',
                  CaptureStatus.reversed => 'تم التراجع تجريبيًا',
                }),
                if (c.status == CaptureStatus.localQueued)
                  TextButton(
                    onPressed: session.offline
                        ? null
                        : () => session.retry(c.id),
                    child: const Text('إعادة المحاولة'),
                  ),
                if (c.status == CaptureStatus.review)
                  TextButton(
                    onPressed: session.offline
                        ? null
                        : () => session.simulateSave(c.id),
                    child: const Text('محاكاة الحفظ'),
                  ),
                if (c.status == CaptureStatus.simulatedSaved)
                  TextButton(
                    onPressed: () => session.undo(c.id),
                    child: const Text('تراجع'),
                  ),
              ],
            ),
          ),
        ),
    ],
  );
}
