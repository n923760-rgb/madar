# MADAR Native UX 3.0 — review candidate

Date: 2026-12-02. This is a standalone HTML interaction prototype, not Flutter, not a deployed service. No network calls, microphone, device files, notifications, or durable storage. Use synthetic examples only. Open index.html in a browser. The preview may need downloading and opening in a full browser rather than an in-app file viewer.

## Review flow
- Home: tap the four labels or swipe the center physically: up Calendar, right My Things, left Inbox, down Ask. Settings can customize all four.
- Hold the circle for 350 ms; release submits a fixed synthetic voice example to Inbox. Drag up 90 px after activation and release cancels. Pointer cancellation, blur and hidden document cancel. A movement above 24 px before activation cancels the hold; a swipe above 40 px navigates. Explicit recording button / keyboard alternative opens a synthetic form. Thresholds are candidates for physical-device review.
- Capture: text or synthetic voice/file description; all submissions are intentionally routed to simulated clarification (not a proposed blanket confirmation policy for real MADAR). Enter a date/time or leave empty for an undated task; simulate save and targeted Undo. No notification scheduled.
- Offline: Settings toggles a synthetic connection flag, queue captures while offline, switch back and retry explicitly. Nothing survives reload. No real transport or sync guarantees.
- Calendar: browse months, dates and undated tasks. My Things shows synthetic object timelines. Ask supports a fixed oil-change question and explicit unknown response, with mock source.
- Theme toggle; responsive layout, 44px minimum control dimensions in CSS, locally scrollable calendar. Actual OS text scaling, TalkBack/VoiceOver, touch and native keyboard remain unqualified.

## Candidate design system and native handoff
Use calm off-white #f7f8f6, dark navy #183b43 for the circle, deep green #17675c for actionable states, and muted warm #8b5224 for attention. Dark scheme uses #101d24 background, #192a32 surface, #8fd3c1 accent, #edf4f3 text. This color refinement is a review candidate; prior approved palette is not silently superseded. Typography currently uses system fallback Tahoma/Arial rather than bundling fonts; select and license native Arabic fonts in the Flutter design-system task. Mobile content width approximately 320–460 px; no persistent bottom tab bar; internal composer replaces duplicate large circle. Visible shortcut alternatives and settings retained. The current date and seed examples are fixed fixtures.

Flutter handoff: `app/` owns routing and theme, `design_system/` owns colors, text styles, spacing, controls; `features/home/` owns orbit gesture arbitration; `features/capture/` owns input lifecycle; `features/inbox/` owns processing/clarification; `features/things/`, `features/calendar/`, `features/ask/`, `features/settings/` own each view. Separate actual local outbox and server receipts; no UI timeout may claim save, sync, or delivery. Production flow must implement distinct local, queued, receiving, received, processing, clarification, committed, failed, unknown outcome, and reversed states. Bind all operations to account and stable operation identity; no real personal data in prototype. Native hold/release sends the real recording for processing, never claims domain save. Test OS interruptions, permissions, accessibility, screen size, dynamic type and recovery. Use existing v2.1/v2.2 product invariants and the separately prepared v3 foundation.

## Qualification

Run `python test_preview.py` with Playwright and Chromium. Set
`MADAR_CHROMIUM` to use an installed Chromium or Chrome testing binary.
The suite reports 11 behavior and layout groups, including 120 viewport,
theme and root text size combinations. Temporary screenshots are removed
at the end of the suite. Test output is recorded in the repository
engineering evidence.

Source and behavior are synthetic. Follow the canonical Master Roadmap for
the Flutter runtime, native-device and assistive technology evidence.
