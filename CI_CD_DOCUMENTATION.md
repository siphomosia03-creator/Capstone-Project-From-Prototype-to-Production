# CI/CD Pipeline Documentation

## Pipeline Architecture
Our pipeline is built using **GitHub Actions** and consists of three primary jobs:
1. **Test:** Validates the code quality, runs unit tests, and enforces an 80% code coverage threshold.
2. **Build and Deploy:** (Conditional) Builds the Docker image and pushes it to the GitHub Container Registry (GHCR) tagged with the specific commit SHA.
3. **Notify Failure:** Triggers a mock alert if any previous job fails.

## Trigger Conditions
- **`pull_request` to `main`:** Triggers the `test` job. This prevents broken code from being merged. Deployment is explicitly blocked (`if: github.ref == 'refs/heads/main'`).
- **`push` to `main`:** Triggers `test`, `build-and-deploy`, and `notify-failure` jobs. This ensures every merged PR is automatically built, pushed, and deployed to staging.

## Rollback Procedures
If a deployment to staging or production fails or introduces a regression:
1. **Immediate Code Rollback:** Revert the offending commit on the `main` branch via `git revert <commit_sha>` and push. This automatically triggers a new pipeline run with the previous stable code.
2. **Image Rollback:** Because images are tagged with the `github.sha`, we can manually deploy the previous known-good SHA using our deployment CLI:
   `kubectl set image deployment/ml-api ml-api=ghcr.io/user/ml-api:<PREVIOUS_STABLE_SHA>`