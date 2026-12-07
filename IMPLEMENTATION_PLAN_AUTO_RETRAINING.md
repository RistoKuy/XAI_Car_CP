# Implementation Plan: Automatic Retraining and Baseline Rollback

> Temporary planning file. This is not the project source of truth and does not
> replace README.md or AGENTS.md.

## Execution status, 7 Dec 2026

Tasks 1 to 5 are implemented and covered by backend tests. Task 6 is partially
verified: the latest backend run passed 31 tests in 10.61 seconds with one
Starlette deprecation warning. `compileall`, `git diff --check`, frontend
build, mocked-browser flows, and Compose configuration checks pass. Local
retraining from `dataset.csv` produced six artifacts and the expected metrics
in a temporary directory. Docker E2E was not run because the available
containers belong to another checkout. The official Suite 1 runner has a
repository-root path error, and Suite 5 stops at a stale container script path.
Their relevant dataset and training checks were run directly. BAB III to BAB V
were left unchanged.

## Goal

After every successful data-changing operation in Dataset Management, train a
new XGBoost candidate from that operation's committed dataset revision. Keep
the current model serving predictions until the candidate passes validation.
Use `xgb-v1` as the immutable baseline trained from the repository's default
`dataset.csv`; allocate `xgb-v2`, `xgb-v3`, and later versions in order for
successive training jobs.

## Assumptions and decisions

- Rollback means activating a model trained from `dataset.csv`, not restoring
  PostgreSQL listing rows.
- `update` trains on all current listings after appending the uploaded data.
- `replace` trains on only the replacement dataset.
- Every successful data-changing Dataset Management operation creates exactly
  one durable training job. Invalid uploads and metadata-only changes do not.
- Reserve the next `xgb-vN` version when creating the job. The first job after
  baseline `xgb-v1` receives `xgb-v2`; each later job receives the next number.
  Failed jobs consume their reserved number, and rollback never resets the
  sequence.
- Do not coalesce jobs. Each successful dataset revision gets its own training
  attempt and version, even if a newer revision arrives before it finishes.
- Training and model artifacts use existing dependencies and versioned paths.
- A failed training run or failed quality gate never replaces the active model.
- Default dataset and its baseline artifact are immutable. Automatic runs never
  write to either.
- Resolve the zero-price inconsistency before implementation. The current ETL
  accepts `price=0`, while MAPE divides by the target and data quality checks
  expect positive prices. Recommended policy: reject zero-price listings.

## Architecture

```text
Dataset upload
  -> Dataset Management validates and commits data + job + xgb-vN atomically
  -> persistent worker reads that exact committed dataset revision
  -> worker trains the reserved xgb-vN candidate artifact
  -> quality gate and artifact-load check
  -> registry activates candidate
  -> API swaps model atomically
```

The worker reads an immutable snapshot of the database listings. It must not
use `dataset.csv` for automatic runs. The baseline workflow reads
`dataset.csv` through `DATASET_PATH`. All write paths in Dataset Management
must use the same transaction hook so no successful data change bypasses job
creation. A stale revision is still trained and recorded, but cannot become
active after a newer revision has committed.

## Tasks

### Task 1: Freeze and verify the default baseline

**Description:** Verify whether the existing `xgb-v1` artifact was trained from
the current `dataset.csv`, preprocessing, seed, and configuration. Establish
`xgb-v1` as the immutable default-data baseline before enabling automatic
training. If its provenance cannot be verified, prepare and verify the
canonical baseline in an isolated rollout step without overwriting or losing
the existing artifact. Record the source hash and training metadata.

**Acceptance criteria:**
- The default-data baseline is registered as immutable `xgb-v1` and is never
  overwritten by automatic training or rollback.
- Its metadata records the SHA-256 of `dataset.csv`, source path, seed,
  feature schema, and evaluation metrics.
- The default dataset and baseline artifact are read-only to automatic training.
- If the baseline artifact is missing or invalid, a recovery run can rebuild it
  from `dataset.csv` into a new version without overwriting existing artifacts.

**Verification:**
- Load the baseline and run a representative prediction.
- Compare the recorded source hash with the current `dataset.csv`.
- Train to a temporary artifact root and verify the production baseline is
  unchanged.

