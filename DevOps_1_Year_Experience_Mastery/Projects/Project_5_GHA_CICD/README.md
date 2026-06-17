# 🚀 Project 5: GitHub Actions CI/CD

## Overview
This project configures a GitHub Actions CI/CD workflow that triggers on code pushes to the `main` branch. The workflow automates testing the code, building a Docker image, and pushing it to a remote registry (Docker Hub).

---

## Configuration Files
* **[.github/workflows/deploy.yml](file:///c:/Users/hp/Desktop/AIM-2026/DevOps_1_Year_Experience_Mastery/Projects/Project_5_GHA_CICD/.github/workflows/deploy.yml):** Holds the job step sequences executing inside the GitHub Action runtime runner environment.

---

## Execution Guide

### 1. Configure GitHub Actions Secrets
In your GitHub repository, navigate to **Settings > Secrets and variables > Actions**. Click **New repository secret** and add:
* `DOCKER_USERNAME`: Your Docker Hub username string.
* `DOCKER_PASSWORD`: Your Docker Hub API token or password.

### 2. Commit and Trigger
1. Commit the workflow configuration files and push them to your repository on GitHub.
2. Under the **Actions** tab inside GitHub, verify that the pipeline starts and completes successfully.
