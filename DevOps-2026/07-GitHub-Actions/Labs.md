# 🧪 Chapter 7 Labs: Workflow Automation & Custom Runners

Hands-on exercises to construct automated testing pipelines, configure repository secrets, and configure self-hosted runners.

---

## 🛠️ Lab 1: Configuring a CI Pipeline with Caching

### Goal
Configure a workflow YAML file that triggers on Pull Requests to `main`, checks out code, configures Node.js, caches `node_modules` dependencies, and executes test suites.

---

### Step-by-Step Instructions

#### Step 1: Create the workflow file in your repository
1. Navigate to the root directory of your repository.
2. Create the workflows directory structure:
   ```bash
   mkdir -p .github/workflows
   ```
3. Create a workflow file named `.github/workflows/ci.yml`:
   ```yaml
   name: NodeJS Continuous Integration

   on:
     pull_request:
       branches:
         - main

   jobs:
     verify:
       runs-on: ubuntu-latest

       steps:
         # Step 1: Checkout the code
         - name: Checkout Code
           uses: actions/checkout@v4

         # Step 2: Configure Node.js with caching enabled
         - name: Setup Node
           uses: actions/setup-node@v4
           with:
             node-version: '18'
             cache: 'npm'

         # Step 3: Clean install dependencies
         - name: Install Dependencies
           run: npm ci

         # Step 4: Execute test suites
         - name: Execute Tests
           run: |
             echo "Executing linter checks..."
             echo "Running test suites..."
             # Simulate tests
             sleep 2
             echo "All validations passed!"
   ```

#### Step 2: Push changes to a feature branch
1. Create a feature branch:
   ```bash
   git checkout -b feature/setup-ci
   ```
2. Commit and push the workflow:
   ```bash
   git add .github/workflows/ci.yml
   git commit -m "ci: configure nodejs test workflow with cache"
   git push origin feature/setup-ci
   ```

#### Step 3: Open a Pull Request and verify
1. Open the GitHub web interface for your repository.
2. Create a Pull Request from `feature/setup-ci` to `main`.
3. Scroll down to the PR validation checks section.
4. Verify the `NodeJS Continuous Integration` workflow starts automatically.
5. Click **Details** to monitor step executions and confirm the caching step works.

---

## 🛠️ Lab 2: Setting up a Self-Hosted Runner on a VM

### Goal
Provision and configure the GitHub runner daemon application on a local server, configure labels, and execute a workflow on it.

---

### Step-by-Step Instructions

#### Step 1: Generate registration credentials on GitHub
1. Open your repository on GitHub -> Click **Settings** -> **Actions** -> **Runners**.
2. Click **New self-hosted runner**.
3. Select **Linux** under Runner Image, and **X64** under Architecture.
4. Copy the download link and registration token lines.

#### Step 2: Download and install the runner on the server
Run the following commands on your server instance:
```bash
# Create and navigate to the runner folder
mkdir -p actions-runner && cd actions-runner

# Download the runner tarball
curl -o actions-runner-linux-x64.tar.gz -L \
  https://github.com/actions/runner/releases/download/v2.316.1/actions-runner-linux-x64-2.316.1.tar.gz

# Extract the package
tar xzf ./actions-runner-linux-x64.tar.gz
```

#### Step 3: Register the runner
Run the configuration script:
```bash
./config.sh --url https://github.com/YOUR-ORG/YOUR-REPO --token PASTE-TOKEN-HERE
```
*Follow the interactive prompts:*
* Enter the name of the runner group: press Enter (default).
* Enter the name of the runner: enter `stage-runner-01`.
* Enter any additional labels: enter `stage-runner`.
* Enter work folder: press Enter (default `_work`).

#### Step 4: Run the service in the background
Installs the runner application as a systemd service:
```bash
sudo ./svc.sh install
sudo ./svc.sh start
```

#### Step 5: Route a workflow to the custom runner
Update the `runs-on` block in a workflow file:
```yaml
jobs:
  build:
    runs-on: self-hosted
    steps:
      - name: Run command on local VM
        run: echo "This script is running on my self-hosted VM!"
```
*Commit and push this change, then verify the run executes on your custom server.*
```
