---
name: yubikey-alert
description: Flash a local USB YubiKey with a configurable pulse count and timing. Use when the user asks to blink their YubiKey now, signal them when a condition occurs, or use the key as an alert from an agent, hook, or script.
---

Run on the machine the key is plugged into. The smart-card method produced
visible pulses on a YubiKey 5C Nano on macOS.

## Locate the scripts and Python

- **Marketplace plugin:** use the scripts in `${CLAUDE_PLUGIN_ROOT}` and
  `${CLAUDE_PLUGIN_DATA}/venv/bin/python`. If the venv is missing, create it
  with `python3 -m venv "${CLAUDE_PLUGIN_DATA}/venv"` before the first use.
  Install the dependency for the chosen method into that venv if absent:
  `pyscard>=2.3,<3` for smart-card flash or `fido2>=2.2,<3` for FIDO wink.
  Use the substituted absolute paths from this skill, rather than expecting
  these variables to be set in the shell.
- **Project skill:** use the scripts at the repository root and
  `.venv/bin/python` from the setup in `README.md`.

## Flash the key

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
  call the flasher with absolute paths to the script and interpreter. An
  installed plugin's script path can change after an update; for a persistent
  external hook, use a stable checkout of the scripts.
  Preserve existing settings and the triggering task's result. Keep
  short-lived hooks synchronous if their host cancels background work on exit.

Use the smart-card method while the key is idle. If it cannot acquire the
reader exclusively, report the failure. `wink.py` is an optional alternative
with a firmware-defined effect; a successful request doesn't guarantee a
visible flash.
