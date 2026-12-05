# MADAR Flutter foundation

Arabic RTL review app with five destinations, light and dark themes, the central
MADAR circle and four configurable physical gestures. Inputs and queue states
use synthetic fixtures in app memory. The device microphone and network are
outside this foundation. The package identifier `com.example.madar_mobile` is
for isolated review builds.

Use Flutter 3.50.1 and the committed app lockfile. The app uses Flutter's official
standalone Material package. Consult the engineering report for the tested SDK
and device coverage.

```sh
flutter pub get --enforce-lockfile
dart format --output=none --set-exit-if-changed lib test
flutter analyze --no-pub
flutter test --no-pub
flutter build apk --debug --no-pub
flutter build ios --simulator --no-codesign --no-pub
```

Android APK builds need the Android SDK and a JDK. The iOS simulator build needs
macOS and Xcode. The orbit uses a 350 ms hold, a 24 logical-pixel pre-hold
movement threshold and upward cancellation after 90 logical pixels while held.
Widget and unit tests exercise the thresholds. Physical-device qualification
covers audio interruptions, touch, assistive technologies and system text
scaling before feature promotion.
