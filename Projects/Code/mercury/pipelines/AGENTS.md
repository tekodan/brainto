# CI/CD Pipelines

- **Type:** Bitbucket Pipelines configuration

## Notable
- Each microservice has its own pipeline: `<service>/<env>/`
- Secrets managed via Chamber (S3-backed), not Bitbucket vars
- Uses Terraform/OpenTofu for infrastructure
- No central deployment sequencing — each service deploys independently
