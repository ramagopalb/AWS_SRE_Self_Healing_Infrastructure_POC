"""
Self-Healing Automation Script for AWS Infrastructure.

Detects unhealthy EC2 instances via CloudWatch status checks
and auto-remediates by restarting or replacing failed instances.
"""
import boto3
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

REGION = "eu-west-2"
TAG_FILTER = {"Name": "tag:ManagedBy", "Values": ["terraform"]}


def get_ec2_client():
    return boto3.client("ec2", region_name=REGION)


def get_cloudwatch_client():
    return boto3.client("cloudwatch", region_name=REGION)


def get_unhealthy_instances(ec2):
    """Retrieve instances that have failed status checks."""
    response = ec2.describe_instance_status(
        Filters=[
            {"Name": "instance-status.status", "Values": ["impaired"]},
        ],
        IncludeAllInstances=True,
    )
    unhealthy = []
    for status in response.get("InstanceStatuses", []):
        instance_id = status["InstanceId"]
        instance_status = status["InstanceStatus"]["Status"]
        system_status = status["SystemStatus"]["Status"]
        if instance_status == "impaired" or system_status == "impaired":
            unhealthy.append({
                "instance_id": instance_id,
                "instance_status": instance_status,
                "system_status": system_status,
            })
    return unhealthy


def restart_instance(ec2, instance_id):
    """Attempt to stop and start an unhealthy instance."""
    logger.info(f"Restarting instance: {instance_id}")
    try:
        ec2.stop_instances(InstanceIds=[instance_id])
        waiter = ec2.get_waiter("instance_stopped")
        waiter.wait(InstanceIds=[instance_id])
        logger.info(f"Instance {instance_id} stopped. Starting...")

        ec2.start_instances(InstanceIds=[instance_id])
        waiter = ec2.get_waiter("instance_running")
        waiter.wait(InstanceIds=[instance_id])
        logger.info(f"Instance {instance_id} restarted successfully.")
        return True
    except Exception as e:
        logger.error(f"Failed to restart {instance_id}: {e}")
        return False


def check_and_heal():
    """Main self-healing loop: detect and remediate unhealthy instances."""
    ec2 = get_ec2_client()
    unhealthy = get_unhealthy_instances(ec2)

    if not unhealthy:
        logger.info("All instances are healthy. No action needed.")
        return 0

    logger.warning(f"Found {len(unhealthy)} unhealthy instance(s).")
    failures = 0

    for instance in unhealthy:
        instance_id = instance["instance_id"]
        logger.info(
            f"Instance {instance_id}: "
            f"instance_status={instance['instance_status']}, "
            f"system_status={instance['system_status']}"
        )
        success = restart_instance(ec2, instance_id)
        if not success:
            failures += 1

    if failures:
        logger.error(f"{failures} instance(s) could not be remediated.")
    else:
        logger.info("All unhealthy instances remediated successfully.")

    return failures


if __name__ == "__main__":
    exit_code = check_and_heal()
    sys.exit(exit_code)
