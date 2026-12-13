import unittest
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from patch_simulator import Node, maintain_node, MaintenanceError, recover_node_after_review
from boto3_readonly import describe_node_group
from unittest.mock import Mock

class PatchSimulationTests(unittest.TestCase):
    def test_defaults_to_non_mutating_plan(self):
        node = Node("n1")
        result = maintain_node(node)
        self.assertTrue(result["dry_run"])
        self.assertFalse(result["real_cluster_operation"])
        self.assertFalse(node.cordoned)

    def test_simulated_success_reports_one_attempt_and_restores_flags(self):
        node = Node("n1")
        result = maintain_node(node, dry_run=False, approve=True)
        self.assertEqual(result["attempts"], 1)
        self.assertTrue(node.replacement_ready)
        self.assertFalse(node.cordoned)
        self.assertFalse(node.drained)

    def test_invalid_retry_and_timeout_configuration_is_rejected(self):
        with self.assertRaises(ValueError): maintain_node(Node("n1"), retries=-1)
        with self.assertRaises(ValueError): maintain_node(Node("n1"), timeout_seconds=0)

    def test_requires_explicit_approval_for_mutating_simulation(self):
        with self.assertRaises(PermissionError): maintain_node(Node("n1"), dry_run=False)

    def test_retries_transient_failure_and_recovers(self):
        calls = []
        def flaky(node):
            calls.append(1)
            if len(calls) == 1: raise RuntimeError("synthetic transient")
        result = maintain_node(Node("n1"), dry_run=False, approve=True, operation=flaky)
        self.assertTrue(result["completed"])
        self.assertEqual(len(calls), 2)

    def test_protected_workload_aborts_before_cordon(self):
        node = Node("n1", protected_pods=["singleton-db"])
        with self.assertRaises(MaintenanceError): maintain_node(node, dry_run=False, approve=True)
        self.assertFalse(node.cordoned)

    def test_unready_node_aborts(self):
        with self.assertRaises(MaintenanceError): maintain_node(Node("n1", ready=False))

    def test_readonly_eks_adapter_uses_injected_mock(self):
        client = Mock()
        client.describe_nodegroup.return_value = {"nodegroup":{"clusterName":"demo","nodegroupName":"workers","status":"ACTIVE","scalingConfig":{"desiredSize":2},"health":{"issues":[]}}}
        result = describe_node_group(client,"demo","workers")
        self.assertEqual(result["desired_size"],2)
        self.assertFalse(result["mutated"])
        client.describe_nodegroup.assert_called_once_with(clusterName="demo",nodegroupName="workers")

    def test_slow_simulated_operation_times_out_and_leaves_node_cordoned(self):
        node = Node("n1")
        def slow(_node): time.sleep(0.02)
        with self.assertRaises(TimeoutError):
            maintain_node(node, dry_run=False, approve=True, operation=slow, retries=0, timeout_seconds=0.001)
        self.assertTrue(node.cordoned)

    def test_exhausted_retries_leave_node_cordoned(self):
        node = Node("n1")
        def always_fails(_node): raise RuntimeError("synthetic permanent failure")
        with self.assertRaises(MaintenanceError):
            maintain_node(node, dry_run=False, approve=True, operation=always_fails, retries=1)
        self.assertTrue(node.cordoned)
        self.assertTrue(node.drained)

    def test_recovery_requires_approval_and_verified_capacity(self):
        node = Node("n1", cordoned=True, drained=True)
        with self.assertRaises(PermissionError):
            recover_node_after_review(node, healthy_capacity_verified=True)
        with self.assertRaises(MaintenanceError):
            recover_node_after_review(node, approve=True)
        result = recover_node_after_review(node, approve=True, healthy_capacity_verified=True)
        self.assertTrue(result["simulated"])
        self.assertFalse(result["real_cluster_operation"])
        self.assertFalse(node.cordoned)
        self.assertFalse(node.drained)

if __name__ == "__main__": unittest.main(verbosity=2)
