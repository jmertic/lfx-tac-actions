#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import contextlib
import importlib
from pathlib import Path
import sys
import types
import unittest


class _FuzzedDataProviderStub:
    def __init__(self, data: bytes):
        self._data = data
        self._pos = 0

    def ConsumeBool(self) -> bool:
        if self._pos >= len(self._data):
            return False
        val = bool(self._data[self._pos] & 1)
        self._pos += 1
        return val

    def ConsumeUnicodeNoSurrogates(self, max_length: int) -> str:
        chunk = self._data[self._pos : self._pos + max_length]
        self._pos += len(chunk)
        return chunk.decode("utf-8", errors="ignore")


def _load_fuzz_module(module_name: str):
    if "atheris" not in sys.modules:
        stub = types.ModuleType("atheris")
        stub.instrument_imports = contextlib.nullcontext
        stub.FuzzedDataProvider = _FuzzedDataProviderStub
        stub.Setup = lambda *args, **kwargs: None
        stub.Fuzz = lambda *args, **kwargs: None
        sys.modules["atheris"] = stub
    return importlib.import_module(module_name)


CORPUS_DIR = Path(__file__).resolve().parent.parent / "fuzz" / "corpus"


class TestFuzzCorpus(unittest.TestCase):
    def test_urls_and_paths_corpus(self):
        mod = _load_fuzz_module("fuzz.fuzz_urls_and_paths")
        corpus_files = sorted((CORPUS_DIR / "fuzz_urls_and_paths").glob("*"))
        self.assertTrue(corpus_files, "Expected seed files for fuzz_urls_and_paths")
        for seed in corpus_files:
            with self.subTest(seed=seed.name):
                mod.TestOneInput(seed.read_bytes())

    def test_clomonitor_and_audit_corpus(self):
        mod = _load_fuzz_module("fuzz.fuzz_clomonitor_and_audit")
        corpus_files = sorted((CORPUS_DIR / "fuzz_clomonitor_and_audit").glob("*"))
        self.assertTrue(corpus_files, "Expected seed files for fuzz_clomonitor_and_audit")
        for seed in corpus_files:
            with self.subTest(seed=seed.name):
                mod.TestOneInput(seed.read_bytes())

    def test_artwork_svg_corpus(self):
        mod = _load_fuzz_module("fuzz.fuzz_artwork_svg")
        corpus_files = sorted((CORPUS_DIR / "fuzz_artwork_svg").glob("*"))
        self.assertTrue(corpus_files, "Expected seed files for fuzz_artwork_svg")
        for seed in corpus_files:
            with self.subTest(seed=seed.name):
                mod.TestOneInput(seed.read_bytes())

    def test_edge_case_inputs(self):
        targets = [
            _load_fuzz_module("fuzz.fuzz_urls_and_paths"),
            _load_fuzz_module("fuzz.fuzz_clomonitor_and_audit"),
            _load_fuzz_module("fuzz.fuzz_artwork_svg"),
        ]
        edge_cases = [
            b"",
            b"\x00",
            b"\x01../etc/passwd",
            b"\x00[]",
            b"\x00{}",
            b"\x01---\n---\n",
            b"\x00<svg/>",
        ]
        for mod in targets:
            for payload in edge_cases:
                with self.subTest(target=mod.__name__, payload=payload):
                    mod.TestOneInput(payload)


if __name__ == "__main__":
    unittest.main()

