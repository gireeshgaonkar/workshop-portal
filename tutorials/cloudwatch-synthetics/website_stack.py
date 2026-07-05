from aws_cdk import (
    Stack, CfnOutput, RemovalPolicy,
    aws_s3 as s3,
    aws_s3_deployment as s3deploy,
)
from constructs import Construct

class WebsiteHostingStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # S3 Bucket with Static Website Hosting
        website_bucket = s3.Bucket(
            self, "WorkshopPortalBucket",
            website_index_document="index.html",
            website_error_document="index.html",
            public_read_access=True,
            block_public_access=s3.BlockPublicAccess(
                block_public_acls=False,
                block_public_policy=False,
                ignore_public_acls=False,
                restrict_public_buckets=False
            ),
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # Deploy the built portal (dist/) to S3
        s3deploy.BucketDeployment(
            self, "DeployPortal",
            sources=[s3deploy.Source.asset("dist")],
            destination_bucket=website_bucket
        )

        # Output the website URL
        CfnOutput(self, "PortalURL",
            value=website_bucket.bucket_website_url,
            description="Workshop Portal public URL"
        )
