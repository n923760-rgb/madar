import 'package:flutter_test/flutter_test.dart';
import 'package:madar_mobile/app/session.dart';

void main() {
  test('offline queue, retry once, save and targeted undo', () {
    final s = ReviewSession();
    addTearDown(s.dispose);
    s.setOffline(true);
    s.submitFixture('fixture 1');
    s.retry(1);
    s.simulateSave(1);
    expect(s.captures.single.status, CaptureStatus.localQueued);
    s.setOffline(false);
    s.retry(1);
    s.retry(1);
    expect(s.captures.length, 1);
    s.simulateSave(1);
    s.submitFixture('fixture 2');
    s.simulateSave(2);
    s.undo(1);
    s.undo(1);
    expect(s.captures.map((c) => c.status), [
      CaptureStatus.reversed,
      CaptureStatus.simulatedSaved,
    ]);
  });
  test('shortcuts can be changed and reset', () {
    final s = ReviewSession();
    addTearDown(s.dispose);
    s.setShortcut(OrbitDirection.up, Destination.ask);
    expect(s.shortcuts[OrbitDirection.up], Destination.ask);
    s.resetShortcuts();
    expect(s.shortcuts, defaultShortcuts);
  });
  test('empty and oversize input ignored', () {
    final s = ReviewSession();
    addTearDown(s.dispose);
    s.submitFixture('  ');
    s.submitFixture(List.filled(2001, 'x').join());
    expect(s.captures, isEmpty);
  });
}
