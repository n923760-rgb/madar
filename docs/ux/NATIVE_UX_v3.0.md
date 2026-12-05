# Native UX v3.0 adaptation

Owner-approved: independent app, central circle, hold/release, four configurable directions, existing design identity. Native layouts and thresholds remain review candidates. Reference UX v1, UX-012/013/014 and the HTML prototype; retain original source bytes. PR #9 is a separate draft accessibility candidate, not silently merged.

## Screen journeys

- Welcome/account: brief purpose, sign-in and recovery; permission requests contextually; no Telegram redirect. Expired session: «سجّل دخولك للمتابعة»; retain safe draft for the same account only.
- Home: quiet greeting, priority summary, center MADAR circle, visible four shortcut alternatives, text/file capture. No excess navigation. Hold records; release submits, cancel before submission by intentional gesture, explicit accessible recording controls. Test interrupted calls, background, permission loss, finger cancellation and gesture arbitration. Never treat accidental release after OS cancellation as submission.
- Inbox: local/queued/received/processing/clarification/failed states distinct. Show source and retry same key; compact questions, not blanket confirmation. Pending not counted as saved.
- My Things: owner-scoped items and timelines, source links, optional associations, explicit edit/undo. Calendar: dated records, all-day and undated separately, no fake time; distinguish pending from committed.
- Ask: answer from personal records with source links and uncertainty. Settings: theme, shortcuts, permissions, account/privacy, offline status, notification preferences, export/delete. Native share opens review, not silent save.

## Device acceptance

Use approved light/dark tokens as design reference; preserve font licensing notices. Test small phones, landscape, folded/unfolded and tablets if supported; native keyboard and safe areas, dynamic type to 200%, VoiceOver/TalkBack, reduced motion, RTL physical directions, visible alternatives, accessible labels and focus. Test offline draft, killed process, account switch, slow upload, timeout, repeated taps, denied permissions and notification deep links. Use only synthetic fixtures. The native app and real-device evidence do not exist yet.
