#!/usr/bin/env python3
"""Send firmware-defined FIDO identification bursts to one USB YubiKey."""

import argparse
from contextlib import closing
from threading import Event, Timer
from time import sleep

from fido2.ctap import CtapError
from fido2.hid import (
    CAPABILITY,
    CTAPHID,
    ConnectionFailure,
    CtapHidDevice,
    list_descriptors,
    open_connection,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="check WINK support without blinking")
    parser.add_argument("--count", type=int, default=1, help="number of wink requests (1–5)")
    parser.add_argument("--gap-ms", type=int, default=2000, help="pause after each reply (250–5000 ms)")
    args = parser.parse_args()
    if not 1 <= args.count <= 5 or not 250 <= args.gap_ms <= 5000:
        parser.error("use --count 1–5 and --gap-ms 250–5000")

    try:
        devices = [device for device in list_descriptors() if device.vid == 0x1050]
        if len(devices) != 1:
            parser.exit(1, f"Expected one USB YubiKey with FIDO enabled; found {len(devices)}.\n")

        descriptor = devices[0]
        with closing(open_connection(descriptor)) as connection:
            device = CtapHidDevice(descriptor, connection)
            if not device.capabilities & CAPABILITY.WINK:
                parser.exit(1, "This YubiKey does not advertise FIDO WINK support.\n")
            if args.probe:
                print("YubiKey advertises FIDO WINK support.")
                return

            for index in range(args.count):
                # python-fido2 retries CHANNEL_BUSY until this event is set.
                deadline = Event()
                timer = Timer(1, deadline.set)
                timer.start()
                try:
                    device.call(CTAPHID.WINK, event=deadline)
                finally:
                    timer.cancel()
                if index + 1 < args.count:
                    sleep(args.gap_ms / 1000)
    except (OSError, CtapError, ConnectionFailure) as error:
        parser.exit(1, f"FIDO wink failed: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "FIDO wink interrupted.\n")

    print(f"YubiKey acknowledged {args.count} WINK request(s).")


if __name__ == "__main__":
    main()
