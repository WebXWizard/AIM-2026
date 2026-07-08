# 📋 CI/CD Cheat Sheet (One-Page Reference)

A quick syntax cheat sheet for Jenkins Declarative Pipelines and GitHub Actions workflows.

---

## 🏗️ Jenkinsfile Structure (Declarative)

```groovy
pipeline {
    agent any // Define execution node (e.g. any, label 'linux', none)
    
    stages {
        stage('Build') {
            steps {
                sh 'npm run build' // Execute shell commands
            }
        }
    }
}
```

### Common Jenkins Directives:
* **`parameters { string(name: 'ENV', defaultValue: 'dev') }`** - Prompts user for run parameters.
* **`options { retry(3) }`** - Retries the pipeline or stage up to 3 times on failure.
* **`tools { maven 'maven-3.8.1' }`** - Installs and adds preconfigured tools to the path.
* **`environment { KEY = 'val' }`** - Sets environment variables.
* **`credentials('creds-id')`** - Fetches credentials securely from the Jenkins store.

---

## 🚀 GitHub Actions Workflow Structure

```yaml
name: CI Workflow

on: [push, pull_request] // Define event triggers

jobs:
  build:
    runs-on: ubuntu-latest // Define execution runner OS
    steps:
      - name: Checkout Code
        uses: actions/checkout@v3 // Reusable marketplace action
```

### GitHub Actions Trigger Options:
```yaml
on:
  push:
    branches: [ main, 'release/**' ]
    paths-ignore:
      - '**.md'
  schedule:
    - cron: '0 0 * * *' # Run daily at midnight
```

---

## 📡 Webhooks Troubleshooting Cheat Code
* Check GitHub **Settings -> Webhooks -> Recent Deliveries** to view the raw HTTP request/response payloads.
* Look for:
  * `200 OK`: Successful delivery.
  * `403 Forbidden`: Secret authentication failed.
  * `502 Bad Gateway`: Target server is down or wrong DNS.
