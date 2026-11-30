"""VCCS reference model: a physics-bounded cognitive substrate.

Public surface:

    from vccs import VCCSKernel, VirtualCrystal, ExcitationCone, Guardian
    from vccs import ConsolidationBuffer, InvariantMemory, CommitPolicy, Vec3
"""

from .crystal import VirtualCrystal
from .excitation_cone import ExcitationCone
from .guardian import Guardian
from .kernel import VCCSKernel
from .memory import ConsolidationBuffer, InvariantMemory
from .types import (
    MAX_ACTIVE,
    CommitPolicy,
    EdgeCandidate,
    EdgeRecord,
    Snapshot,
    Vec3,
)

__all__ = [
    "VCCSKernel",
    "VirtualCrystal",
    "ExcitationCone",
    "Guardian",
    "ConsolidationBuffer",
    "InvariantMemory",
    "CommitPolicy",
    "EdgeCandidate",
    "EdgeRecord",
    "Snapshot",
    "Vec3",
    "MAX_ACTIVE",
]

__version__ = "1.0.0"