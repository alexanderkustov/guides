#!/usr/bin/env python3
"""Zero-dependency inspector for open-weight model files (safetensors and GGUF).

Parses binary headers, metadata, tensor tables and SHA-256 digests using only
the Python standard library. Refuses to execute or unpickle legacy pickle
containers (.pt/.bin).

MIT Licence — Copyright (c) 2027 Digital Veil Ltd.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any, BinaryIO

MAX_SAFETENSORS_HEADER_BYTES = 100 * 1024 * 1024  # 100 MiB safety cap
MAX_GGUF_STRING_BYTES = 16 * 1024 * 1024  # 16 MiB per string cap
MAX_ARRAY_PREVIEW = 8

SAFETENSORS_DTYPE_BYTES = {
    "BOOL": 1,
    "U8": 1,
    "I8": 1,
    "F8_E5M2": 1,
    "F8_E4M3": 1,
    "I16": 2,
    "U16": 2,
    "F16": 2,
    "BF16": 2,
    "I32": 4,
    "U32": 4,
    "F32": 4,
    "I64": 8,
    "U64": 8,
    "F64": 8,
}

# GGUF value type IDs (GGUF specification v2/v3)
GGUF_VALUE_TYPES = {
    0: "UINT8",
    1: "INT8",
    2: "UINT16",
    3: "INT16",
    4: "UINT32",
    5: "INT32",
    6: "FLOAT32",
    7: "BOOL",
    8: "STRING",
    9: "ARRAY",
    10: "UINT64",
    11: "INT64",
    12: "FLOAT64",
}

GGUF_SCALAR_STRUCT = {
    0: "<B",
    1: "<b",
    2: "<H",
    3: "<h",
    4: "<I",
    5: "<i",
    6: "<f",
    7: "<?",
    10: "<Q",
    11: "<q",
    12: "<d",
}

# Common GGML tensor quantisation/storage type IDs
GGML_TYPES = {
    0: "F32",
    1: "F16",
    2: "Q4_0",
    3: "Q4_1",
    6: "Q5_0",
    7: "Q5_1",
    8: "Q8_0",
    9: "Q8_1",
    10: "Q2_K",
    11: "Q3_K",
    12: "Q4_K",
    13: "Q5_K",
    14: "Q6_K",
    15: "Q8_K",
    16: "IQ2_XXS",
    17: "IQ2_XS",
    18: "IQ3_XXS",
    19: "IQ1_S",
    20: "IQ4_NL",
    21: "IQ3_S",
    22: "IQ2_S",
    23: "IQ4_XS",
    24: "I8",
    25: "I16",
    26: "I32",
    27: "I64",
    28: "F64",
    29: "IQ1_M",
    30: "BF16",
}


class InspectionError(ValueError):
    """Raised when a weight file header is malformed or truncated."""


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute a streaming SHA-256 hex digest without loading the file into RAM."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _read_exact(fh: BinaryIO, count: int) -> bytes:
    data = fh.read(count)
    if len(data) != count:
        raise InspectionError(f"Unexpected end of file: needed {count} bytes, got {len(data)}")
    return data


def detect_format(path: Path) -> str:
    """Identify the container format from magic bytes without executing code."""
    size = path.stat().st_size
    if size < 2:
        return "unknown"
    with path.open("rb") as fh:
        head = fh.read(16)

    if head.startswith(b"GGUF"):
        return "gguf"

    # Legacy PyTorch .pt/.bin files are often ZIP archives containing data.pkl
    if head.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(path, "r") as zf:
                names = zf.namelist()
            if any(name.endswith(".pkl") or "pickle" in name.lower() for name in names):
                return "pickle_zip"
        except zipfile.BadZipFile:
            pass

    # Raw Python pickle protocol 2..5 starts with 0x80 <proto>
    if len(head) >= 2 and head[0] == 0x80 and head[1] in (2, 3, 4, 5):
        return "pickle_raw"

    # safetensors: 8-byte little-endian uint64 header length followed by UTF-8 JSON '{'
    if size >= 10:
        header_len = struct.unpack("<Q", head[:8])[0]
        if 2 <= header_len <= min(MAX_SAFETENSORS_HEADER_BYTES, size - 8):
            if head[8:9] == b"{":
                return "safetensors"

    return "unknown"


def inspect_safetensors(path: Path) -> dict[str, Any]:
    """Parse a safetensors header and validate tensor byte offsets."""
    file_size = path.stat().st_size
    if file_size < 10:
        raise InspectionError("File is too small to be a valid safetensors file")

    with path.open("rb") as fh:
        header_len = struct.unpack("<Q", _read_exact(fh, 8))[0]
        if header_len == 0 or header_len > MAX_SAFETENSORS_HEADER_BYTES:
            raise InspectionError(f"Invalid safetensors header length: {header_len}")
        if 8 + header_len > file_size:
            raise InspectionError("safetensors header extends past end of file")
        raw_header = _read_exact(fh, header_len)

    try:
        header = json.loads(raw_header.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InspectionError(f"Invalid UTF-8 JSON in safetensors header: {exc}") from exc

    if not isinstance(header, dict):
        raise InspectionError("safetensors header must be a JSON object")

    data_section_bytes = file_size - (8 + header_len)
    metadata = header.get("__metadata__", {})
    if metadata is not None and not isinstance(metadata, dict):
        raise InspectionError("__metadata__ must be a JSON object")

    tensors: list[dict[str, Any]] = []
    dtype_counts: dict[str, int] = {}
    total_params = 0
    total_tensor_bytes = 0

    for name, entry in header.items():
        if name == "__metadata__":
            continue
        if not isinstance(entry, dict):
            raise InspectionError(f"Tensor entry {name!r} is not an object")
        dtype = entry.get("dtype")
        shape = entry.get("shape")
        offsets = entry.get("data_offsets")
        if not isinstance(dtype, str) or not isinstance(shape, list) or not isinstance(offsets, list) or len(offsets) != 2:
            raise InspectionError(f"Tensor entry {name!r} is missing dtype, shape or data_offsets")

        start, end = offsets
        if not (isinstance(start, int) and isinstance(end, int) and 0 <= start <= end <= data_section_bytes):
            raise InspectionError(
                f"Tensor {name!r} offsets [{start}, {end}] fall outside data section (0..{data_section_bytes})"
            )

        num_elements = math.prod(shape) if shape else 1
        nbytes = end - start
        if dtype in SAFETENSORS_DTYPE_BYTES:
            expected_bytes = num_elements * SAFETENSORS_DTYPE_BYTES[dtype]
            if nbytes != expected_bytes:
                raise InspectionError(
                    f"Tensor {name!r} byte length {nbytes} does not match shape {shape} * {dtype} ({expected_bytes})"
                )

        total_params += num_elements
        total_tensor_bytes += nbytes
        dtype_counts[dtype] = dtype_counts.get(dtype, 0) + 1
        tensors.append(
            {
                "name": name,
                "dtype": dtype,
                "shape": shape,
                "num_elements": num_elements,
                "nbytes": nbytes,
                "data_offsets": [start, end],
            }
        )

    return {
        "file": str(path),
        "file_size_bytes": file_size,
        "format": "safetensors",
        "container_safety": {
            "data_only": True,
            "executable_code_risk": "none_in_container",
            "note": "Header is pure JSON and payload is raw tensor bytes. Does not inspect model behaviour.",
        },
        "header_bytes": header_len,
        "metadata": metadata or {},
        "tensor_count": len(tensors),
        "total_parameters": total_params,
        "total_tensor_bytes": total_tensor_bytes,
        "dtype_counts": dtype_counts,
        "tensors": tensors,
    }


def _read_gguf_string(fh: BinaryIO) -> str:
    length = struct.unpack("<Q", _read_exact(fh, 8))[0]
    if length > MAX_GGUF_STRING_BYTES:
        raise InspectionError(f"GGUF string exceeds safety cap: {length} bytes")
    raw = _read_exact(fh, length)
    return raw.decode("utf-8", errors="replace")


def _read_gguf_value(fh: BinaryIO, value_type: int) -> Any:
    if value_type in GGUF_SCALAR_STRUCT:
        fmt = GGUF_SCALAR_STRUCT[value_type]
        return struct.unpack(fmt, _read_exact(fh, struct.calcsize(fmt)))[0]
    if value_type == 8:
        return _read_gguf_string(fh)
    if value_type == 9:
        item_type = struct.unpack("<I", _read_exact(fh, 4))[0]
        count = struct.unpack("<Q", _read_exact(fh, 8))[0]
        preview: list[Any] = []
        if item_type in GGUF_SCALAR_STRUCT:
            fmt = GGUF_SCALAR_STRUCT[item_type]
            item_size = struct.calcsize(fmt)
            to_read = min(count, MAX_ARRAY_PREVIEW)
            for _ in range(to_read):
                preview.append(struct.unpack(fmt, _read_exact(fh, item_size))[0])
            remaining = count - to_read
            if remaining > 0:
                fh.seek(remaining * item_size, 1)
        elif item_type == 8:
            for idx in range(count):
                s = _read_gguf_string(fh)
                if idx < MAX_ARRAY_PREVIEW:
                    preview.append(s)
        else:
            for idx in range(count):
                v = _read_gguf_value(fh, item_type)
                if idx < MAX_ARRAY_PREVIEW:
                    preview.append(v)
        if count <= MAX_ARRAY_PREVIEW:
            return preview
        return {
            "type": "array",
            "item_type": GGUF_VALUE_TYPES.get(item_type, f"UNKNOWN({item_type})"),
            "length": count,
            "sample": preview,
        }
    raise InspectionError(f"Unsupported GGUF value type: {value_type}")


def inspect_gguf(path: Path) -> dict[str, Any]:
    """Parse a GGUF v2/v3 binary header, metadata table and tensor directory."""
    file_size = path.stat().st_size
    with path.open("rb") as fh:
        magic = _read_exact(fh, 4)
        if magic != b"GGUF":
            raise InspectionError(f"Invalid GGUF magic bytes: {magic!r}")
        version, tensor_count, kv_count = struct.unpack("<IQQ", _read_exact(fh, 20))
        if version not in (2, 3):
            raise InspectionError(f"Unsupported GGUF version: {version}")

        metadata: dict[str, Any] = {}
        for _ in range(kv_count):
            key = _read_gguf_string(fh)
            value_type = struct.unpack("<I", _read_exact(fh, 4))[0]
            metadata[key] = _read_gguf_value(fh, value_type)

        tensors: list[dict[str, Any]] = []
        dtype_counts: dict[str, int] = {}
        total_params = 0
        for _ in range(tensor_count):
            name = _read_gguf_string(fh)
            n_dims = struct.unpack("<I", _read_exact(fh, 4))[0]
            dims = list(struct.unpack(f"<{n_dims}Q", _read_exact(fh, 8 * n_dims))) if n_dims else []
            ggml_type_id, offset = struct.unpack("<IQ", _read_exact(fh, 12))
            dtype = GGML_TYPES.get(ggml_type_id, f"UNKNOWN({ggml_type_id})")
            num_elements = math.prod(dims) if dims else 1
            total_params += num_elements
            dtype_counts[dtype] = dtype_counts.get(dtype, 0) + 1
            tensors.append(
                {
                    "name": name,
                    "dtype": dtype,
                    "shape": dims,
                    "num_elements": num_elements,
                    "offset": offset,
                }
            )
        header_end = fh.tell()

    highlights = {
        k: metadata[k]
        for k in (
            "general.architecture",
            "general.name",
            "general.license",
            "general.quantization_version",
            "tokenizer.chat_template",
        )
        if k in metadata
    }

    return {
        "file": str(path),
        "file_size_bytes": file_size,
        "format": "gguf",
        "gguf_version": version,
        "container_safety": {
            "data_only": True,
            "executable_code_risk": "none_in_container",
            "note": "GGUF stores typed key-value metadata and raw tensor blocks. Does not inspect model behaviour.",
        },
        "header_bytes": header_end,
        "highlights": highlights,
        "metadata": metadata,
        "tensor_count": len(tensors),
        "total_parameters": total_params,
        "dtype_counts": dtype_counts,
        "tensors": tensors,
    }


def inspect_model_file(path: Path, include_sha256: bool = True) -> dict[str, Any]:
    """Inspect a local model file safely without loading weights into RAM or executing code."""
    if not path.is_file():
        raise InspectionError(f"File not found: {path}")

    fmt = detect_format(path)
    if fmt == "safetensors":
        report = inspect_safetensors(path)
    elif fmt == "gguf":
        report = inspect_gguf(path)
    elif fmt in ("pickle_raw", "pickle_zip"):
        report = {
            "file": str(path),
            "file_size_bytes": path.stat().st_size,
            "format": fmt,
            "container_safety": {
                "data_only": False,
                "executable_code_risk": "high_pickle_arbitrary_code_execution",
                "note": "Refused to unpickle. Prefer safetensors or GGUF checkpoints from trusted publishers.",
            },
        }
    else:
        raise InspectionError(f"Unrecognised or unsupported weight file format for {path.name}")

    if include_sha256:
        report["sha256"] = sha256_file(path)
    return report


def _pack_gguf_str(text: str) -> bytes:
    encoded = text.encode("utf-8")
    return struct.pack("<Q", len(encoded)) + encoded


def make_demo_fixtures(out_dir: Path) -> dict[str, Path]:
    """Create tiny, valid offline fixtures (safetensors, GGUF v3, and a harmless pickle stub)."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Valid tiny safetensors file (2 tensors: 12 F32 + 4 F16 = 16 parameters)
    embed_bytes = struct.pack("<12f", *[round(0.1 * i - 0.5, 4) for i in range(12)])
    bias_bytes = struct.pack("<4e", 0.0, 0.25, -0.25, 0.5)
    st_header_obj = {
        "__metadata__": {
            "format": "pt",
            "model_name": "digital-veil-tiny-fixture",
            "licence": "MIT",
            "note": "Fictional 16-parameter fixture for offline header inspection.",
        },
        "embed.weight": {
            "dtype": "F32",
            "shape": [4, 3],
            "data_offsets": [0, len(embed_bytes)],
        },
        "lm_head.bias": {
            "dtype": "F16",
            "shape": [4],
            "data_offsets": [len(embed_bytes), len(embed_bytes) + len(bias_bytes)],
        },
    }
    st_header_bytes = json.dumps(st_header_obj, separators=(",", ":")).encode("utf-8")
    st_path = out_dir / "tiny_demo.safetensors"
    st_path.write_bytes(struct.pack("<Q", len(st_header_bytes)) + st_header_bytes + embed_bytes + bias_bytes)

    # 2. Valid tiny GGUF v3 file (5 metadata keys, 2 tensor descriptors)
    kv_entries = [
        (_pack_gguf_str("general.architecture"), struct.pack("<I", 8), _pack_gguf_str("tiny-demo")),
        (_pack_gguf_str("general.name"), struct.pack("<I", 8), _pack_gguf_str("Digital Veil Tiny Fixture")),
        (_pack_gguf_str("general.license"), struct.pack("<I", 8), _pack_gguf_str("MIT")),
        (_pack_gguf_str("tiny-demo.context_length"), struct.pack("<I", 4), struct.pack("<I", 2048)),
        (
            _pack_gguf_str("tokenizer.chat_template"),
            struct.pack("<I", 8),
            _pack_gguf_str("{% for m in messages %}{{ m.role }}: {{ m.content }}\n{% endfor %}"),
        ),
        (
            _pack_gguf_str("tokenizer.ggml.tokens"),
            struct.pack("<I", 9),
            struct.pack("<IQ", 8, 3) + _pack_gguf_str("<bos>") + _pack_gguf_str("lamp") + _pack_gguf_str("café"),
        ),
    ]
    tensor_entries = [
        # token_embd.weight: [4, 3] F16 (type 1), offset 0
        _pack_gguf_str("token_embd.weight") + struct.pack("<I2QIQ", 2, 4, 3, 1, 0),
        # output.weight: [4, 3] Q4_K (type 12), offset 32
        _pack_gguf_str("output.weight") + struct.pack("<I2QIQ", 2, 4, 3, 12, 32),
    ]
    gguf_buf = bytearray()
    gguf_buf.extend(b"GGUF")
    gguf_buf.extend(struct.pack("<IQQ", 3, len(tensor_entries), len(kv_entries)))
    for k, vtype, vbytes in kv_entries:
        gguf_buf.extend(k)
        gguf_buf.extend(vtype)
        gguf_buf.extend(vbytes)
    for t in tensor_entries:
        gguf_buf.extend(t)
    # Pad alignment + tiny dummy payload bytes
    gguf_buf.extend(b"\x00" * 64)
    gguf_path = out_dir / "tiny_demo.gguf"
    gguf_path.write_bytes(bytes(gguf_buf))

    # 3. Harmless stub mimicking a raw pickle protocol 4 header (contains only empty dict opcode)
    pickle_path = out_dir / "suspicious_demo.pt"
    pickle_path.write_bytes(b"\x80\x04}\x94.")

    return {
        "safetensors": st_path,
        "gguf": gguf_path,
        "pickle": pickle_path,
    }


