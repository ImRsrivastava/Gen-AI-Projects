# Deployment, CI/CD & Container Operations Runbook (Category: deployment)

## Scope & Ownership
- **Services Covered:** Jenkins CI/CD pipelines, Docker builds, Amazon ECR registries, AWS ECS / Kubernetes workloads, ALB target groups, Terraform state/apply workflows.
- **Primary Escalation:** DevOps / Release Engineering On-Call.
- **SLA Targets:** Bad release rollback < 5 min; pipeline unblocking < 30 min.

## Severity Matrix
- **SEV-1:** Production service completely down after deploy, data-destructive IaC apply, or ECR/registry outage blocking emergency hotfixes.
- **SEV-2:** Partial task/pod crash loops (`CrashLoopBackOff` / ECS `STOPPED`), ALB `502`/`503` spikes, or stuck deployment circuit breaker.
- **SEV-3:** Flaky CI tests, slow Docker layer builds, or non-blocking drift detected in Terraform plan.

## Common Incidents & Resolution Procedures

### INC-DEP-01: ECS Task / Container Crash Loop on Startup
- **Symptoms:** ECS service oscillates between `RUNNING` and `STOPPED`; `Essential container in task exited`.
- **Likely Causes:**
  1. Missing or malformed environment variable / Secrets Manager ARN.
  2. Startup migration or DB/Redis connection timeout before health check passes.
  3. Wrong `CMD`/`ENTRYPOINT` or architecture mismatch (`linux/amd64` vs `arm64`).
- **Diagnosis Steps:**
  1. Check `stoppedReason`, exit code (`1` app error, `137` OOMKilled, `143` SIGTERM), and CloudWatch container logs.
  2. Verify task execution IAM role permissions for ECR pull and Secrets Manager read.
- **Remediation:**
  - **Fastest mitigation:** Roll back ECS task definition to previous stable revision or trigger deployment circuit-breaker rollback.
  - If `Exit 137` (OOMKilled): increase memory limit or fix startup memory spike; do not blindly mask leaks.

### INC-DEP-02: ALB 502 Bad Gateway / 503 Service Unavailable During Rollout
- **Symptoms:** Intermittent `502`/`503` during rolling or blue/green deploys; target health checks flapping.
- **Likely Causes:**
  1. Deregistration delay shorter than in-flight request duration.
  2. Keep-alive timeout mismatch between ALB idle timeout and app server.
  3. Readiness/health endpoint returning `200` before dependencies are ready.
- **Remediation:**
  - Increase `deregistration_delay` / `terminationGracePeriodSeconds` to match max request timeout.
  - Align app keep-alive timeout to be greater than ALB idle timeout.
  - Scale desired task count temporarily before draining old tasks.

### INC-DEP-03: Jenkins Pipeline Failures & Artifact Push Errors
- **Symptoms:** Build fails at `docker push`, credential error, or agent disk full.
- **Likely Causes:**
  1. Expired registry login token or rotated IAM/webhook secret.
  2. Untrimmed Docker build cache/images filling Jenkins agent `/var/lib/docker`.
  3. Dependency lockfile mismatch or network timeout to package mirror.
- **Remediation:**
  - Re-authenticate ECR/registry step, clear stale workspace/images on agent, and re-run pinned commit SHA.
  - Avoid deploying from unverified `latest` tags; always promote immutable digest/SHA tags.

### INC-DEP-04: Terraform Drift, State Lock, or Failed Apply
- **Symptoms:** `Error acquiring the state lock` or `ResourceInUse` / partial apply failure.
- **Likely Causes:**
  1. Interrupted previous `terraform apply` leaving lock entry in DynamoDB/remote backend.
  2. Out-of-band console edits causing unexpected replacement (`-/+`).
- **Diagnosis Steps:**
  1. Confirm no active CI job is running for that workspace.
  2. Review `terraform plan` output carefully for any forced replacements of stateful resources (RDS, VPC, S3).
- **Remediation:**
  - Force-unlock only after verifying zero concurrent runs (`terraform force-unlock <LOCK_ID>`).
  - Fix config or import drifted resource; never blindly apply a plan destroying stateful infra.

## Rollback & Release Hygiene
- Prefer immutable image tags (`git-sha`) and automated canary/circuit-breaker rollbacks.
- Keep database schema changes backward-compatible (expand-and-contract) so app rollbacks do not break queries.
- Record every emergency rollback with commit SHA, task revision, and incident ticket ID.