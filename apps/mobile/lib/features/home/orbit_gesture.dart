import 'dart:math' as math;

import '../../app/session.dart';

enum OrbitOutcome {
  none,
  guidance,
  submitFixture,
  cancelled,
  up,
  right,
  left,
  down,
}

/// Physical coordinates; independent of RTL. One active pointer only.
class OrbitGesture {
  static const holdDelay = Duration(milliseconds: 350);
  static const holdSlop = 24.0;
  static const swipeDistance = 40.0;
  static const cancelDistance = 90.0;
  int? _pointer;
  double _x = 0, _y = 0, _dx = 0, _dy = 0;
  bool _eligible = false, _recording = false;
  bool get active => _pointer != null;
  bool get recording => _recording;
  bool get cancelArmed => _recording && _dy <= -cancelDistance;
  bool begin(int pointer, double x, double y) {
    if (active) return false;
    _pointer = pointer;
    _x = x;
    _y = y;
    _dx = 0;
    _dy = 0;
    _eligible = true;
    _recording = false;
    return true;
  }

  bool activateHold() {
    if (!active || !_eligible) return false;
    _recording = true;
    return true;
  }

  void move(int pointer, double x, double y) {
    if (_pointer != pointer) return;
    _dx = x - _x;
    _dy = y - _y;
    if (!_recording && math.sqrt(_dx * _dx + _dy * _dy) > holdSlop)
      _eligible = false;
  }

  OrbitOutcome end(int pointer, double x, double y) {
    if (_pointer != pointer) return OrbitOutcome.none;
    move(pointer, x, y);
    final OrbitOutcome result;
    if (_recording) {
      result = cancelArmed
          ? OrbitOutcome.cancelled
          : OrbitOutcome.submitFixture;
    } else if (math.max(_dx.abs(), _dy.abs()) >= swipeDistance) {
      result = _dx.abs() >= _dy.abs()
          ? (_dx > 0 ? OrbitOutcome.right : OrbitOutcome.left)
          : (_dy > 0 ? OrbitOutcome.down : OrbitOutcome.up);
    } else {
      result = OrbitOutcome.guidance;
    }
    cancel();
    return result;
  }

  void cancelPointer(int pointer) {
    if (_pointer == pointer) cancel();
  }

  void cancel() {
    _pointer = null;
    _eligible = false;
    _recording = false;
    _dx = 0;
    _dy = 0;
  }
}

OrbitDirection? directionFor(OrbitOutcome outcome) => switch (outcome) {
  OrbitOutcome.up => OrbitDirection.up,
  OrbitOutcome.right => OrbitDirection.right,
  OrbitOutcome.left => OrbitDirection.left,
  OrbitOutcome.down => OrbitDirection.down,
  _ => null,
};
