"""Offline unit tests for inspect_weights.py (zero third-party packages)."""

from __future__ import annotations

import io
import json
import struct
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

from inspect_weights import (
    InspectionError,
    detect_format,
    inspect_model_file,
    main,
    make_demo_fixtures,
    sha256_file,
)


class InspectWeightsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fixtures = make_demo_fixtures(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_safetensors_inspection_exact_counts_and_metadata(self) -> None:
        report = inspect_model_file(self.fixtures["safetensors"])
        self.assertEqual(report["format"], "safetensors")
        self.assertTrue(report["container_safety"]["data_only"])
        self.assertEqual(report["tensor_count"], 2)
        self.assertEqual(report["total_parameters"], 16)
        self.assertEqual(report["total_tensor_bytes"], 56)  # 12*4 + 4*2
        self.assertEqual(report["dtype_counts"], {"F32": 1, "F16": 1})
        self.assertEqual(report["metadata"]["licence"], "MIT")
        self.assertEqual(len(report["sha256"]), 64)

    def test_gguf_inspection_version_metadata_and_tensors(self) -> None:
        report = inspect_model_file(self.fixtures["gguf"])
        self.assertEqual(report["format"], "gguf")
        self.assertEqual(report["gguf_version"], 3)
        self.assertTrue(report["container_safety"]["data_only"])
        self.assertEqual(report["tensor_count"], 2)
        self.assertEqual(report["total_parameters"], 24)  # 4*3 + 4*3
        self.assertEqual(report["dtype_counts"], {"F16": 1, "Q4_K": 1})
        self.assertEqual(report["highlights"]["general.architecture"], "tiny-demo")
        self.assertEqual(report["highlights"]["general.license"], "MIT")
        self.assertEqual(report["metadata"]["tokenizer.ggml.tokens"], ["<bos>", "lamp", "café"])

    def test_refuses_raw_pickle_container(self) -> None:
        self.assertEqual(detect_format(self.fixtures["pickle"]), "pickle_raw")
        report = inspect_model_file(self.fixtures["pickle"])
        self.assertFalse(report["container_safety"]["data_only"])
        self.assertEqual(report["container_safety"]["executable_code_risk"], "high_pickle_arbitrary_code_execution")

        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["inspect", str(self.fixtures["pickle"])])
        self.assertEqual(code, 3)

    def test_refuses_zip_wrapped_pytorch_pickle(self) -> None:
        pt_zip = self.root / "legacy_checkpoint.pt"
        with zipfile.ZipFile(pt_zip, "w") as zf:
            zf.writestr("archive/data.pkl", b"\x80\x04}\x94.")
        self.assertEqual(detect_format(pt_zip), "pickle_zip")
        report = inspect_model_file(pt_zip)
        self.assertFalse(report["container_safety"]["data_only"])

    def test_rejects_out_of_bounds_safetensors_offset(self) -> None:
        bad_header = json.dumps(
            {"w": {"dtype": "F32", "shape": [4], "data_offsets": [0, 9999]}}
        ).encode("utf-8")
        bad_file = self.root / "corrupt.safetensors"
        bad_file.write_bytes(struct.pack("<Q", len(bad_header)) + bad_header + b"\x00" * 16)
        with self.assertRaises(InspectionError):
            inspect_model_file(bad_file)

    def test_rejects_truncated_gguf(self) -> None:
        trunc = self.root / "truncated.gguf"
        trunc.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, 1, 0))
        with self.assertRaises(InspectionError):
            inspect_model_file(trunc)

    def test_cli_verify_sha256_pass_and_mismatch(self) -> None:
        target = self.fixtures["gguf"]
        digest = sha256_file(target)

        buf = io.StringIO()
        with redirect_stdout(buf):
            ok_code = main(["verify", str(target), "--sha256", digest])
        self.assertEqual(ok_code, 0)
        self.assertIn("OK:", buf.getvalue())

        bad_code = main(["verify", str(target), "--sha256", "0" * 64])
        self.assertEqual(bad_code, 1)

    def test_cli_json_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["inspect", "--json", str(self.fixtures["safetensors"])])
        self.assertEqual(code, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["format"], "safetensors")
        self.assertEqual(parsed["total_parameters"], 16)


if __name__ == "__main__":
    unittest.main()
