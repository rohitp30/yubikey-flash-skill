#!/usr/bin/env python3
"""Try approximate LED pulses using a YubiKey's CCID smart-card interface."""

import argparse
from time import sleep

from smartcard.Exceptions import SmartcardException
from smartcard.scard import SCARD_SHARE_EXCLUSIVE, SCARD_UNPOWER_CARD
from smartcard.System import readers

# ISO 7816 SELECT for the YubiKey PIV applet. No PIN or credential operation.
SELECT_PIV = [0x00, 0xA4, 0x04, 0x00, 0x05, 0xA0, 0x00, 0x00, 0x03, 0x08]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--probe", action="store_true", help="list the matching reader without opening it")
    mode.add_argument("--flash", action="store_true", help="select PIV and unpower the card for each pulse")
    parser.add_argument("--count", type=int, default=3, help="number of pulses (1–5)")
    parser.add_argument("--on-ms", type=int, default=400, help="hold after SELECT (200–1500 ms)")
    parser.add_argument("--off-ms", type=int, default=600, help="pause between pulses (200–1500 ms)")
    args = parser.parse_args()
    if not 1 <= args.count <= 5 or not all(200 <= ms <= 1500 for ms in (args.on_ms, args.off_ms)):
        parser.error("use --count 1–5 and --on-ms/--off-ms 200–1500")

    try:
        matches = [reader for reader in readers() if str(reader).startswith("Yubico YubiKey")]
        if len(matches) != 1:
            parser.exit(1, f"Expected one Yubico YubiKey PC/SC reader; found {len(matches)}.\n")
        reader = matches[0]
        if args.probe:
            print(f"Found PC/SC reader: {reader}")
            return

        connection = reader.createConnection()
        try:
            for index in range(args.count):
                try:
                    connection.connect(mode=SCARD_SHARE_EXCLUSIVE, disposition=SCARD_UNPOWER_CARD)
                    _, sw1, sw2 = connection.transmit(SELECT_PIV)
                    if (sw1, sw2) != (0x90, 0x00):
                        parser.exit(1, f"PIV SELECT returned {sw1:02X}{sw2:02X}; stopping.\n")
                    sleep(args.on_ms / 1000)
                finally:
                    # The pyscard context manager also releases the reader context.
                    # Keep that context alive for the next pulse.
                    connection.disconnect()
                if index + 1 < args.count:
                    sleep(args.off_ms / 1000)
        finally:
            connection.release()
    except SmartcardException as error:
        parser.exit(1, f"Smart-card flash failed: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "Smart-card flash interrupted.\n")

    print(f"Completed {args.count} smart-card cycle(s).")


if __name__ == "__main__":
    main()
