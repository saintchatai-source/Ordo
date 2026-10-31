# Experimental software release checklist

Run the regression suite, execute the source-bound engineering audit, build a
wheel, and verify the wheel in an isolated installation. The shipped default
certificate must be from the exact current source and design.

A software release has:

- Passing regression and integration tests.
- A passing executed engineering audit with unchanged statistical gates.
- Readable supported, Unresolved, mixed and context-dependent example reports.
- A wheel with recorded checksum and reproduced evaluation reports.
- Documented scientific limitations and pending real-model/reviewer status.
- A verified recovery checkpoint: a Git checkpoint or a local checksum-verified
  source/public-artifact archive. A local archive is not an off-device backup.

```sh
python3 scripts/create_checkpoint.py --output handoff/ordo-v015-checkpoint.tar.gz
python3 scripts/check_release.py --release examples/results/v015 \
  --checkpoint handoff/ordo-v015-checkpoint.tar.gz \
  --output examples/results/v015/release-check.json
```

The archive's `.json` sidecar lists every included file and checksum. Keep the
archive and sidecar together. Verify without extracting:

```sh
python3 scripts/create_checkpoint.py --verify --output handoff/ordo-v015-checkpoint.tar.gz
```

The archive includes source, docs, tests, public examples, handoff packets and
matching development wheels. It excludes environment files, Git metadata,
caches and bulk ignored exploratory run logs. Existing runs are not deleted.

The checklist records Git commit status separately and never modifies Git
history. Software readiness does not imply independent philosophical validation,
scientific readiness or readiness to publish model rankings.

Record executed test results with `scripts/run_checks.py`, then verify the local
wheel with `scripts/verify_package.py`. `--no-sockets` explicitly omits transport
integration; the checklist must remain incomplete while tests are omitted.
