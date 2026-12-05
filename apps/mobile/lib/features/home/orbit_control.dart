import 'dart:async';

import 'package:material_ui/material_ui.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/services.dart';

import 'orbit_gesture.dart';

class OrbitControl extends StatefulWidget {
  const OrbitControl({
    super.key,
    required this.onOutcome,
    required this.onAccessibleCapture,
  });
  final ValueChanged<OrbitOutcome> onOutcome;
  final VoidCallback onAccessibleCapture;
  @override
  State<OrbitControl> createState() => _OrbitControlState();
}

class _OrbitControlState extends State<OrbitControl>
    with WidgetsBindingObserver {
  final gesture = OrbitGesture();
  Timer? _timer;
  bool _focused = false;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  void _cancel() {
    _timer?.cancel();
    gesture.cancel();
    if (mounted) setState(() {});
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed) _cancel();
  }

  @override
  void dispose() {
    _timer?.cancel();
    gesture.cancel();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Semantics(
      button: true,
      label: 'دائرة مدار',
      hint: 'ضغط مطول لمحاكاة التسجيل أو سحب للتنقل. تسجيل بديل متاح.',
      onTap: widget.onAccessibleCapture,
      child: FocusableActionDetector(
        onFocusChange: (focused) {
          if (!focused && gesture.active) _cancel();
          setState(() => _focused = focused);
        },
        shortcuts: const {
          SingleActivator(LogicalKeyboardKey.enter): ActivateIntent(),
          SingleActivator(LogicalKeyboardKey.space): ActivateIntent(),
        },
        actions: {
          ActivateIntent: CallbackAction<ActivateIntent>(
            onInvoke: (_) {
              widget.onAccessibleCapture();
              return null;
            },
          ),
        },
        child: RawGestureDetector(
          gestures: <Type, GestureRecognizerFactory>{
            EagerGestureRecognizer:
                GestureRecognizerFactoryWithHandlers<EagerGestureRecognizer>(
                  () => EagerGestureRecognizer(),
                  (_) {},
                ),
          },
          child: Listener(
            key: const Key('orbit'),
            behavior: HitTestBehavior.opaque,
            onPointerDown: (e) {
              if (e.buttons != kPrimaryButton ||
                  !gesture.begin(e.pointer, e.position.dx, e.position.dy))
                return;
              _timer = Timer(OrbitGesture.holdDelay, () {
                if (mounted && gesture.activateHold()) setState(() {});
              });
            },
            onPointerMove: (e) {
              gesture.move(e.pointer, e.position.dx, e.position.dy);
              setState(() {});
            },
            onPointerCancel: (e) {
              gesture.cancelPointer(e.pointer);
              if (!gesture.active) _timer?.cancel();
              setState(() {});
            },
            onPointerUp: (e) {
              final result = gesture.end(
                e.pointer,
                e.position.dx,
                e.position.dy,
              );
              if (result == OrbitOutcome.none) return;
              _timer?.cancel();
              setState(() {});
              widget.onOutcome(result);
            },
            child: Container(
              width: 148,
              height: 148,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: const Color(0xff183b43),
                border: Border.all(
                  color: gesture.cancelArmed
                      ? colors.error
                      : const Color(0xff8fd3c1),
                  width: _focused ? 4 : 2,
                ),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: ExcludeSemantics(
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(
                          gesture.cancelArmed ? Icons.close : Icons.mic_none,
                          color: const Color(0xff8fd3c1),
                          size: 32,
                        ),
                        const Text(
                          'مدار',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 25,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        if (gesture.recording)
                          Text(
                            gesture.cancelArmed ? 'إلغاء' : 'محاكاة',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
