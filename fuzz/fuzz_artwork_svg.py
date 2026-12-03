#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import sys
import xml.etree.ElementTree as ET
import atheris

with atheris.instrument_imports():
    import cairocffi
    import cairosvg
    import frontmatter
    import yaml


def TestOneInput(data: bytes) -> None:
    raw = data.decode("utf-8", errors="ignore")
    stripped = raw.lstrip()
    if not stripped:
        return

    if stripped.startswith("<"):
        try:
            cairosvg.svg2png(bytestring=raw.encode("utf-8"), unsafe=False)
        except (
            cairocffi.CairoError,
            ET.ParseError,
            OverflowError,
            ValueError,
            TypeError,
            KeyError,
            OSError,
        ):
            pass
    else:
        try:
            frontmatter.loads(raw)
        except (yaml.YAMLError, ValueError, TypeError):
            pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
