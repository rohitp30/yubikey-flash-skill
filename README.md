# YubiKey Alert

Flash the LED on a USB YubiKey from a coding agent, terminal, script, or hook.
Choose when it flashes and how many pulses to send.

## Install in Claude Code

Plug the YubiKey into a computer with Python 3.11 or newer. In Claude Code on
that computer, run:

```text
/plugin marketplace add rohitp30/yubikey-flash-skill
/plugin install yubikey-alert@rohitp30-yubikey
/reload-plugins
```

The first time you use either flash method, Claude installs its Python
dependency in the plugin's data directory. You don't need to clone the repo.

## Example prompts

You can also ask Claude normally. Give each alert a different pulse count if you
want to tell them apart without checking the terminal.

- “Keep working. If you hit a decision that needs my input, flash my YubiKey twice and leave the question in chat.”
- “Run the full test suite. Flash my YubiKey three times if any tests fail, then summarize the failures.”
- “Start the local app and flash once when its health check passes.”
- “Flash once if the build succeeds or three times if it fails. Stay quiet while it's running.”
- “In this project, add a hook that flashes my YubiKey when Claude asks me to approve a tool.”

Recurring alerts need a hook. Ask Claude to set one up for the event you want
to watch.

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
| Smart-card flash | Use it when the pattern matters, such as two short pulses or three slow ones. | Requires USB CCID and PIV. Timing is approximate. The command takes exclusive access and power-cycles the smart-card interface, so use it while the key is idle. |
| FIDO wink | Try it to spot a key, or when you want to leave its smart-card interface alone. It can also work with a FIDO-only key. | Requires USB FIDO and `WINK` support. The key controls the blink. You can adjust the gap between requests, but a successful request may produce no visible flash. |

On macOS, smart-card pulses were visible on a YubiKey 5C Nano (firmware
5.7.4). That key acknowledged FIDO wink requests, but the flashes weren't
consistently visible. Try a flash before setting up a hook.

## Run the CLI from a checkout

Clone the repo on the computer with the key plugged in. From the checkout,
create a virtual environment using Python 3.11 or newer:

```sh
python3 -m venv .venv
```

### Smart-card flash

Install the smart-card dependency, check that the probe finds exactly one
YubiKey reader, and try three pulses:

```sh
.venv/bin/python -m pip install 'pyscard>=2.3,<3'
.venv/bin/python smartcard_flash.py --probe
.venv/bin/python smartcard_flash.py --flash --count 3 --on-ms 800 --off-ms 800
```

Set `--count` to 1–5 and `--on-ms` / `--off-ms` to 200–1500 ms.

### FIDO wink

Install the FIDO dependency, check that the key supports wink, then send one
request and watch the LED:

```sh
.venv/bin/python -m pip install 'fido2>=2.2,<3'
.venv/bin/python wink.py --probe
.venv/bin/python wink.py
```

Both `--probe` commands check availability without flashing the key.

## Use it from another project or workflow

Claude Code can also load the
[`yubikey-alert` project skill](.claude/skills/yubikey-alert/SKILL.md) when you
start it from this checkout. Set up `.venv` first, then use any of the prompts
above.

From another project, agent, or hook, use absolute paths to the interpreter
and script on the machine with the key:

```sh
"/path/to/yubikey-alert/.venv/bin/python" \
  "/path/to/yubikey-alert/smartcard_flash.py" --flash --count 2
```

Smart-card technique: [`yb` project notes](https://github.com/douzebis/yb/blob/main/docs/specs/0013-interactive-device-selection.md).
