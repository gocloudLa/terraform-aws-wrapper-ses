"""Assigns (or removes) the default configuration set of an SES identity.

Invoked by the aws_lambda_invocation resource with lifecycle_scope = "CRUD".
Terraform adds the "tf" key with the action: create, update or delete.
"""
import boto3

ses = boto3.client("sesv2")


def handler(event, context):
    identity = event["identity"]
    configuration_set = event["configuration_set"]
    action = event.get("tf", {}).get("action", "create")

    if action == "delete":
        current = ses.get_email_identity(EmailIdentity=identity).get("ConfigurationSetName")
        # Only unassign it if nobody changed the default to another configuration set.
        if current == configuration_set:
            ses.put_email_identity_configuration_set_attributes(EmailIdentity=identity)
            print(f"Removed default configuration set {configuration_set} from {identity}")
        else:
            print(f"Default configuration set of {identity} is {current}, nothing to remove")
        return {"identity": identity, "configuration_set": None}

    ses.put_email_identity_configuration_set_attributes(
        EmailIdentity=identity,
        ConfigurationSetName=configuration_set,
    )
    print(f"Assigned default configuration set {configuration_set} to {identity}")
    return {"identity": identity, "configuration_set": configuration_set}
