# Publish this project to GitHub

## Recommended repository settings

- Repository name: `la-widgeterie-sales-report`
- Initial visibility: **Private**
- Default branch: `main`
- Add the topics listed in the main README after the repository is created.

Keep the repository private while checking dataset ownership, case-material permissions, and the presence of wholesaler/customer information. Public release should happen only after those checks pass.

## Option A — GitHub CLI

From the project folder, after installing Git and GitHub CLI (`gh`) and signing in with `gh auth login`:

```bash
git init -b main
git add .
git commit -m "Initial La Widgeterie sales analysis project"
gh repo create la-widgeterie-sales-report --private --source=. --remote=origin --push
```

If the repository name is already taken in your account, choose a variation such as `la-widgeterie-decision-analysis`.

## Option B — GitHub website

1. Sign in to GitHub and select **New repository**.
2. Enter `la-widgeterie-sales-report` as the repository name.
3. Choose **Private** for the initial visibility. Do not initialize with a README, license, or `.gitignore` because those files are already included here.
4. Create the repository.
5. In a terminal from this project directory, run:

```bash
git init -b main
git add .
git commit -m "Initial La Widgeterie sales analysis project"
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/la-widgeterie-sales-report.git
git push -u origin main
```

Replace `<YOUR_GITHUB_USERNAME>` with your GitHub account name.

## Before changing visibility to Public

- Confirm you have permission to redistribute the raw workbooks and any case materials.
- Do not upload the supplied Savila Education case PDF unless you have the required permission.
- Check that the source workbooks contain no personal, customer, pricing, or commercially sensitive information that should remain private.
- Keep original raw data out of Git unless approved; the `.gitignore` excludes the expected Excel input files.
- Review notebook outputs, charts, and generated reports for confidential values before committing them.
