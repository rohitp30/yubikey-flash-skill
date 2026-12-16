---
name: yubikey-alert
description: Flash a local USB YubiKey with a configurable pulse count and timing. Use when the user asks to blink their YubiKey now, signal them when a condition occurs, or use the key as an alert from an agent, hook, or script.
---

Use `smartcard_flash.py` in this repository. See `README.md` for dependency
setup. The smart-card method produced visible pulses on a YubiKey 5C Nano
on macOS.

```sh
.venv/bin/python smartcard_flash.py --flash --count 3 --on-ms 800 --off-ms 800
```

- **Choose the pattern:** use the requested `--count` (1–5), `--on-ms`
  (200–1500), and `--off-ms` (200–1500). Timing is approximate. If the user
  leaves timing open, pick a pattern that suits the request.
- **Flash on demand:** run the command when requested. `--probe` checks
  whether the reader is present without flashing.
- **Flash on a condition:** let the caller's workflow decide when to run the
  command. If asked to set up a hook, use the relevant event in that tool and
  call the flasher with absolute paths to the script and `.venv/bin/python`.
  Preserve existing settings and the triggering task's result. Keep
  short-lived hooks synchronous if their host cancels background work on exit.

Use the smart-card method while the key is idle. If it cannot acquire the
reader exclusively, report the failure. `wink.py` is an optional alternative
with a firmware-defined effect; a successful request doesn't guarantee a
visible flash.
