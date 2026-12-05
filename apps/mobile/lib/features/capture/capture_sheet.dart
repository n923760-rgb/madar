import 'package:material_ui/material_ui.dart';

/// Fixed fixtures only; no user content or recording in this review build.
Future<String?> showCaptureSheet(
  BuildContext context,
) => showModalBottomSheet<String>(
  context: context,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (context) => SafeArea(
    child: SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('التقاط تجريبي', style: Theme.of(context).textTheme.titleLarge),
          const Text(
            'اختر مثالًا اصطناعيًا. لا يتم تشغيل الميكروفون أو رفع الملفات.',
          ),
          for (final example in [
            'مثال تجريبي: شراء أغراض البيت',
            'مثال تجريبي: موعد مراجعة السيارة',
            'مثال تجريبي: حفظ مستند',
          ])
            ListTile(
              title: Text(example),
              onTap: () => Navigator.pop(context, example),
            ),
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('إلغاء'),
          ),
        ],
      ),
    ),
  ),
);
