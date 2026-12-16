# YubiKey Alert

Use a USB YubiKey as a visual indicator from a terminal, script, hook, or
coding agent. The caller decides when to flash the key and what pattern to use.

```mermaid
flowchart LR
    Caller["Agent, hook, or terminal"] -->|"Choose pulse timing"| SmartCard["Smart-card flash"]
    Caller -->|"Request an identification blink"| FIDO["FIDO wink"]
    SmartCard --> LED["YubiKey LED"]
    FIDO --> LED
```

## Choose a flash method

| Method | When to use it | Requirements and trade-offs |
| --- | --- | --- |
| **Smart-card flash** | Use for alerts that need a recognizable pattern, such as two short pulses or a slow three-pulse sequence. | Requires USB CCID and PIV. Pulse timing is approximate. The command acquires exclusive access and power-cycles the smart-card interface, so use it while the key is idle. |
| **FIDO wink** | Try for a simple identification blink, or when the key is FIDO-only or should remain available for smart-card use. | Requires USB FIDO and `WINK` support. The key decides what each wink looks like; only the gap between requests is adjustable. Acknowledgment doesn't guarantee a visible flash. |

Smart-card pulses were verified on macOS with a YubiKey 5C Nano (firmware
5.7.4). The same model acknowledged FIDO winks without consistently showing a
visible flash. Try the method you plan to use before wiring it into a workflow.

## Install and try it

On the computer with the key plugged in, clone this repository, open a terminal
in the checkout, and create a virtual environment with Python 3.11 or newer:

```sh
python3 -m venv .venv
```

### Smart-card flash

Install the smart-card dependency, check that exactly one YubiKey reader is
detected, then try three pulses:

```sh
.venv/bin/python -m pip install 'pyscard>=2.3,<3'
.venv/bin/python smartcard_flash.py --probe
.venv/bin/python smartcard_flash.py --flash --count 3 --on-ms 800 --off-ms 800
```

Set `--count` to 1–5 and `--on-ms` / `--off-ms` to 200–1500 ms.

### FIDO wink

Install the FIDO dependency and check that the connected key advertises wink
support. Then send a single request and watch the LED:

```sh
.venv/bin/python -m pip install 'fido2>=2.2,<3'
.venv/bin/python wink.py --probe
.venv/bin/python wink.py
```

Both `--probe` commands check availability without flashing the key.

## Use it with an agent

1. Complete setup for your preferred flash method.
2. Start Claude Code in this checkout. It discovers the
   [`yubikey-alert` skill](.claude/skills/yubikey-alert/SKILL.md) automatically.
3. Ask it to flash the key and specify a pattern or condition. For example:
   “Flash my YubiKey twice when the build finishes.”

For recurring alerts, configure your agent or automation tool to run the
command on the event you choose. The skill tells the agent how to flash the
key; it doesn't monitor events or install hooks.

From another project, agent, or hook, use absolute paths to the interpreter
and script on the machine with the key:

```sh
"/path/to/yubikey-alert/.venv/bin/python" \
  "/path/to/yubikey-alert/smartcard_flash.py" --flash --count 2
```

Smart-card technique: [`yb` project notes](https://github.com/douzebis/yb/blob/main/docs/specs/0013-interactive-device-selection.md).
