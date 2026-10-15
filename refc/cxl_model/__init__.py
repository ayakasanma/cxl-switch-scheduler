"""Independent Python reference models for the CXL scheduler (Spec v1.0).

The models are written from the approved cycle-level contract in specs/CXL_SPEC.md, not from the
RTL. Only the abstract per-source FIFO exists so far; policy models are added by later milestones.
"""

from .common_ctrl_model import (
    NO_CANDIDATE,
    Candidate,
    CommonCtrlModel,
    CtrlEdge,
    CtrlView,
    Delivery,
    Grant,
    HoldEdge,
    Offer,
    OutHoldModel,
)
from .fcfs_model import MAX_OUTSTANDING_AGE, FcfsEdge, FcfsEntry, FcfsSwitchModel
from .rr_model import (
    RR_QUANTUM_PRIMARY,
    RR_QUANTUM_SUPPLEMENTARY,
    RrEdge,
    RrSwitchModel,
    Turn,
    TurnRecord,
)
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
    "NO_CANDIDATE",
    "Candidate",
    "CommonCtrlModel",
    "CtrlEdge",
    "CtrlView",
    "Delivery",
    "Grant",
    "HoldEdge",
    "Offer",
    "OutHoldModel",
    "MAX_OUTSTANDING_AGE",
    "FcfsEdge",
    "FcfsEntry",
    "FcfsSwitchModel",
    "RR_QUANTUM_PRIMARY",
    "RR_QUANTUM_SUPPLEMENTARY",
    "RrEdge",
    "RrSwitchModel",
    "Turn",
    "TurnRecord",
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
