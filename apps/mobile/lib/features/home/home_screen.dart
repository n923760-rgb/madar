import 'package:material_ui/material_ui.dart';

import '../../app/session.dart';
import 'orbit_control.dart';
import 'orbit_gesture.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({
    super.key,
    required this.session,
    required this.navigate,
    required this.capture,
  });
  final ReviewSession session;
  final ValueChanged<Destination> navigate;
  final VoidCallback capture;
  Widget shortcut(OrbitDirection direction) {
    final destination = session.shortcuts[direction]!;
    return TextButton.icon(
      key: ValueKey('shortcut-${direction.name}'),
      onPressed: () => navigate(destination),
      icon: Icon(destinationIcon(destination)),
      label: Text(destinationLabel(destination)),
    );
  }

  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(20),
    children: [
      Text(
        'يومك أخفّ مع مدار',
        style: Theme.of(context).textTheme.headlineSmall,
      ),
      const SizedBox(height: 8),
      const Text('كل ما يهمك، في مكان واحد.'),
      const SizedBox(height: 20),
      Card(
        child: ListTile(
          leading: const Icon(Icons.inbox_outlined),
          title: const Text('طلبات تجريبية'),
          subtitle: Text(
            '${session.captures.where((c) => c.status == CaptureStatus.review || c.status == CaptureStatus.localQueued).length} بانتظار المراجعة',
          ),
          onTap: () => navigate(Destination.inbox),
        ),
      ),
      const SizedBox(height: 20),
      Center(child: shortcut(OrbitDirection.up)),
      LayoutBuilder(
        builder: (context, constraints) {
          final orbit = OrbitControl(
            onAccessibleCapture: capture,
            onOutcome: (outcome) {
              final direction = directionFor(outcome);
              if (direction != null) {
                navigate(session.shortcuts[direction]!);
                return;
              }
              if (outcome == OrbitOutcome.submitFixture) {
                session.submitFixture('مثال تجريبي: تذكير بشراء أغراض');
                navigate(Destination.inbox);
              }
              if (outcome == OrbitOutcome.guidance)
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(
                    content: Text('اضغط مطولًا أو اسحب في أحد الاتجاهات'),
                  ),
                );
            },
          );
          return Column(
            children: [
              if (constraints.maxWidth >= 400)
                Row(
                  textDirection: TextDirection.ltr,
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    Flexible(child: shortcut(OrbitDirection.left)),
                    orbit,
                    Flexible(child: shortcut(OrbitDirection.right)),
                  ],
                )
              else ...[
                orbit,
                Row(
                  textDirection: TextDirection.ltr,
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Flexible(child: shortcut(OrbitDirection.left)),
                    Flexible(child: shortcut(OrbitDirection.right)),
                  ],
                ),
              ],
            ],
          );
        },
      ),
      Center(child: shortcut(OrbitDirection.down)),
      const SizedBox(height: 10),
      const Text(
        'اضغط مطولًا لمحاكاة التسجيل، أو اسحب للتنقل.',
        textAlign: TextAlign.center,
      ),
      const SizedBox(height: 16),
      OutlinedButton.icon(
        onPressed: capture,
        icon: const Icon(Icons.edit_outlined),
        label: const Text('إضافة نص تجريبي / بديل التسجيل'),
      ),
    ],
  );
}
