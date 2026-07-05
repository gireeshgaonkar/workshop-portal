from aws_cdk import (
    Stack,
    aws_synthetics as synthetics,
    aws_s3 as s3,
    aws_iam as iam,
    Duration
)
from constructs import Construct

class CanaryMonitoringStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, target_url: str = None, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1. Create S3 Bucket for Canary Artifacts (Screenshots, Logs)
        artifact_bucket = s3.Bucket(
            self, "CanaryArtifactsBucket",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL
        )

        # 2. IAM Role for Canary Execution
        canary_role = iam.Role(
            self, "CanaryExecutionRole",
            assumed_by=iam.CompositePrincipal(
                iam.ServicePrincipal("synthetics.amazonaws.com"),
                iam.ServicePrincipal("lambda.amazonaws.com")
            )
        )
        
        # Grant permissions to write artifacts to S3 and write CloudWatch logs/metrics
        artifact_bucket.grant_write(canary_role)
        
        canary_role.add_to_policy(iam.PolicyStatement(
            actions=["cloudwatch:PutMetricData"],
            resources=["*"],
            conditions={"StringEquals": {"cloudwatch:namespace": "CloudWatchSynthetics"}}
        ))
        
        canary_role.add_to_policy(iam.PolicyStatement(
            actions=["logs:CreateLogStream", "logs:PutLogEvents", "logs:CreateLogGroup"],
            resources=["arn:aws:logs:*:*:log-group:/aws/lambda/cwsyn-*"]
        ))

        # 3. Create the Synthetics Canary
        env_vars = {}
        if target_url:
            env_vars["TARGET_URL"] = target_url

        synthetics.Canary(
            self, "PublicWebsiteCanary",
            canary_name="ui-health-canary",
            runtime=synthetics.Runtime.SYNTHETICS_NODEJS_PUPPETEER_9_1,
            test=synthetics.Test.custom(
                code=synthetics.Code.from_asset("tutorials/07-cloudwatch-synthetics"),
                handler="canary.handler"
            ),
            schedule=synthetics.Schedule.rate(Duration.minutes(5)),
            artifacts_bucket_location=synthetics.ArtifactsBucketLocation(
                bucket=artifact_bucket
            ),
            role=canary_role,
            environment_variables=env_vars if env_vars else None
        )
