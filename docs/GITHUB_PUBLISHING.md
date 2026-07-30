# Publish safely on GitHub

## Never share credentials in chat

Do not send anyone your GitHub password, personal access token, two-factor code,
SSH private key, or recovery codes. Authentication should happen only in
GitHub's own sign-in page or through the official GitHub CLI.

## Before publishing a fork or modified version

1. Confirm all records are synthetic.
2. Run `git status` and inspect every file.
3. Run the tests: `.venv/bin/python -m pytest -q`.
4. Verify `.env`, `.venv/`, caches, and macOS metadata are ignored.
5. Update screenshots when the interface changes materially.
6. Review the README and documentation for outdated instructions.

## Option A: GitHub CLI

Install the official GitHub CLI by following
[GitHub's installation instructions](https://github.com/cli/cli#installation).
For example, on macOS with Homebrew:

```bash
brew install gh
```

Sign in:

```bash
gh auth login
```

Choose GitHub.com, HTTPS, and browser authentication. GitHub displays a
one-time code and asks you to authorize the CLI in its own website.

Commit and publish:

```bash
git add .
git commit -m "Build experiment operations control tower"
gh repo create YOUR_REPOSITORY_NAME --public --source=. --remote=origin --push
```

## Option B: GitHub website

Create an empty public repository on GitHub without a README or `.gitignore`.
Then use the exact repository URL shown by GitHub:

```bash
git add .
git commit -m "Build experiment operations control tower"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

## Suggested repository description

> A synthetic-data Streamlit control tower that turns automated-lab project,
> customer, supplier, scheduling, and QC signals into prioritized operational
> actions.

## After publishing

- Add repository topics: `streamlit`, `python`, `biotech`, `operations`,
  `laboratory-automation`, `portfolio-project`.
- Enable GitHub's secret scanning if available.
- Pin the repository to your GitHub profile.
- Link the repository from your CV only after verifying the public page.
