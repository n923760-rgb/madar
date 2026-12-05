import 'package:material_ui/material_ui.dart';

class CalendarScreen extends StatelessWidget {
  const CalendarScreen({super.key});
  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(16),
    children: [
      Text('المواعيد', style: Theme.of(context).textTheme.titleLarge),
      const Card(
        child: ListTile(
          leading: Icon(Icons.calendar_today_outlined),
          title: Text('لا توجد مواعيد مؤكدة'),
          subtitle: Text('جدولة التذكيرات غير مفعّلة في هذه النسخة.'),
        ),
      ),
      Text('مهام بلا تاريخ', style: Theme.of(context).textTheme.titleLarge),
      const Card(
        child: ListTile(title: Text('شراء أغراض البيت — مثال تجريبي')),
      ),
    ],
  );
}
