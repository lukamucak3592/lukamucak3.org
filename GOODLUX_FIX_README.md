# GoodLux Cloud Run startup fix candidate

Target: Google Cloud project `luka3592`, existing service `luka3592`, region `europe-west8`.

## Evidence
Revision `luka3592-00004-h52` failed to listen on PORT=8080. This is a generic symptom, not proof of root cause. Container stderr and exact deployed source are not available. Existing GitHub `index.html` is a static frontend prototype, not a Python HTTP server. This patch adds a minimal HTTP server for that frontend. It is **not** a verified fix for the failed Cloud Run revision unless the deployed source is confirmed to match.

## Files
- `Dockerfile.goodlux`: non-root Python container listening on Cloud Run PORT.
- `goodlux-cloudrun-server.py`: serves existing `index.html` and `/healthz`; no transfer or mining functionality.
- `test_goodlux_server.py`: local smoke test.

## Safe steps
1. Copy both runtime files and test file to the root of the GitHub repository, alongside existing `index.html`.
2. Run `python -m unittest -v test_goodlux_server.py` locally or in CI.
3. Compare Cloud Run service source repository, branch and build configuration before replacing anything.
4. If appropriate, build with `docker build -f Dockerfile.goodlux -t goodlux-test .` and smoke test container.
5. Only after reviewing deployment and permissions, deploy a new revision to existing `luka3592` in `europe-west8` with `--no-traffic`, verify health using authorized invocation, then shift traffic deliberately. Do not overwrite the existing live revision blindly.

## Not done
No Google Cloud build/deploy, no GitHub commit, no real wallet or withdrawal functionality. Do not share service account keys or wallet seed phrases.
