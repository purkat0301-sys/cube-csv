"""Compare cargo CBM with a dry-container planning capacity."""
from __future__ import annotations

import csv
import io
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .capacities import CAPACITIES, normalize_type

ALIASES = {
    "container": ("container", "container_id", "cntr", "unit_no", "box", "id"),
    "type": ("type", "container_type", "box_type", "equipment", "iso_type"),
    "cbm": ("cbm", "m3", "volume", "volume_cbm", "cube"),
    "length": ("length", "l", "len"),
    "width": ("width", "w"),
    "height": ("height", "h", "ht"),
    "pieces": ("pieces", "pcs", "qty", "packages"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    container: str
    message: str

    def line(self) -> str:
        who = self.container or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...]) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def cbm_from_cm(length: Decimal, width: Decimal, height: Decimal, pieces: Decimal) -> Decimal:
    return (length * width * height * pieces) / Decimal("1000000")


def audit(
    path: Path,
    *,
    default_type: str | None = None,
    usable: Decimal = Decimal("0.85"),
    capacity: Decimal | None = None,
) -> tuple[list[Finding], dict]:
    if usable <= 0 or usable > 1:
        raise ValueError("usable must be between 0 exclusive and 1 inclusive")
    if capacity is not None and capacity <= 0:
        raise ValueError("capacity must be a positive number of cubic metres")
    if default_type is not None:
        mapped = normalize_type(default_type)
        if mapped is None:
            raise ValueError(f"unknown container type: {default_type!r}")
        default_type = mapped
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_id = _col(headers, ALIASES["container"])
        c_type = _col(headers, ALIASES["type"])
        c_cbm = _col(headers, ALIASES["cbm"])
        c_l = _col(headers, ALIASES["length"])
        c_w = _col(headers, ALIASES["width"])
        c_h = _col(headers, ALIASES["height"])
        c_pcs = _col(headers, ALIASES["pieces"])
        if c_cbm is None and not (c_l and c_w and c_h):
            raise ValueError(f"{path}: need a cbm column, or length, width and height")
        if c_type is None and default_type is None:
            raise ValueError(f"{path}: need a container type column or --type")
        findings: list[Finding] = []
        totals: dict[str, dict] = defaultdict(lambda: {"cbm": Decimal("0"), "type": "", "rows": 0})
        rows = 0
        for i, rec in enumerate(reader, start=1):
            cid = ((rec.get(c_id) or "").strip() if c_id else "") or "shipment"
            rows += 1
            raw_type = (rec.get(c_type) or "").strip() if c_type else ""
            typ = normalize_type(raw_type) if raw_type else default_type
            if typ is None:
                findings.append(Finding("error", "unknown-type", cid, f"row {i}: {raw_type!r} is not a known dry-container type"))
                continue
            try:
                vol = _dec(rec.get(c_cbm) if c_cbm else None)
                length = _dec(rec.get(c_l) if c_l else None)
                width = _dec(rec.get(c_w) if c_w else None)
                height = _dec(rec.get(c_h) if c_h else None)
                pieces = _dec(rec.get(c_pcs) if c_pcs else None) or Decimal("1")
            except ValueError as e:
                findings.append(Finding("error", "bad-number", cid, f"row {i}: {e}"))
                continue
            if vol is None:
                if length is None or width is None or height is None:
                    findings.append(Finding("error", "missing-cbm", cid, f"row {i}: CBM and dimensions are empty"))
                    continue
                if min(length, width, height, pieces) <= 0:
                    findings.append(Finding("error", "bad-dimension", cid, f"row {i}: dimensions and pieces must be positive"))
                    continue
                vol = cbm_from_cm(length, width, height, pieces)
            elif vol < 0:
                findings.append(Finding("error", "bad-cbm", cid, f"row {i}: CBM is negative"))
                continue
            slot = totals[cid]
            if slot["type"] and slot["type"] != typ:
                findings.append(Finding("error", "type-disagree", cid, f"row {i}: type {typ} disagrees with {slot['type']}"))
            slot["type"] = typ
            slot["cbm"] += vol
            slot["rows"] += 1
        for cid, slot in totals.items():
            typ = slot["type"]
            cap = capacity if capacity is not None else CAPACITIES.get(typ)
            if cap is None:
                continue
            cargo = slot["cbm"]
            pct = (cargo / cap * 100) if cap else Decimal("0")
            if cargo > cap:
                findings.append(
                    Finding(
                        "error",
                        "over-capacity",
                        cid,
                        f"{typ}: cargo {cargo} CBM exceeds planning capacity {cap} CBM ({pct:.1f}%)",
                    )
                )
            elif cargo > cap * usable:
                findings.append(
                    Finding(
                        "warning",
                        "tight-fit",
                        cid,
                        f"{typ}: cargo {cargo} CBM is above {usable:.0%} of planning capacity {cap} CBM ({pct:.1f}%)",
                    )
                )
        summary = {
            "rows": rows,
            "containers": len(totals),
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
