# BOSS — Kaggle Notebook Controller

BOSS is a small GitHub Actions controller for submitting your Kaggle notebook as a daily batch run or manually.

## Important limitation

This controller uses the Kaggle CLI `kernels pull` and `kernels push` commands to start a **batch notebook run**. It does **not** start, stop, or manage a Kaggle interactive editor session, and it does not guarantee that a Gradio URL will remain available as a live web app. Kaggle controls queueing, hardware availability, execution, and quota.

## Daily schedule

- Starts the submission at **02:00 Pakistan Standard Time (PKT)**, which is **21:00 UTC** on the previous calendar day.
- Kaggle batch-run maximum requested runtime: **10,800 seconds (3 hours)**, ending by the 3-hour timeout if Kaggle accepts and runs it continuously.
- Requested accelerator: **NvidiaTeslaT4**.
- Manual run is also available from the GitHub Actions tab.

GitHub cron uses UTC. The schedule is defined in `.github/workflows/kaggle-daily.yml`.

## GitHub Actions usage

This repository is public and the workflow uses the standard `ubuntu-latest` GitHub-hosted runner. GitHub documents standard runners in public repositories as free, so these daily controller jobs do not consume the included minutes for private repositories. The GitHub job only installs the CLI and submits the Kaggle request; it does **not** stay running for the three-hour Kaggle session.

Avoid changing this job to a larger runner or making the repository private without checking billing first. See [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions).

## One-time setup

In the BOSS repository, open **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret name | Value |
|---|---|
| `KAGGLE_USERNAME` | Your Kaggle username |
| `KAGGLE_KEY` | Your Kaggle API key |
| `KAGGLE_KERNEL_ID` | Existing Kaggle notebook ID, in `username/notebook-slug` format |

Do not paste API keys, passwords, or tokens into chat, source files, or workflow logs. Keep them in GitHub Actions Secrets only.

## Run and check

1. Add the three secrets above.
2. Open **Actions → BOSS daily Kaggle controller**.
3. Choose **Run workflow** for a one-time manual test.
4. Open the workflow run log to check whether Kaggle accepted the request.
5. To check notebook status, open **Actions → BOSS check Kaggle status → Run workflow**, or check directly on Kaggle.

The scheduled workflow submits one request per day. The manual test is optional; avoid repeatedly dispatching it because every submission may consume Kaggle quota.

## Kaggle quota

A 3-hour maximum run can use up to 3 GPU hours when a GPU is allocated. It is a maximum requested runtime, not a promise that Kaggle will grant the GPU or that the notebook will finish successfully. Check the quota shown in your Kaggle account.

## Files

- `.github/workflows/kaggle-daily.yml` — daily and manual GitHub Actions workflow.
- `scripts/trigger_kaggle.sh` — safely configures Kaggle CLI and submits the notebook run.
- `scripts/check_kaggle_status.sh` — checks the latest notebook run status.
- `.github/workflows/kaggle-status.yml` — manually checks Kaggle status.
- `.gitignore` — prevents local credentials and generated files from being committed.

## References

- [Kaggle Notebooks documentation](https://www.kaggle.com/docs/notebooks)
- [Kaggle CLI — kernels](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
