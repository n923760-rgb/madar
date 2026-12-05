import 'package:material_ui/material_ui.dart';

class ThingsScreen extends StatelessWidget {
  const ThingsScreen({super.key});
  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(16),
    children: [
      const Text('أمثلة اصطناعية للمراجعة'),
      const Card(
        child: ExpansionTile(
          leading: Icon(Icons.directions_car_outlined),
          title: Text('السيارة التجريبية'),
          subtitle: Text('سجل الأحداث'),
          children: [
            ListTile(
              title: Text('تغيير زيت — مثال'),
              subtitle: Text('مصدر: ملاحظة تجريبية'),
            ),
          ],
        ),
      ),
      const Card(
        child: ExpansionTile(
          leading: Icon(Icons.description_outlined),
          title: Text('المستندات'),
          children: [ListTile(title: Text('لا توجد ملفات فعلية'))],
        ),
      ),
    ],
  );
}
