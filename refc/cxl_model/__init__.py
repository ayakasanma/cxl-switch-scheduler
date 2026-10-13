"""Independent Python reference models for the CXL scheduler (Spec v1.0).

The models are written from the approved cycle-level contract in specs/CXL_SPEC.md, not from the
RTL. Only the abstract per-source FIFO exists so far; policy models are added by later milestones.
"""

from .fifo_model import (
    DESC_FIELDS,
    DESC_WIDTH,
    FIFO_DEPTH,
    TS_WIDTH,
    EdgeResult,
    Entry,
    FifoModel,
    FifoView,
    pack_desc,
    unpack_desc,
)

__all__ = [
    "DESC_FIELDS",
    "DESC_WIDTH",
    "FIFO_DEPTH",
    "TS_WIDTH",
    "EdgeResult",
    "Entry",
    "FifoModel",
    "FifoView",
    "pack_desc",
    "unpack_desc",
]