**Dependencies:** None.

**Files likely touched:** `ml/scripts/train_baseline.py`, artifact metadata,
`docker-compose.yml`, `.env.example`, tests.

### Task 2: Train from a consistent database snapshot

**Description:** Separate dataset loading and model training into callable
functions or a worker CLI. Export the committed listing state to an immutable
temporary snapshot, then train using the same feature and preprocessing
contract as the current pipeline.

**Acceptance criteria:**
- The snapshot includes all current rows for `update` and only replacement rows
  for `replace`.
- Each snapshot is tied to a monotonically increasing dataset revision and ETL
  job ID.
- Each job trains against the exact revision committed by its triggering
  Dataset Management operation, not a later live query.
- Training records the snapshot revision and source metadata in its artifacts.
- A zero-price row cannot reach the existing MAPE calculation.

**Verification:**
- Test snapshot contents after both ETL modes.
- Test that an invalid ETL does not produce a trainable snapshot.
- Test that the default `dataset.csv` path remains separate from database
  snapshots.

**Dependencies:** Task 1.

**Files likely touched:** `backend/app/services/etl_service.py`,
`backend/app/repositories/`, `ml/scripts/train_baseline.py`, backend tests.

### Task 3: Add durable training jobs and a worker

**Description:** Persist one training job for every successful
data-changing Dataset Management operation in the same database transaction as
the data commit. Reserve its next sequential `xgb-vN` at the same time. Add a
single-concurrency worker service that claims pending jobs, trains candidates,
and records status and errors. Do not run training in the upload request.

**Acceptance criteria:**
- Every successful data-changing Dataset Management operation creates exactly
  one job and reserves exactly one next version. Currently this covers
  `update` and `replace`; failed or metadata-only operations create none.
- The first job after baseline `xgb-v1` reserves `xgb-v2`; later jobs reserve
  `xgb-v3`, `xgb-v4`, and so on, including after failed or superseded jobs.
- Job states distinguish pending, running, succeeded, failed, and superseded.
- Jobs are processed in version order and are never silently merged or dropped.
- A worker restart recovers abandoned running jobs without duplicate promotion.
- If the dataset revision changes during training, the worker still records the
  reserved candidate result, but cannot activate a stale candidate.
- Training and ETL failures are visible in the Developer Portal.

**Verification:**
- Test job creation, duplicate prevention, failure recording, and restart
  recovery.
- Test concurrent ETL and training to confirm stale candidates are rejected.
- Confirm upload response time does not include model training time.

**Dependencies:** Task 2.

**Files likely touched:** `backend/app/db/models.py`,
`backend/app/api/routes_dataset.py`, ETL/service modules, worker entry point,
`docker-compose.yml`, Developer Portal and tests.

### Task 4: Validate and promote versioned model artifacts

**Description:** Use each job's reserved sequential `xgb-vN` for its artifact.
Have the worker write to a shared writable artifact volume while the API keeps
its artifact mount read-only. Register model metadata and metrics, validate the
artifact by loading it, then promote it only if the quality gate passes.

**Acceptance criteria:**
- The first job reserves `xgb-v2`; subsequent jobs reserve `xgb-v3`, `xgb-v4`,
  and later versions in order. Failed jobs keep their reserved version and do
  not cause later jobs to reuse it.
- Training never overwrites `xgb-v1`, a failed or previous version, or another
  run's artifact.
- Candidate metrics meet the agreed thresholds, including the existing
  `R2 >= 0.93` and `MAPE <= 9%` gate, before promotion.
- A failed candidate is recorded against its reserved version and does not
  reset or reuse the version sequence.
- Failed training, failed validation, and failed load leave the active model
  unchanged.
- Predictions continue using the old model until the new model is fully loaded.
- Every prediction records the exact active `model_version`.

**Verification:**
- Test pass and fail cases for the quality gate.
- Test that candidate artifacts are complete before activation.
- Test that predictions during model replacement use either the old or the new
  model, never a partial artifact.

**Dependencies:** Task 3.

**Files likely touched:** `backend/app/services/model_manager.py`,
model repository and routes, prediction service, `docker-compose.yml`,
backend tests.

### Task 5: Implement rollback to the default baseline

