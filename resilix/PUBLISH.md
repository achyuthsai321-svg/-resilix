# Release checklist

Review the branch diff before merging. Run python -m unittest -v inside resilix, then run docker compose up --build from the root on a Docker host. Verify both fault scenarios and the delay control. Check the benchmark environment and refresh the evidence if workloads change. Tag a release only after validation. Never commit databases, credentials or virtual environments.
