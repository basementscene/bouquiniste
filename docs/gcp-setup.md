# GCP setup

Everything created by hand in the Google Cloud console. It will be moved to Terraform later, using this page as the checklist.

`<project-id>` stands for the real project ID, which is kept out of this repo.

## Project
| Setting | Value |
|---|---|
| Region for all resources | `europe-west1` |
| Billing | Linked, with a monthly budget alert by email |
| APIs enabled by hand | Secret Manager, IAM Service Account Credentials |

A budget alert only sends emails. It does not stop spending.

## Raw bucket
| Setting | Value |
|---|---|
| Name | `<project-id>-raw` |
| Location | Region, `europe-west1` |
| Storage class | Standard |
| Public access prevention | Enforced |
| Access control | Uniform |
| Soft delete | 7 days |
| Object versioning | On |
| Lifecycle rule | Delete an old version once it has 2 newer ones |

## BigQuery datasets
`dev_bronze`, `dev_silver` and `dev_gold`, all in `europe-west1` with no table expiration.

There is one dataset per layer so that access can be granted per layer. The `prod` datasets will be created with Terraform.

## Service account
`bouquiniste-pipeline` is the identity the pipeline runs as.

| Granted on | Role | Why |
|---|---|---|
| Project | BigQuery Job User | Run queries and loads |
| Raw bucket | Storage Object Creator | Add files |
| Raw bucket | Storage Object Viewer | Read files |
| Each dataset | BigQuery Data Editor | Create and change tables |

**It has no keys.** Developers get short-lived access by impersonating it, which needs the Service Account Token Creator role on the service account. Project owners do not have this by default.

## Checks
Run while impersonating the service account:

| Action | Expected |
|---|---|
| Add and read a file in the raw bucket | Allowed |
| Overwrite or delete a file | Refused |
| Change the bucket's settings | Refused |
| Run a query | Allowed |
| Create, read and drop a table in each dataset | Allowed |
| Create a dataset | Refused |

All of these were confirmed on 26 December 2026.
