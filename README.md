# CI/CD Learning Project

A deliberately small Flask task-list API, built to be a sandbox for learning
GitHub Actions before you touch real company infrastructure. The app itself
doesn't matter — the pipeline does.

## What's here

```
app/main.py                          the Flask API (5 endpoints)
tests/test_app.py                    pytest suite
requirements.txt                     runtime deps
requirements-dev.txt                 runtime + test/lint deps
Dockerfile                           containerizes the app
.github/workflows/ci.yml             Stage 1+2: lint, test, matrix build
.github/workflows/build-image.yml    Stage 3: build & push Docker image
.github/workflows/deploy.yml         Stage 4: deploy template (pick a target)
```

## Run it locally

```bash
pip install -r requirements-dev.txt
python -m flask --app app.main run --debug
```

Then in another terminal:

```bash
curl localhost:5000/health
curl -X POST localhost:5000/tasks -H "Content-Type: application/json" -d '{"title":"Learn Actions"}'
curl localhost:5000/tasks
```

Run the tests:

```bash
pytest -v
```

## Getting this onto GitHub

```bash
git init
git add .
git commit -m "Initial commit: task API + CI/CD scaffolding"
git branch -M main
git remote add origin <your-empty-github-repo-url>
git push -u origin main
```

As soon as you push, `ci.yml` will run automatically — check the "Actions"
tab on your repo.

## Suggested learning order

1. **Push to `main` once**, watch `ci.yml` run. It lints with flake8 and
   tests with pytest across Python 3.10/3.11/3.12 — that's the "matrix"
   you'll see in the Actions tab as three parallel jobs.

2. **Open a PR** from a branch with a small change (e.g. add a new
   endpoint or break a test on purpose). Watch CI run against the PR and
   block/allow merging based on the result. In repo Settings → Branches,
   add a branch protection rule requiring the CI check to pass — this is
   the same gate you'll want on real company repos.

3. **Let `build-image.yml` run** after merging to `main`. Check your repo's
   "Packages" tab (right sidebar) — you'll see a container image was
   published to `ghcr.io`. This is the same pattern used to publish
   images to any container registry (ECR, Docker Hub, GCR, etc.).

4. **Wire up `deploy.yml`.** Pick one option in the file (Render, Fly.io,
   or Railway all have generous free tiers), sign up, and add the one
   secret it needs under repo Settings → Secrets and variables → Actions.
   Uncomment that block. Push to `main` and watch it actually deploy
   somewhere.

5. **Add a required approval.** In repo Settings → Environments, create an
   environment named `production` and add yourself as a required reviewer.
   Now `deploy.yml` will pause and wait for a manual click before running —
   this is exactly how prod deploy gates work in most companies.

## Concepts this covers, mapped to what you'll use at work

| Here | At work |
|---|---|
| `strategy.matrix` for Python versions | testing across environments/services |
| `actions/cache` (via `setup-python` cache option) | caching deps to speed up builds |
| GHCR image push | pushing to your company's container registry |
| `environment: production` + required reviewers | prod deploy approval gates |
| Separate `ci.yml` / `build-image.yml` / `deploy.yml` | separating concerns so a failing deploy doesn't block PR feedback |
| `secrets.GITHUB_TOKEN` / custom secrets | how credentials are injected without hardcoding |

Once this feels familiar, the main things that'll differ at your company are
scale (bigger test suites, more services) and the deploy target (likely
Kubernetes via `kubectl`/`helm`, or a cloud provider's deploy action) — but
the shape of the pipeline is the same.
