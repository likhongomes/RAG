# AWS Landing Zone (ALZ) – GitLab Pipeline Staged Deployment

## 1. Purpose

This standard operating procedure (SOP) outlines how to stage and deploy AWS Landing Zone (ALZ) infrastructure changes through GitLab CI/CD pipelines. Progressive deployment minimizes operational risks, service disruptions, and unintended configuration changes.

## 2. Scope

- AWS CloudFormation and AWS CDK infrastructure changes.
- AWS Organizations and account-level configurations.
- Security guardrails, AWS Config rules and automated remediation.
- IAM roles and policies.
- Centralized logging and monitoring.
- Landing Zone upgrades and automated regression testing.

## 3. Deployment strategy

```mermaid
flowchart TD
 A[Merge request and approval] --> B[Pipeline validation]
 B --> C[Test account deployment]
 C --> D[Regression testing]
 D --> E[Non-production pilot]
 E --> F[Remaining non-production accounts]
 F --> G[Production approval]
 G --> H[Production pilot and regression]
 H --> I[Remaining production batches]
 I --> J[Final regression and sign-off]
```

Each stage must satisfy its validation criteria before proceeding.

## 4. Prerequisites

| Requirement | Description |
|---|---|
| GitLab access | Permissions to execute deployment pipelines |
| AWS access | Authorized deployment roles and cross-account permissions |
| Merge request | Reviewed and approved infrastructure changes |
| Change request | Approved change management ticket, where required |
| Deployment window | Confirmed implementation window |
| Target accounts | Validated account IDs, OUs and regions |
| Rollback plan | Previous stable release and recovery procedure identified |
| GitLab runners | Available and operational runners |
| Regression tests | Updated automated test suite |
| Communications | Relevant stakeholders notified |

## 5. Staging the ALZ deployment

### 5.1. Prepare the release

1. Navigate to the ALZ repository in GitLab.
2. Verify that associated merge requests have been approved and merged.
3. Review changes since the last successful deployment.
4. Verify account configuration files reflect the intended deployment scope.
5. Create a release tag if required.
6. Record the commit SHA, release version and change request number.

### 5.2. Initiate the GitLab pipeline

1. Navigate to **Build → Pipelines**.
2. Select **New pipeline** (or **Run pipeline**, depending on GitLab version).
3. Select the appropriate release branch or tag.
4. Populate the required pipeline variables.

| Variable | Example value | Description |
|---|---|---|
| `DEPLOYMENT_STAGE` | `stage_1` | Target deployment stage |
| `TARGET_ENVIRONMENT` | `nonprod` | Target environment |
| `TARGET_ACCOUNTS` | `123456789012` | Approved account IDs |
| `AWS_REGION` | `us-east-1` | Target region |
| `CHANGE_REQUEST` | `CHG0012345` | Associated change ticket |
| `RUN_REGRESSION` | `true` | Enable regression testing |
| `DRY_RUN` | `true` | Preview changes, if implemented |

These variables are illustrative. Verify the actual repository configuration. A dry-run pipeline must not be treated as a completed deployment.

5. Verify the selected ref and variables.
6. Select **Run pipeline**.

### 5.3. Validate the pipeline

Ensure mandatory validation jobs complete successfully:

- Code linting and syntax validation.
- CDK synthesis and CloudFormation template validation.
- Infrastructure security scanning.
- AWS account and region validation.
- CloudFormation change set or CDK diff generation.
- IAM permission validation.

Review unexpected resource deletions, replacements, IAM permission changes and shared infrastructure modifications. Do not proceed if mandatory validation fails.

## 6. Execute the staged deployment

Illustrative distribution for an enterprise environment of 300 AWS accounts:

| Stage | Account group | Example count |
|---|---|---:|
| 1 | Test accounts | 5 |
| 2 | Non-production pilot | 15 |
| 3 | Remaining non-production | 80 |
| 4 | Production pilot | 20 |
| 5 | Remaining production | 180 |

Actual distribution depends on account criticality, OUs and infrastructure dependencies.

