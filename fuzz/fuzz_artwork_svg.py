#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import sys
import atheris

with atheris.instrument_imports():
    import cairosvg
    import frontmatter


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    mode = fdp.ConsumeBool()
    raw = fdp.ConsumeUnicodeNoSurrogates(4096)
    if not raw:
        return

    if mode:
        try:
            frontmatter.loads(raw)
        except Exception:
            pass
    else:
        try:
            cairosvg.svg2png(bytestring=raw.encode("utf-8"), unsafe=False)
        except Exception:
            pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()

