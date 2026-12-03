#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import argparse
import sys
import atheris

with atheris.instrument_imports():
    from lfx_tac_actions import get_landscape_endpoint
    from lfx_tac_actions.checkcommitteeurl import parse_project_url
    from lfx_tac_actions.updateartwork import path_inside_cwd


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    text = fdp.ConsumeUnicodeNoSurrogates(1024)
    if not text:
        return

    try:
        get_landscape_endpoint(text)
    except ValueError:
        pass

    try:
        parse_project_url(text)
    except ValueError:
        pass

    try:
        path_inside_cwd(text)
    except (argparse.ArgumentTypeError, ValueError, OSError):
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()

