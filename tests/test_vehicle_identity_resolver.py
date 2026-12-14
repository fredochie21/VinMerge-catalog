"""CI-discovered wrapper for the task-scoped vehicle identity regression suite."""
# The source tests remain colocated with the evidence records; this wrapper keeps them in root pytest discovery.
# Position-9 semantics are manufacturer/market-specific; Mercedes type codes may include it.
import sys
from pathlib import Path

IDENTITY_DIR = (
    Path(__file__).resolve().parents[1]
    / "enrichment/research/agent-inbox/task-chatgpt-20261213T073000Z-c01313/vehicle-identity"
)
sys.path.insert(0, str(IDENTITY_DIR))

from test_identity_resolver import VehicleIdentityResolverTests


class TestVehicleIdentityResolver(VehicleIdentityResolverTests):
    """Expose the task-scoped unittest cases to the repository pytest suite."""
