#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Core Devices LLC
# SPDX-License-Identifier: Apache-2.0

"""Sparse length encoding of the display FPGA bitstream.

A run-length encoding of the zero runs a bitstream is mostly made of. The
first byte is the escape byte, the byte value the input holds least often
(never 0). Bytes follow as they are, but for the escape byte, which starts a
sequence:

- escape, 0x00: the end of the stream;
- escape, 0x01: a literal escape byte;
- escape, n in 0x02-0x7f: n zeros;
- escape, n in 0x80-0xff, m: (((n & 0x7f) << 8) | m) + 0x80 zeros.

Usage: sle.py display.fpga display.fpga.sle
"""

import argparse
from collections import Counter
from itertools import groupby

MAX_RUN = 0x807F


def encode(data):
    counts = Counter({b: 0 for b in range(1, 256)})
    counts.update(b for b in data if b != 0)
    least = min(counts.values())
    escape = min(b for b, n in counts.items() if n == least)

    out = bytearray([escape])
    for value, group in groupby(data):
        run = len(list(group))
        if value != 0:
            for _ in range(run):
                out += bytes([value, 0x01]) if value == escape else bytes([value])
            continue
        while run >= 0x80:
            n = min(run, MAX_RUN)
            run -= n
            n -= 0x80
            out += bytes([escape, 0x80 | (n >> 8), n & 0xFF])
        if run == 1:
            out.append(0)
        elif run > 1:
            out += bytes([escape, run])
    out += bytes([escape, 0x00])

    return bytes(out)


def decode(data):
    escape = data[0]
    out = bytearray()
    i = 1
    while True:
        b = data[i]
        i += 1
        if b != escape:
            out.append(b)
            continue
        code = data[i]
        i += 1
        if code == 0x00:
            return bytes(out)
        if code == 0x01:
            out.append(escape)
        elif code < 0x80:
            out += bytes(code)
        else:
            out += bytes((((code & 0x7F) << 8) | data[i]) + 0x80)
            i += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()

    with open(args.input, "rb") as f:
        data = f.read()
    encoded = encode(data)
    if decode(encoded) != data:
        raise SystemExit("the encoding does not decode back to the input")
    with open(args.output, "wb") as f:
        f.write(encoded)


if __name__ == "__main__":
    main()