### 6.1. Stage 1 – Test accounts

1. Locate the Stage 1 deployment job.
2. Confirm the target account list.
3. Select the manual execution button.
4. Monitor GitLab job logs and CloudFormation stack events.
5. Wait for targeted stacks to reach a successful terminal state.
6. Execute post-deployment regression testing.
7. Review and document results.

**Exit criteria:** All mandatory regression tests pass and no unexpected infrastructure changes are identified.

### 6.2. Stage 2 – Non-production pilot

Deploy the same release to representative non-production accounts across different application configurations and OUs. Monitor CloudFormation, AWS Config compliance, centralized logging, IAM and application availability.

**Exit criteria:** No critical deployment failures, security regressions or application disruptions.

### 6.3. Stage 3 – Remaining non-production

Deploy remaining non-production accounts in controlled batches to minimize API throttling, concurrency issues and operational impact. Review deployment and regression results before approving production deployment.

### 6.4. Stage 4 – Production pilot

Obtain production approvals. Select representative production accounts, execute deployment and monitor affected environments throughout the agreed observation period.

**Exit criteria:** No critical alerts, application disruptions or unexpected compliance violations.

### 6.5. Stage 5 – Remaining production

Following successful pilot validation, initiate remaining production jobs. Monitor progress and execute regression tests after each batch. Suspend subsequent batches if a critical issue is identified.

Organization-wide changes, such as SCP modifications or shared networking changes, require separate impact analysis because effects may extend beyond the selected accounts.

## 7. Post-deployment regression testing

| Component | Validation |
|---|---|
| CloudFormation | Stack status and resource configuration |
| AWS Config | Rule availability and compliance evaluation |
| Automated remediation | Execution and permissions |
| IAM | Cross-account role assumption and access policies |
| SCPs | Expected allowed and denied operations |
| S3 | Bucket policies, encryption and public access restrictions |
| CloudTrail | Audit event delivery |
| Kinesis Firehose | Centralized log delivery |
| Splunk | Log ingestion and availability |
| CloudWatch | Alarm status and monitoring functionality |
| Networking | Connectivity, DNS and routing |
| Security services | Expected controls remain enabled |

Execute tests in parallel where possible while respecting AWS service quotas. Retain test results as GitLab pipeline artifacts.

## 8. Pipeline monitoring

| Service | Monitoring activity |
|---|---|
| GitLab | Pipeline execution, job status and logs |
| CloudFormation | Stack events and failures |
| CloudFormation StackSets | Account-level operation status, if applicable |
| CloudWatch | Alarms, metrics and errors |
| AWS Config | Compliance changes |
| Splunk | Infrastructure and application errors |
| AWS Health | Service disruptions |

The deployment engineer monitors the pipeline until deployment and validation jobs have completed.

## 9. Failure handling and rollback

Suspend subsequent stages when deployment or regression tests fail.

| Failure | Recommended action |
|---|---|
| Runner unavailable | Verify runner availability and configuration |
| IAM access denied | Review deployment role and trust policies |
| CloudFormation failure | Investigate stack events and failed resources |
| API throttling | Reduce concurrency |
| Stack rollback failure | Investigate failed resources before continuing rollback |
| Regression failure | Determine whether the release introduced the failure |
| Incorrect account configuration | Correct configuration and repeat validation |
| Unexpected compliance violation | Suspend rollout and investigate controls |

### 9.1. Rollback procedure

1. Prevent subsequent batches from executing. Safely stop or cancel affected operations where supported.
2. Identify affected accounts, regions and resources.
3. Notify Cloud Engineering and stakeholders.
4. Identify the last known stable ALZ release.
5. Review CloudFormation rollback status and current infrastructure state.
6. Generate and review a recovery change set using the previous stable configuration, where appropriate.
7. Obtain required rollback approval.
8. Execute recovery deployment against affected accounts.
9. Rerun regression tests.
10. Document incident and recovery results in the change request.

Do not automatically redeploy a previous release following irreversible resource modifications, data deletion or incompatible migrations.

