import 'package:material_ui/material_ui.dart';

class AskScreen extends StatefulWidget {
  const AskScreen({super.key});
  @override
  State<AskScreen> createState() => _AskScreenState();
}

class _AskScreenState extends State<AskScreen> {
  bool show = false;
  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(16),
    children: [
      const Text('استرجاع المعلومات الشخصية — محاكاة دون نموذج ذكاء اصطناعي.'),
      OutlinedButton(
        onPressed: () => setState(() => show = true),
        child: const Text('متى غيرت الزيت؟ (مثال)'),
      ),
      if (show)
        const Card(
          child: ListTile(
            title: Text('يوجد حدث تغيير زيت تجريبي دون تاريخ مؤكد.'),
            subtitle: Text('المصدر: ملاحظة اصطناعية في أشيائي.'),
          ),
        ),
    ],
  );
}
