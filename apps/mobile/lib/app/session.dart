import 'package:material_ui/material_ui.dart';

enum Destination { home, inbox, things, calendar, ask }

enum OrbitDirection { up, right, left, down }

const defaultShortcuts = {
  OrbitDirection.up: Destination.calendar,
  OrbitDirection.right: Destination.things,
  OrbitDirection.left: Destination.inbox,
  OrbitDirection.down: Destination.ask,
};
String destinationLabel(Destination d) => switch (d) {
  Destination.home => 'الرئيسية',
  Destination.inbox => 'الوارد',
  Destination.things => 'أشيائي',
  Destination.calendar => 'التقويم',
  Destination.ask => 'اسأل مدار',
};
IconData destinationIcon(Destination d) => switch (d) {
  Destination.home => Icons.home_outlined,
  Destination.inbox => Icons.inbox_outlined,
  Destination.things => Icons.inventory_2_outlined,
  Destination.calendar => Icons.calendar_today_outlined,
  Destination.ask => Icons.auto_awesome_outlined,
};

enum CaptureStatus { localQueued, review, simulatedSaved, reversed }

@immutable
class Capture {
  const Capture(this.id, this.text, this.status);
  final int id;
  final String text;
  final CaptureStatus status;
  Capture withStatus(CaptureStatus next) => Capture(id, text, next);
}

/// In-memory synthetic review state. Never use for real captures or persistence.
class ReviewSession extends ChangeNotifier {
  final Map<OrbitDirection, Destination> _shortcuts = Map.of(defaultShortcuts);
  final List<Capture> _captures = [];
  int _nextId = 1;
  bool _offline = false;
  ThemeMode _theme = ThemeMode.system;
  Map<OrbitDirection, Destination> get shortcuts =>
      Map.unmodifiable(_shortcuts);
  List<Capture> get captures => List.unmodifiable(_captures);
  bool get offline => _offline;
  ThemeMode get theme => _theme;
  void setTheme(ThemeMode value) {
    _theme = value;
    notifyListeners();
  }

  void setOffline(bool value) {
    _offline = value;
    notifyListeners();
  }

  void setShortcut(OrbitDirection direction, Destination destination) {
    if (destination == Destination.home) return;
    _shortcuts[direction] = destination;
    notifyListeners();
  }

  void resetShortcuts() {
    _shortcuts
      ..clear()
      ..addAll(defaultShortcuts);
    notifyListeners();
  }

  void submitFixture(String text) {
    final value = text.trim();
    if (value.isEmpty || value.length > 2000) return;
    _captures.add(
      Capture(
        _nextId++,
        value,
        _offline ? CaptureStatus.localQueued : CaptureStatus.review,
      ),
    );
    notifyListeners();
  }

  void retry(int id) {
    if (!_offline)
      _transition(id, CaptureStatus.localQueued, CaptureStatus.review);
  }

  void simulateSave(int id) {
    if (!_offline)
      _transition(id, CaptureStatus.review, CaptureStatus.simulatedSaved);
  }

  void undo(int id) =>
      _transition(id, CaptureStatus.simulatedSaved, CaptureStatus.reversed);
  void _transition(int id, CaptureStatus expected, CaptureStatus next) {
    final index = _captures.indexWhere(
      (c) => c.id == id && c.status == expected,
    );
    if (index < 0) return;
    _captures[index] = _captures[index].withStatus(next);
    notifyListeners();
  }
}
