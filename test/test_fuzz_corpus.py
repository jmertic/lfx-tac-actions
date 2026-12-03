#!/usr/bin/env python3
# Copyright this project and it's contributors
# SPDX-License-Identifier: Apache-2.0

import contextlib
import importlib
from pathlib import Path
import sys
import types
import unittest


def _load_fuzz_module(module_name: str):
    if "atheris" not in sys.modules:
        stub = types.ModuleType("atheris")
        stub.instrument_imports = contextlib.nullcontext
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
            b"   ",
            b"../etc/passwd",
            b"[]",
            b"{}",
            b"---\n---\n",
            b"<svg xmlns='http://www.w3.org/2000/svg'/>",
            b'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="-64"><rect fill="#0086FF"/></svg>',
            b'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="222222222222222222222222222222222224"><rect fill="#0086FF"/></svg>',
            b'{"content": {"title": "K8s", "url": "b.", "labels": [{"field": {"name": "P URL"}, "text": "rg/"}]}}',
            b'{"content": null}',
            b'{"content": "not-a-dict"}',
            b'{"content": {"labels": null}}',
            b'{"content": {"labels": {"nodes": "not-a-list"}}}',
            b'{"content": {"labels": [{"name": "2-annual-review"}]}, "fieldValues": null}',
            b'{"content": {"labels": [{"name": "2-annual-review"}]}, "fieldValues": {"nodes": "not-a-list"}}',
            b'{"content": {"labels": [{"name": "2-annual-review"}]}, "fieldValues": {"nodes": [null, {"field": {"name": "PCC TSC Committee URL"}, "text": 123}]}}',
        ]
        for mod in targets:
            for payload in edge_cases:
                with self.subTest(target=mod.__name__, payload=payload):
                    mod.TestOneInput(payload)

if __name__ == "__main__":
    unittest.main()
