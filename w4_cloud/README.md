# Week 4 · Deploying beyond a laptop

| Data class | Where it may run | This repo |
|---|---|---|
| Restricted personal data, CII | On-prem GPUs or a local Tier IV data centre | `helm/fde-api` with network policy, no internet egress |
| Confidential | On-prem, or approved cloud with a data-processing agreement | Helm on-prem, or Terraform + Helm in cloud |
| Internal, public | Approved cloud | `terraform/` (AWS VPC, private EKS, immutable ECR) + Helm |

Steps: build and push the image by digest; create the secret from your vault; `helm install fde-api ./helm/fde-api`;
point the gateway at the model servers; run the eval gate against the deployed endpoint before go-live.
Managed model services (for example Amazon Bedrock or Azure AI Foundry) can sit behind the same gateway for
non-restricted classes. The Terraform and Helm files are scaffolds: review module versions on the day.
