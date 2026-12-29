# BOSS — Kaggle Notebook Controller

BOSS is a small GitHub Actions controller for triggering an existing Kaggle notebook on a daily schedule or manually.

## Important limitation

This controller uses the Kaggle CLI `kernels pull` and `kernels push` commands to start a **batch notebook run**. It does **not** start, stop, or manage a Kaggle interactive editor session, and it does not guarantee that a Gradio URL will remain available as a live web app. Kaggle documents notebook scheduling and batch execution separately from interactive Jupyter Server sessions.

## Default schedule

- Daily at **00:00 UTC (05:00 Pakistan Standard Time)**.
- Manual run is also available from the GitHub Actions tab.
- Requested Kaggle run timeout: **12,600 seconds (3.5 hours)**.
- Requested accelerator: **NvidiaTeslaT4 (T4 ×2 where Kaggle allocates it)**.

GitHub cron uses UTC. Change the cron expression in `.github/workflows/kaggle-daily.yml` if you want a different time.

## One-time setup

In the BOSS repository, open **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret name | Value |
|---|---|
| `KAGGLE_USERNAME` | Your Kaggle username |
| `KAGGLE_KEY` | Your Kaggle API key |
| `KAGGLE_KERNEL_ID` | Existing Kaggle notebook ID, in `username/notebook-slug` format |

Do not paste API keys, passwords, or tokens into chat, source files, or workflow logs. Keep them in GitHub Actions Secrets only.

## Run it

1. Add the three secrets above.
2. Open **Actions → BOSS daily Kaggle controller**.
3. Choose **Run workflow** to test it manually.
4. Open the workflow run log to see whether Kaggle accepted the request.
5. To check status from GitHub, open **Actions → BOSS check Kaggle status → Run workflow**. You can also check directly on Kaggle.

The workflow only submits a run request. Kaggle controls queueing, hardware availability, execution, and quota.

## Files

- `.github/workflows/kaggle-daily.yml` — daily and manual GitHub Actions workflow.
- `scripts/trigger_kaggle.sh` — safely configures Kaggle CLI and submits the notebook run.
- `scripts/check_kaggle_status.sh` — reads the latest notebook run status.
- `.github/workflows/kaggle-status.yml` — manually checks the Kaggle run status from Actions.
- `.gitignore` — prevents local credentials and generated files from being committed.

## Quota and cost

A 3.5-hour maximum run can use up to 3.5 GPU hours when a GPU is allocated. It is a maximum runtime, not a promise that Kaggle will grant the GPU or that the notebook will finish successfully. Monitor your Kaggle quota and disable the schedule if you do not want daily runs.

## References

- [Kaggle Notebooks documentation](https://www.kaggle.com/docs/notebooks)
- [Kaggle CLI — kernels](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)
