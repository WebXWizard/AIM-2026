# 💻 Chapter 7 Projects: GHCR Publishing & Artifact Sharing

This document details a mini project (Publishing to GitHub Container Registry) and an assignment (Multi-Job Artifact Sharing).

---

## 🚀 Mini Project: Publishing Containers to GitHub Container Registry (GHCR)

### Objective
Create a production workflow `.github/workflows/publish_ghcr.yml` that:
1.  Triggers only on pushes to the `main` branch.
2.  Authenticates to the GitHub Container Registry (`ghcr.io`) using the built-in `GITHUB_TOKEN` credentials.
3.  Builds the Docker image using the repository layout.
4.  Pushes the compiled image to GHCR, tagging it with the commit SHA hash.

### Workflow Configuration (`publish_ghcr.yml`)
Save this file as `.github/workflows/publish_ghcr.yml`:

```yaml
name: Publish Container to GHCR

on:
  push:
    branches:
      - main

# Enforce secure GITHUB_TOKEN permissions
permissions:
  contents: read
  packages: write

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  build-and-publish:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3
        # Line Explanation: Configures Docker Buildx builder engine, enabling multi-platform builds.

      - name: Log in to GHCR
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
        # Line Explanation: Logs in to the registry using the current actor's username and the automatically generated GITHUB_TOKEN.

      - name: Extract metadata for Docker
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=sha,format=short
            type=raw,value=latest
        # Line Explanation: Generates standard tags (using the short commit SHA and "latest") for container image versioning.

      - name: Build and Push Docker Image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
        # Line Explanation: Compiles the Dockerfile and pushes the image, caching layers inside GitHub Actions cache storage.
```

---

## 📝 Assignment: Multi-Job Compilation & Artifact Transfer

### Task Description
Write a multi-job workflow `.github/workflows/artifact_exchange.yml` that:
1.  **Job 1 (Compile)**:
    *   Runs on `ubuntu-latest`.
    *   Creates a file `build_report.txt` containing the build date and commit hash.
    *   Uploads `build_report.txt` as an artifact named `compilation-report` with a retention limit of 1 day.
2.  **Job 2 (Validate)**:
    *   Declares dependency: `needs: Compile`.
    *   Runs on `ubuntu-latest`.
    *   Downloads the `compilation-report` artifact.
    *   Reads and prints the contents of `build_report.txt` to the console.

### Submission Guidelines
Submit your workflow YAML file code and paste the console log output of the validation step demonstrating successful file reading.
```
