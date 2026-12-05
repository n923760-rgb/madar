import 'package:material_ui/material_ui.dart';

import '../design_system/madar_theme.dart';
import '../features/home/home_screen.dart';
import '../features/capture/capture_sheet.dart';
import '../features/inbox/inbox_screen.dart';
import '../features/things/things_screen.dart';
import '../features/calendar/calendar_screen.dart';
import '../features/ask/ask_screen.dart';
import '../features/settings/settings_screen.dart';
import 'session.dart';

class MadarApp extends StatefulWidget {
  const MadarApp({super.key});
  @override
  State<MadarApp> createState() => _MadarAppState();
}

class _MadarAppState extends State<MadarApp> {
  final session = ReviewSession();
  @override
  void dispose() {
    session.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: session,
    builder: (context, _) => MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'مدار — نموذج تجريبي',
      locale: const Locale('ar'),
      supportedLocales: const [Locale('ar'), Locale('en')],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      theme: madarTheme(Brightness.light),
      darkTheme: madarTheme(Brightness.dark),
      themeMode: session.theme,
      home: MadarShell(session: session),
    ),
  );
}

class MadarShell extends StatefulWidget {
  const MadarShell({super.key, required this.session});
  final ReviewSession session;
  @override
  State<MadarShell> createState() => _MadarShellState();
}

class _MadarShellState extends State<MadarShell> {
  Destination _destination = Destination.home;
  bool _captureOpen = false;
  void navigate(Destination d) => setState(() => _destination = d);
  Future<void> capture() async {
    if (_captureOpen) return;
    _captureOpen = true;
    try {
      final value = await showCaptureSheet(context);
      if (!mounted || value == null) return;
      widget.session.submitFixture(value);
      navigate(Destination.inbox);
    } finally {
      _captureOpen = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    final session = widget.session;
    return PopScope(
      canPop: _destination == Destination.home,
      onPopInvokedWithResult: (didPop, result) {
        if (!didPop && _destination != Destination.home)
          navigate(Destination.home);
      },
      child: Scaffold(
        appBar: AppBar(
          leading: _destination == Destination.home
              ? null
              : IconButton(
                  tooltip: 'الرئيسية',
                  icon: const Icon(Icons.arrow_back),
                  onPressed: () => navigate(Destination.home),
                ),
          title: Text(destinationLabel(_destination)),
          actions: [
            PopupMenuButton<Destination>(
              tooltip: 'التنقل',
              onSelected: navigate,
              itemBuilder: (_) => [
                for (final d in Destination.values)
                  PopupMenuItem(value: d, child: Text(destinationLabel(d))),
              ],
            ),
            IconButton(
              tooltip: 'الإعدادات',
              icon: const Icon(Icons.settings_outlined),
              onPressed: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => SettingsScreen(session: session),
                ),
              ),
            ),
          ],
        ),
        body: SafeArea(
          child: Column(
            children: [
              const Padding(
                padding: EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                child: Text(
                  'نسخة تجريبية • بيانات اصطناعية • لا اتصال بالخادم',
                  textAlign: TextAlign.center,
                ),
              ),
              Expanded(
                child: KeyedSubtree(
                  key: ValueKey(_destination),
                  child: switch (_destination) {
                    Destination.home => HomeScreen(
                      session: session,
                      navigate: navigate,
                      capture: capture,
                    ),
                    Destination.inbox => InboxScreen(session: session),
                    Destination.things => const ThingsScreen(),
                    Destination.calendar => const CalendarScreen(),
                    Destination.ask => const AskScreen(),
                  },
                ),
              ),
              if (_destination != Destination.home)
                Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 16,
                    vertical: 8,
                  ),
                  child: SizedBox(
                    width: double.infinity,
                    child: OutlinedButton.icon(
                      onPressed: capture,
                      icon: const Icon(Icons.add),
                      label: const Text('التقاط تجريبي'),
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
