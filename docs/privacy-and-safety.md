# Privacy and safety notes

Smart Screen Lock V1 is a presence detector, not an identity system.

- Frames stay in memory and are discarded after detection.
- No image, video, face template, password, PIN, or token is stored.
- The application can request the native Windows lock; it cannot unlock.
- Windows authentication remains the only way back into the session.
- Camera failure is logged and never treated as proof of presence or identity.
- Native lock is disabled by default and requires an explicit flag.
- Audit logs contain operational events only and should have a defined retention period.

Before corporate use, validate endpoint policy, camera behavior while locked, false positives/negatives, accessibility, employee transparency, LGPD legal basis, log access, and support ownership.
