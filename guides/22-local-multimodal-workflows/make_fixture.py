"""Generate tiny fictional PDFs; no dependencies, no external data."""
from pathlib import Path
import argparse

BILL = (
    "Vendor: Thameside Energy",
    "Date: 2026-01-16",
    "Currency: GBP",
    "- Standing charge: 18.40",
    "- Usage: 130.00",
    "Total: 148.40",
)

def fixture_pdf(*, raster=False, pages=1):
    page_ids = [3 + i for i in range(pages)]
    content_id = pages + 3
    resource_id = pages + 4
    kids = " ".join(f"{n} 0 R" for n in page_ids)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {pages} >>".encode(),
    ]
    resource = f"/XObject << /Im {resource_id} 0 R >>" if raster else f"/Font << /F1 {resource_id} 0 R >>"
    for _ in page_ids:
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 500 500] /Contents {content_id} 0 R /Resources << {resource} >> >>".encode())
    if raster:
        stream = b"q 120 0 0 120 50 50 cm /Im Do Q"
        pixels = b"\xff\x00\x00" * 4
        obj = b"<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Length 12 >>\nstream\n" + pixels + b"\nendstream"
    else:
        stream = ("BT /F1 14 Tf 18 TL 30 460 Td " + " T* ".join(f"({line}) Tj" for line in BILL) + " ET").encode()
        obj = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    objects.extend([f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream", obj])
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for n, value in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{n} 0 obj\n".encode() + value + b"\nendobj\n")
    xref = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(data)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--raster", action="store_true", help="Image-only routing fixture, not an OCR accuracy test")
    args = parser.parse_args()
    with args.output.open("xb") as f:
        f.write(fixture_pdf(raster=args.raster))