## 10. GitLab pipeline configuration example

```yaml
workflow:
  rules:
    - if: '$CI_COMMIT_TAG && $CI_COMMIT_REF_PROTECTED == "true"'
    - when: never

stages:
  - validate
  - test_deploy
  - test_regression
  - nonprod_deploy
  - nonprod_regression
  - prod_pilot
  - pilot_regression
  - prod_deploy
  - final_regression

default:
  interruptible: false

.deploy:
  resource_group: alz-deployment
  when: manual
  allow_failure: false

validate:
  stage: validate
  script:
    - ./scripts/validate.sh

deploy_test:
  extends: .deploy
  stage: test_deploy
  environment:
    name: test
  script:
    - ./scripts/deploy.sh test

regression_test:
  stage: test_regression
  script:
    - ./scripts/regression.sh test

deploy_nonprod:
  extends: .deploy
  stage: nonprod_deploy
  environment:
    name: nonproduction
  script:
    - ./scripts/deploy.sh nonproduction

regression_nonprod:
  stage: nonprod_regression
  script:
    - ./scripts/regression.sh nonproduction

deploy_prod_pilot:
  extends: .deploy
  stage: prod_pilot
  environment:
    name: production-pilot
  script:
    - ./scripts/deploy.sh production-pilot

regression_prod_pilot:
  stage: pilot_regression
  script:
    - ./scripts/regression.sh production-pilot

deploy_production:
  extends: .deploy
  stage: prod_deploy
  environment:
    name: production
  script:
    - ./scripts/deploy.sh production

regression_production:
  stage: final_regression
  script:
    - ./scripts/regression.sh production
```

This simplified release pipeline uses protected tags consistently for all jobs. The scripts must implement account selection, pilot and batch-level validation, AWS authentication, artifact generation and failure handling. The example has not been tested against the internal repository.

### 10.1. Recommended GitLab settings

| Setting | Purpose |
|---|---|
| Protected branches and tags | Prevent unauthorized releases |
| Protected environments | Restrict production deployment access |
| Deployment approvals | Enforce approval requirements |
| Resource groups | Serialize deployment jobs |
| Protected CI/CD variables | Secure deployment configuration |
| Prevent outdated deployment jobs | Reduce stale deployment risk |
| Deployment freeze windows | Support restricted change periods |
| Pipeline artifacts | Retain deployment and regression results |

Resource groups serialize individual jobs, not entire releases. Implement release-level locking to prevent different pipelines from interleaving stages. Configure freeze-window enforcement and approvals as appropriate for the GitLab instance.

## 11. Deployment completion checklist

- [ ] All targeted AWS accounts successfully deployed.
- [ ] All mandatory regression tests passed.
- [ ] No unexpected CloudFormation stack failures.
- [ ] No new critical security or compliance violations.
- [ ] Centralized logging and monitoring operational.
- [ ] No unresolved application disruptions.
- [ ] Deployment logs and test artifacts retained.
- [ ] Release version and commit SHA documented.
- [ ] Stakeholders notified of deployment completion.
- [ ] Change management ticket updated and closed.

## 12. Roles and responsibilities

| Role | Responsibility |
|---|---|
| Deployment Engineer | Execute, monitor and validate deployments |
| Cloud Engineering Lead | Review release scope and approve progression |
| Security Engineering | Validate security and compliance changes |
| Application Owners | Confirm application functionality |
| Change Manager | Coordinate change approvals and closure |
| On-call Engineer | Respond to deployment incidents |

## 13. References

- [GitLab – Deployment Safety](https://docs.gitlab.com/ci/environments/deployment_safety/)
- [GitLab – Protected Environments](https://docs.gitlab.com/ci/environments/protected_environments/)
- [GitLab – Resource Groups](https://docs.gitlab.com/ci/resource_groups/)

---

**Documentation assumptions:** The internal repository, pipeline configuration, account groupings and approval processes were not provided. Stage names, account distribution, variables and scripts are proposed examples rather than verified internal procedures.
