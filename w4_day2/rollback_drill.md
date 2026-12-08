# Rollback drill (run monthly, 30 minutes)

1. Announce the drill in the ops channel; start a timer.
2. Change the active prompt in `prompts/registry.yaml` to a deliberately weaker version; let CI deploy it to staging.
3. Run the weekly eval; confirm `drift.check()` recommends rollback and the EvalRegression alert fires.
4. Roll back: revert the registry change (or `git checkout <last-good-tag>`), redeploy, re-run the eval gate.
5. Stop the timer. Target: detection under 15 minutes, rollback under 15 minutes.
6. Record times, gaps and fixes in the ops log; update the runbook.
