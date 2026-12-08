# Week 1 · CI/CD with an eval gate, SBOM and pinned dependencies

Goal: no prompt, skill, model or code change reaches production without passing tests, the eval gate,
the pin check and an SBOM.

1. Copy `github-actions.yml` (GitHub) or `gitlab-ci.yml` (GitLab, common in Bangladeshi enterprises)
   into the fde-day-labs repo.
2. Hash-lock dependencies: `uv pip compile requirements.txt --generate-hashes -o requirements.lock`
   and install with `pip install --require-hashes -r requirements.lock`.
3. Pin every GitHub Action to a commit SHA, not a tag.
4. Make the eval gate a required status check on the main branch.
5. Sign release images (cosign) and attach the SBOM to the handoff.

Evidence for the assessor: a red pipeline after you break retrieval on purpose, then a green one after the fix.
