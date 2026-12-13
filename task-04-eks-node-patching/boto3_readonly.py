"""Optional read-only EKS managed-node-group inspection adapter.

This module accepts an injected boto3 EKS client, so tests need no AWS SDK or account.
It deliberately exposes no update/patch API and never changes a cluster.
"""

def describe_node_group(eks_client, cluster_name: str, nodegroup_name: str) -> dict:
    if not cluster_name or not nodegroup_name:
        raise ValueError("cluster_name and nodegroup_name are required")
    response = eks_client.describe_nodegroup(clusterName=cluster_name, nodegroupName=nodegroup_name)
    group = response["nodegroup"]
    health = group.get("health", {})
    return {
        "cluster": group["clusterName"],
        "nodegroup": group["nodegroupName"],
        "status": group.get("status", "UNKNOWN"),
        "desired_size": group.get("scalingConfig", {}).get("desiredSize"),
        "health_issues": [issue.get("code", "UNKNOWN") for issue in health.get("issues", [])],
        "planned_action": "inspect only; create a reviewed replacement plan before any change",
        "mutated": False,
    }
