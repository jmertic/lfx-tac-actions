#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import json
import sys
import atheris

with atheris.instrument_imports():
    from lfx_tac_actions.checkcommitteeurl import (
        TARGET_FIELD_NAME,
        _audit_single_item,
        _extract_field_text,
    )
    from lfx_tac_actions.updateclomonitor import parse_repositories


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    raw = fdp.ConsumeUnicodeNoSurrogates(4096)
    if not raw:
        return

    try:
        payload = json.loads(raw)
    except Exception:
        return

    if isinstance(payload, list):
        dict_items = [x for x in payload if isinstance(x, dict)]
        try:
            parse_repositories(dict_items)
        except AttributeError:
            pass
    elif isinstance(payload, dict):
        _extract_field_text(payload, TARGET_FIELD_NAME)
        _audit_single_item(payload)


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()

