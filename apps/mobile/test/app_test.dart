import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:madar_mobile/app/madar_app.dart';
import 'package:madar_mobile/app/session.dart';

void main() {
  testWidgets('Arabic home and visible navigation', (tester) async {
    await tester.pumpWidget(const MadarApp());
    await tester.pumpAndSettle();
    expect(find.text('يومك أخفّ مع مدار'), findsOneWidget);
    await tester.ensureVisible(find.byKey(const ValueKey('shortcut-up')));
    await tester.tap(find.byKey(const ValueKey('shortcut-up')));
    await tester.pumpAndSettle();
    expect(find.text('لا توجد مواعيد مؤكدة'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
  testWidgets('hold release routes fixture to Inbox', (tester) async {
    await tester.pumpWidget(const MadarApp());
    await tester.pumpAndSettle();
    final orbit = find.byKey(const Key('orbit'));
    await tester.scrollUntilVisible(orbit, 100);
    final gesture = await tester.startGesture(tester.getCenter(orbit));
    await tester.pump(const Duration(milliseconds: 360));
    await gesture.up();
    await tester.pumpAndSettle();
    expect(find.text('مثال تجريبي: تذكير بشراء أغراض'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('pointer cancellation prevents a pending hold from submitting', (
    tester,
  ) async {
    await tester.pumpWidget(const MadarApp());
    await tester.pumpAndSettle();
    final orbit = find.byKey(const Key('orbit'));
    await tester.ensureVisible(orbit);
    final gesture = await tester.startGesture(tester.getCenter(orbit));
    await tester.pump(const Duration(milliseconds: 150));
    await gesture.cancel();
    await tester.pump(const Duration(milliseconds: 400));
    expect(find.text('يومك أخفّ مع مدار'), findsOneWidget);
    expect(find.text('مثال تجريبي: تذكير بشراء أغراض'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  for (final size in [const Size(320, 568), const Size(740, 360)]) {
    for (final brightness in Brightness.values) {
      testWidgets('RTL layout at 200% text, $size and $brightness', (
        tester,
      ) async {
        await tester.binding.setSurfaceSize(size);
        addTearDown(() => tester.binding.setSurfaceSize(null));
        tester.platformDispatcher.textScaleFactorTestValue = 2;
        addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
        tester.platformDispatcher.platformBrightnessTestValue = brightness;
        addTearDown(tester.platformDispatcher.clearPlatformBrightnessTestValue);

        await tester.pumpWidget(const MadarApp());
        await tester.pumpAndSettle();
        final orbit = find.byKey(const Key('orbit'));
        await tester.scrollUntilVisible(orbit, 100);
        expect(Directionality.of(tester.element(orbit)), TextDirection.rtl);
        expect(tester.getSize(orbit).shortestSide, greaterThanOrEqualTo(44));
        expect(tester.takeException(), isNull);

        for (final title in ['الوارد', 'أشيائي', 'التقويم', 'اسأل مدار']) {
          await tester.tap(find.byTooltip('التنقل'));
          await tester.pumpAndSettle();
          final item = find.widgetWithText(PopupMenuItem<Destination>, title);
          await tester.ensureVisible(item);
          await tester.tap(item);
          await tester.pumpAndSettle();
          expect(find.widgetWithText(AppBar, title), findsOneWidget);
          expect(tester.takeException(), isNull);
        }
      });
    }
  }
}
