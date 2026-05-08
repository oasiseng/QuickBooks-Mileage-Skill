# Scheduling

The CLI can be scheduled by any local scheduler.

## Windows Task Scheduler

Use `scripts/run_monthly.ps1` as the task action and set the working directory
to the repo root.

If Python is not on `PATH`, edit the script to call the full Python executable
path for that machine.

## Cron

Use `scripts/run_monthly.sh` on Linux or macOS.

## GitHub Actions

A workflow can run monthly from a private fork, but this is not local-only.
Use it only if you are comfortable storing credentials as GitHub secrets.
