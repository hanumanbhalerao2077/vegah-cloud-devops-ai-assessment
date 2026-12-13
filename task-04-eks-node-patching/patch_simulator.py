"""Safe EKS maintenance state-machine simulation; never calls AWS or Kubernetes."""
from dataclasses import dataclass, field
import logging
import time
from typing import Callable

LOG = logging.getLogger("patch-sim")

@dataclass
class Node:
    name: str
    ready: bool = True
    cordoned: bool = False
    drained: bool = False
    replacement_ready: bool = False
    protected_pods: list[str] = field(default_factory=list)

class MaintenanceError(RuntimeError):
    pass

def recover_node_after_review(node: Node, *, approve: bool = False,
                             healthy_capacity_verified: bool = False) -> dict:
    """Simulate an operator-approved recovery decision; never changes a cluster."""
    if not approve:
        raise PermissionError("recovery requires explicit operator approval")
    if not healthy_capacity_verified:
        raise MaintenanceError("verify repaired node or replacement capacity before uncordoning")
    if not node.cordoned:
        raise MaintenanceError("node is not cordoned; no recovery action is needed")
    node.cordoned = False
    node.drained = False
    return {"node": node.name, "recovered": True, "simulated": True,
            "real_cluster_operation": False}

def maintain_node(node: Node, *, dry_run: bool = True, approve: bool = False,
                  operation: Callable[[Node], None] | None = None,
                  retries: int = 2, timeout_seconds: float = 5.0) -> dict:
    """Plan by default. Mutating behavior only changes an in-memory fake Node."""
    if retries < 0:
        raise ValueError("retries must be zero or greater")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than zero")
    if not dry_run and not approve:
        raise PermissionError("non-dry-run simulation requires explicit approval")
    if not node.ready:
        raise MaintenanceError(f"node {node.name} is not Ready; aborting")
    plan = {"node":node.name,"steps":["check readiness","check workload protection","cordon","drain","replace or patch","verify replacement","uncordon"],"dry_run":dry_run,"real_cluster_operation":False}
    if dry_run:
        LOG.info("dry-run plan for %s", node.name)
        return plan
    if node.protected_pods:
        raise MaintenanceError("protected pods present; review PDB/workload protection before maintenance")
    start = time.monotonic()
    node.cordoned = True
    try:
        node.drained = True
        last_error = None
        for attempt in range(retries + 1):
            if time.monotonic() - start > timeout_seconds:
                raise TimeoutError("maintenance timeout")
            try:
                if operation: operation(node)
                if time.monotonic() - start > timeout_seconds:
                    raise TimeoutError("simulated operation completed after timeout; recovery review required")
                node.replacement_ready = True
                last_error = None
                break
            except TimeoutError:
                raise
            except Exception as error:  # retry only the injected simulation callback
                last_error = error
                LOG.warning("simulated attempt %d failed: %s", attempt + 1, error)
        if last_error: raise MaintenanceError(f"replacement failed after retries: {last_error}")
        if not node.replacement_ready:
            raise MaintenanceError("replacement did not become Ready")
        node.cordoned = False
        node.drained = False
        return {**plan,"completed":True,"attempts":(1 if operation is None else attempt + 1),"simulated":True}
    except Exception:
        # Preserve cordon to avoid scheduling onto a node whose state is uncertain.
        LOG.exception("simulation interrupted; node remains cordoned for operator recovery")
        raise

def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    node = Node("ip-10-0-1-42")
    print(maintain_node(node, dry_run=True))

if __name__ == "__main__": main()
