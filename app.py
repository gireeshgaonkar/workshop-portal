#!/usr/bin/env python3
import os
import importlib.util
import aws_cdk as cdk

app = cdk.App()

tutorials_dir = os.path.join(os.path.dirname(__file__), "tutorials", "07-cloudwatch-synthetics")

# ── Stack 1: Website Hosting (S3 Static Site) ──
website_spec = importlib.util.spec_from_file_location(
    "website_stack",
    os.path.join(tutorials_dir, "website_stack.py")
)
if website_spec and website_spec.loader:
    website_module = importlib.util.module_from_spec(website_spec)
    website_spec.loader.exec_module(website_module)
    website_module.WebsiteHostingStack(
        app, "WebsiteHostingStack",
        description="Workshop Portal - S3 Static Website Hosting"
    )

# ── Stack 2: Canary Monitoring ──
canary_spec = importlib.util.spec_from_file_location(
    "canary_cdk",
    os.path.join(tutorials_dir, "canary_cdk.py")
)
if canary_spec and canary_spec.loader:
    canary_module = importlib.util.module_from_spec(canary_spec)
    canary_spec.loader.exec_module(canary_module)
    target_url = app.node.try_get_context("targetUrl") or os.environ.get("TARGET_URL")
    canary_module.CanaryMonitoringStack(
        app, "CanaryMonitoringStack",
        target_url=target_url,
        description="Active Monitoring & UI Canary Lab Stack"
    )

app.synth()