**Description:** Add a loopback-only operator action in the Developer Portal or
an operator CLI to reactivate the immutable baseline model. Load and validate
the selected baseline before atomically changing the active registry version.
If the artifact is missing or corrupt, rebuild it from `dataset.csv` into a
new version and activate only after validation.

**Acceptance criteria:**
- An operator can switch from any active model to the verified default
  baseline.
- Rollback activates `xgb-v1` without changing the next version number.
- The next successful data change after rollback still receives the next
  unused `xgb-vN`.
- Failed rollback leaves the current model active and reports the failure.
- Rollback records old version, new version, source hash, time, metrics, and
  reason.
- A fallback rebuild uses `DATASET_PATH=dataset.csv` and cannot overwrite the
  stored baseline or an existing model version.

**Verification:**
- Activate baseline after a candidate model and verify `/health`,
  `/models/active`, prediction output, and prediction version tracking.
- Test missing, corrupt, and invalid baseline artifact cases.
- Verify rollback does not alter PostgreSQL listing data.

**Dependencies:** Task 4.

**Files likely touched:** model activation service/API or CLI, Developer Portal
if using UI, backend tests, `docker-compose.yml` if worker mounts change.

### Task 6: End-to-end tests and minimal documentation sync

**Description:** Cover the complete ETL-to-training-to-promotion and rollback
flow. Update only the directly relevant documentation sections after behavior
is implemented and verified. Keep Bab III-V unchanged.

**Acceptance criteria:**
- Tests cover `update`, `replace`, invalid ETL, worker restart, failed training,
  quality-gate rejection, baseline rollback, and prediction version tracking.
- Tests prove one job and one sequential version reservation per successful
  data-changing operation, including multiple rapid updates.
- Tests prove failures consume their reserved version and rollback does not
  reset the version sequence.
- Training tests use a temporary `ARTIFACT_ROOT` and never overwrite production
  artifacts.
- README.md and AGENTS.md describe the implemented behavior and test commands.
- No documentation changes are made to Bab III-V.

**Verification:**
- Run focused backend tests, testing Suite 1 and Suite 5, Docker E2E, and Suite
  4 if Developer Portal UI changes.
- Confirm `git diff --check` passes and the default dataset and baseline
  artifact hashes remain unchanged.

**Dependencies:** Tasks 1-5.

**Files likely touched:** backend tests, `testing/1_data_validation.py`,
`testing/5_model_xai_validation.py`, README.md, AGENTS.md.

## Checkpoints

### After Tasks 1-2

- [x] Default dataset and baseline are identifiable and immutable.
- [x] Database snapshots match the committed dataset revision.
- [x] Training can run to a temporary artifact root without touching production.

### After Tasks 3-4

- [x] ETL and job creation are atomic.
- [x] Each successful dataset change has one job with the next `xgb-vN`.
- [x] Worker recovers running jobs and rejects stale candidates.
- [x] The active model remains available through training and failed promotion.

### After Tasks 5-6

- [x] Operator rollback activates the verified default baseline or queues a rebuild when its artifact or dataset hash does not match.
- [ ] Full Docker end-to-end tests pass and model versions are traceable across services.
- [x] Directly related documentation sections are synchronized; protected BAB III to BAB V remain unchanged.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Training reads a different dataset than the completed ETL | Candidate does not represent the uploaded data | Train only from an immutable snapshot tied to a dataset revision |
| A later ETL finishes while a candidate is training | Older candidate can overwrite a newer model | Compare dataset revision at promotion and mark stale candidates superseded |
| Worker or API writes over baseline files | Rollback is lost | Unique versions, read-only baseline mount, separate worker write path |
| Jobs are dropped or merged during rapid dataset changes | A change has no corresponding retraining run | Persist one job per committed revision and process jobs in reserved version order |
| Concurrent job allocation duplicates a version | Artifact collision or incorrect history | Reserve versions transactionally with a unique database constraint |
| Candidate fails quality or artifact load | Bad model could serve predictions | Validate metrics and load before promotion; preserve old active model |
| `price=0` causes invalid MAPE | Training may produce invalid metrics | Reject zero-price rows or formally define a zero-safe metric before enabling automation |
| Worker restart loses job state | Dataset changes without retraining | Persist job state in the database and recover abandoned jobs |
