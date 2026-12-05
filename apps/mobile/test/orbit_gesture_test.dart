import 'package:flutter_test/flutter_test.dart';
import 'package:madar_mobile/features/home/orbit_gesture.dart';

void main() {
  test('short tap is guidance, not a submission', () {
    final g = OrbitGesture();
    g.begin(1, 0, 0);
    expect(g.end(1, 0, 0), OrbitOutcome.guidance);
  });
  test('hold then release submits once', () {
    final g = OrbitGesture();
    g.begin(1, 0, 0);
    expect(g.activateHold(), isTrue);
    expect(g.end(1, 0, 0), OrbitOutcome.submitFixture);
    expect(g.end(1, 0, 0), OrbitOutcome.none);
  });
  test('physical swipes do not activate hold', () {
    for (final sample in [
      (0.0, -60.0, OrbitOutcome.up),
      (60.0, 0.0, OrbitOutcome.right),
      (-60.0, 0.0, OrbitOutcome.left),
      (0.0, 60.0, OrbitOutcome.down),
    ]) {
      final g = OrbitGesture();
      g.begin(1, 0, 0);
      g.move(1, sample.$1, sample.$2);
      expect(g.activateHold(), isFalse);
      expect(g.end(1, sample.$1, sample.$2), sample.$3);
    }
  });
  test('cancel armed can be disarmed before release', () {
    final g = OrbitGesture();
    g.begin(1, 0, 0);
    g.activateHold();
    g.move(1, 0, -100);
    expect(g.cancelArmed, isTrue);
    g.move(1, 0, 0);
    expect(g.cancelArmed, isFalse);
    expect(g.end(1, 0, 0), OrbitOutcome.submitFixture);
  });
  test('upward cancellation never submits', () {
    final g = OrbitGesture();
    g.begin(1, 0, 0);
    g.activateHold();
    expect(g.end(1, 0, -100), OrbitOutcome.cancelled);
  });
  test('OS cancellation and secondary pointer cannot submit', () {
    final g = OrbitGesture();
    g.begin(1, 0, 0);
    g.activateHold();
    expect(g.begin(2, 0, 0), isFalse);
    expect(g.end(2, 0, 0), OrbitOutcome.none);
    g.cancelPointer(1);
    expect(g.end(1, 0, 0), OrbitOutcome.none);
  });
}