def _print_human_report(report: dict[str, Any]) -> None:
    print(f"File:       {report['file']} ({report['file_size_bytes']:,} bytes)")
    print(f"Format:     {report['format']}")
    if "sha256" in report:
        print(f"SHA-256:    {report['sha256']}")
    safety = report["container_safety"]
    print(f"Data-only:  {safety['data_only']} ({safety['executable_code_risk']})")
    print(f"Note:       {safety['note']}")

    if not safety["data_only"]:
        return

    print(f"Tensors:    {report['tensor_count']} ({report['total_parameters']:,} parameters)")
    print(f"Dtypes:     {report['dtype_counts']}")

    meta = report.get("highlights") or report.get("metadata") or {}
    if meta:
        print("Metadata:")
        for key, value in meta.items():
            text = json.dumps(value, ensure_ascii=False)
            if len(text) > 100:
                text = text[:97] + "..."
            print(f"  - {key}: {text}")

    print("Tensor sample (up to 10):")
    for t in report["tensors"][:10]:
        print(f"  - {t['name']}: shape={t['shape']} dtype={t['dtype']} elements={t['num_elements']:,}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect open-weight model headers (safetensors / GGUF) without loading weights or executing code."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_make = sub.add_parser("make-fixtures", help="Create tiny offline fixture files in a directory.")
    p_make.add_argument("out_dir", nargs="?", default="fixtures", help="Output directory (default: fixtures)")

    p_inspect = sub.add_parser("inspect", help="Inspect a model file header, metadata and tensor table.")
    p_inspect.add_argument("file", help="Path to .safetensors, .gguf, or .pt/.bin file")
    p_inspect.add_argument("--json", action="store_true", help="Print full report as JSON")
    p_inspect.add_argument("--no-hash", action="store_true", help="Skip SHA-256 hashing for faster header-only peek")

    p_verify = sub.add_parser("verify", help="Verify a file's SHA-256 digest against an expected hex string.")
    p_verify.add_argument("file", help="Path to model file")
    p_verify.add_argument("--sha256", required=True, help="Expected 64-character SHA-256 hex digest")

    args = parser.parse_args(argv)

    if args.command == "make-fixtures":
        created = make_demo_fixtures(Path(args.out_dir))
        for label, path in created.items():
            print(f"{label:12s} {path} ({path.stat().st_size} bytes)")
        return 0

    if args.command == "inspect":
        try:
            report = inspect_model_file(Path(args.file), include_sha256=not args.no_hash)
        except InspectionError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            _print_human_report(report)
        return 0 if report["container_safety"]["data_only"] else 3

    if args.command == "verify":
        target = Path(args.file)
        if not target.is_file():
            print(f"ERROR: File not found: {target}", file=sys.stderr)
            return 2
        actual = sha256_file(target)
        expected = args.sha256.strip().lower()
        if actual == expected:
            print(f"OK: {target.name} matches SHA-256 {actual}")
            return 0
        print(f"MISMATCH: expected {expected}, got {actual}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
