# Per-chip schedules and exact circuit-distance certificates

FENG_V2 status: PASS. The longer rerun resolved all seven outstanding maps under the unchanged exact-status rule.
The measured no-cost yields are 71.371301% and 94.295444%. These reproduce the reported 71.37% and 94.30% after rounding.

| measurement | no-cost rescues | with cost | unresolved | yield at 99.9% | yield at 99.98% |
|---|---:|---:|---:|---:|---:|
| historical YIELD4 | 77 | 1 | 23 | 69.736603% | 94.078801% |
| FENG_V1 (c2) | 93 | 1 | 7 | 70.850872% | 94.229086% |
| FENG_V2 (c3 to c6) | 100 | 1 | 0 | 71.371301% | 94.295444% |


| map | outcome | authors index | exact X | exact Z | X record | Z record |
|---|---|---:|---:|---:|---|---|
| Y2-03 | rescued | 112 | 11 | 10 | feng_v2_0:R0003 | feng_1:R0016 |
| Y2-09 | rescued | 112 | 11 | 10 | feng_v2_1:R0003 | feng_1:R0017 |
| Y2-12 | rescued | 112 | 11 | 10 | feng_v2_2:R0003 | yield2_B:L63 |
| Y2-14 | rescued | 112 | 11 | 10 | feng_v2_3:R0003 | yield2_B:L64 |
| Y2-18 | rescued | 112 | 11 | 10 | feng_v2_4:R0003 | yield2_B:L66 |
| Y2-25 | rescued | 12 | 11 | 10 | feng_v2_5:R0004 | feng_1:R0013 |
| Y2-27 | rescued | 12 | 11 | 10 | feng_v2_6:R0004 | feng_1:R0018 |


The updated pass rates at m = 3 and m = 4 are 98.5% and 93.0%.

All 101 credited choices use eight timesteps. The logical-sacrifice choice remains separate and is excluded from no-cost yields. Historical YIELD and FENG_V1 measurements, choices and raw evidence are unchanged. `gap_feng_v1.*` preserves original fields and adds named FENG_V2 fields; `gap_feng_v2.*` contains the seven follow-up maps. `per_map.*`, `yield_table.csv` and `measurements.json` contain the current versioned results.

The acceptance rule is unchanged: both bases must have exact status, equal bounds at least 10, no error, and saved Stim-replayed witnesses on the same map and schedule. Timeouts, cancelled primaries and partial bounds earn no credit. Each task first reproduced exact-10 and exact-9 engine controls. One stream ran authors index 12 in X at up to 14,400 seconds, while another tried other schedules from the existing 100-schedule period-eight pool, prioritizing saved exact Z evidence and excluding schedules with replayed sub-10 witnesses. Alternate X and Z limits were 3,600 and 900 seconds. Saved opposite-basis certificates were reused only for identical maps and schedules. Both streams stopped on a complete pair. No live or finished target task was duplicated, and no target task was resubmitted in the final continuation.

The independent Pauli-frame checker passed on 202 selected physical witnesses and 39 engine-control witnesses. It checked all 101 live-check ranks and retained logical rank 11. All eight deliberately wrong controls were rejected, including deleting a fault, an impossible location, an invented readout flip, a distance-nine rescue, a timeout with unchanged saved bounds and witness, duplicate CNOT slots, a false period label and dependent retained observables. `circuit_audit_feng_v2.json`, `circuit_audit.json` and `audit_coverage_feng_v2.json` record complete current coverage. The independent metadata audit rejected five corrupted inputs and reproduced both yields by a binomial recurrence. The paper's own yield function also agrees.

Lower bounds remain the pinned tropidist engine certificates. The independent checker verifies physical witnesses and algebra, and supplies no second lower-bound proof. Limits remain three noisy cycles, linearised noise at p = 1e-3, the released samples, and no decoder or device acceptance. m = 7 and 9 use the paper's interpolation; no new rescue is assumed at m = 8 or 10. The conditional calculation remains labelled conditional and is distinct from the now measured result.

To rebuild metadata with Python's standard library:

```sh
python summarize.py .
python audit_metadata.py .
python audit_privacy.py .
```

Rebuilding metadata does not execute the physical checker. To repeat the distance runs, use an existing checkout of [Fanerst/tropidist](https://github.com/Fanerst/tropidist) at `b03ec2d4077f287f89f97b5c2c16ce5ce17c2c58` with its dependencies on a compute node. Set `TROPIDIST_ROOT` to that checkout and `CHIP_TMP` to writable temporary storage. Preserve bundled evidence and place new raw records separately.

```sh
export CD_ROOT="$TROPIDIST_ROOT"
export PYTHONPATH="$PWD:$TROPIDIST_ROOT:$TROPIDIST_ROOT/bench:$TROPIDIST_ROOT/papers:$TROPIDIST_ROOT/results/defect_study"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -c 'from cdist import search,kernel,isd,sparse_dp,tree_dp; search.lib(); kernel.lib(); isd.lib(); sparse_dp.clib(); tree_dp._lib()'
mkdir -p repeat_input/logs repeat_raw
cp manifest.json repeat_input/
cp logs/historical.jsonl logs/feng_0.jsonl logs/feng_1.jsonl logs/feng_smoke.jsonl repeat_input/logs/
python run_rescue_v2.py repeat_input repeat_raw/feng_v2_repeat_0.jsonl 0 15000
```

Indices 0 to 6 select Y2-03, Y2-09, Y2-12, Y2-14, Y2-18, Y2-25 and Y2-27. Each command uses two engine processes. Import complete saved records with `python ingest_runs.py . RAW_JSONL`, then rebuild metadata. Run `python check_package.py . circuit_audit_repeat.json` on a compute node over the complete selection before claiming physical verification. `runtime_environment.json` records the environment; no new download or installation was needed.

## Preserved FENG_V1 methods and results

The following unchanged narrative describes the earlier FENG_V1 snapshot. Its counts and uses of "current" refer to that snapshot, not the FENG_V2 selection above. References below to the earlier physical audit now mean `circuit_audit_feng_v1.json`.

Source: [Fanerst/tropidist](https://github.com/Fanerst/tropidist) at `b03ec2d4077f287f89f97b5c2c16ce5ce17c2c58`, MIT license. No upstream source code is bundled. The timing census SHA256 is `4527e4ba5606f2da8a6e925ca87cf06fd4e0feb755b012fbfc01b36c8f5b4c89`.

Read-only API comparison on 2026-12-02 found main at `1b33fa5607d816eb11a340793e6b493adbdc0ffd`, one commit ahead. That commit changes kernel compilation and CLI documentation. Ten checked runtime inputs, including the defect-study runner, circuit builder, schedule census, adapter, replay and problem modules, are byte-identical to the pinned checkout. `upstream_compatibility.json` records the file hashes and changed paths. Current main was not executed; numerical results remain pinned.

The requested reconciliation and package criterion is satisfied: the tables are complete and the remaining seven differences are explained map by map. The FENG_V1 measurement remains partial because those maps lack exact pairs.

The table reconciles 101 rank-preserving BEST8 failures: 4 translation classes at m = 2 and 15, 18, 22, 42 sampled chips at m = 3, 4, 5, 6. It contains 37 YIELD2 maps, 12 YIELD1 maps and 52 YIELD3 maps. YIELD4 revisited seven of the YIELD3 maps. The 52 are the ten m = 5 maps not drawn in YIELD1 plus all 42 m = 6 maps, first tested in YIELD3 and revisited in YIELD4; they exclude YIELD2's 37 maps and YIELD1's 12 maps.

All 101 dead-check lists and released BEST8 values match. All indices are zero based. `released_sample_index` is the index within the relevant 200-chip stratum, using `make_jobs.chips([3,4,5,6,8,10], 200, seed=20261101)`, with its RNG carried across strata. At m = 2 there is no random sample index; `translation_class` identifies the representative. An absent check type uses the paper's perfect-side convention, 11 for BEST8, not a newly measured whole-chip value. Whole-chip values not computed are null.

The authors' count of 142 is also recovered: the released failures with both dead-check types number 8, 24, 40, 70 at m = 3, 4, 5, 6. Including one-type failures and the six failing m = 2 representatives gives 177 representatives, of which 101 preserve rank and 76 lose rank. Translation representatives and randomly sampled chips have different statistical weights.

The four whole-chip exceptions match exactly:

| table map | released stratum index | dead X | dead Z |
|---|---:|---|---|
| Y3-07 | 151 at m = 5 | [4,38] | [47,49,61] |
| Y3-22 | 79 at m = 6 | [10,33] | [12,13,33,36] |
| Y3-29 | 97 at m = 6 | [1,20,41,43] | [33,53] |
| Y3-44 | 173 at m = 6 | [0,63] | [3,11,68,70] |

Each has half-chip BEST8 Z = 9, whole-chip BEST8 Z = 10 and whole-chip BEST8 X = 10 in the historical records. This agrees with the half-chip lower-bound inequality. Our earlier YIELD4 prose described its direction incorrectly. The four corrections alone change the BEST8 estimate from 67.237133% to 67.328641% at 99.9% junction yield. They are already included among the adaptive passes, so adding them again to the adaptive estimate would double-count.

`per_map.csv` and `per_map.json` identify the credited px/pz, original queue rank when applicable, index in the full 428-entry authors' list, timestep count, retained logical-qubit count, exact X/Z values and individual certifying records. `choices_yield4.*` preserves the historical choice table. A record ID such as `yield4_S:L19` refers to the original JSONL line; the trimmed copy is located by its `record_id` in `logs/historical.jsonl`. `manifest.json` includes the source-file checksums and the full published schedule list.

All 94 currently credited schedule pairs use eight timesteps. There are 93 rescues preserving 12 logical qubits and one rescue with a cost. The seven unresolved maps have no credited schedule; their timing fields are null. The historical table remains 77 no-cost rescues, one with-cost rescue and 23 unresolved maps. The 32 nine-timestep trials are all unsuccessful X-basis trials on Y3-35 and are listed individually in `non_eight_timestep_trials.csv`. No nine-timestep schedule is credited.

Y3-35 is released m = 6 sample 127, dead X [25,28,33,44,56], dead Z [11]. With all 12 observables it is not rescued. The table credits BEST8 after sacrificing one observable direction, with X = 10 on 11 retained observables and full Z = 10. Its `keep` and `sacrificed` vectors are included. Our available historical records exclude all 100 published eight-timestep schedules for the unreduced chip; they also contain 32 generated eight-timestep and 32 published nine-timestep failures. The authors' stronger statement covering all 428 published schedules is their reported result, not a computation reproduced here.

The 23 historically unresolved maps are listed with their original dead checks, sample indices, ranks tried, timeouts and record references in `GAP_BY_MAP.md` and `unresolved_yield2.*`. FENG_V1 adds 16 exact pairs. Its measured pass rates are 96.5% at m = 3 and 92.0% at m = 4, compared with the historical 93.5% and 88.5% and the authors' 98.5% and 93.0%. Seven maps remain unresolved: Y2-03, Y2-09, Y2-12, Y2-14, Y2-18, Y2-25 and Y2-27. All have no dead X checks. Five X runs timed out at 3,600 seconds with bounds 10/11; two maps certified Z = 10 but could not launch X before the wall guard. Each case and the untried schedules are documented in `GAP_BY_MAP.md` and `gap_feng_v1.*`. No full-pool failure is claimed.

| estimate | 99.9% junction yield | 99.98% junction yield |
|---|---:|---:|
| released BEST8 | 67.237133% | 94.023145% |
| historical YIELD4, formula re-evaluated | 69.736603% | 94.078801% |
| FENG_V1, 16 additional no-cost rescues | 70.850872% | 94.229086% |
| conditional on all 23 missing rescues, not measured | 71.371301% | 94.295444% |

The conditional row rounds to the authors' 71.37% and 94.30%. It is not a measurement. `measurements.json` labels FENG_V1 `PARTIAL` because seven targets remain unresolved under the exact-status rule. The measured yields remain below those reported values. The rerun supplies 35 new target basis records, four shard control records and two completed shard summaries in `logs/feng_0.jsonl` and `logs/feng_1.jsonl`; two earlier smoke controls remain in `logs/feng_smoke.jsonl`. The previously quoted 94.02% is the released BEST8 baseline; applying the adaptive historical rates at that junction yield gives 94.078801%. Earlier result files have not been changed.

To rebuild the tables with Python's standard library:

```sh
python summarize.py .
python audit_metadata.py .
python audit_privacy.py .
```

The metadata audit independently checks 101 target identities, all 94 credited certificate pairs, 19 saved historical control records, six FENG_V1 control records including the smoke controls, and the yield formula using a binomial recurrence. It rejects four deliberately wrong inputs: a changed dead-check list, an incorrect timing label, a distance-nine rescue claim and an altered schedule. Its result is `metadata_audit.json`. It checks saved evidence, not physical circuit behavior.

For distance reruns, use an existing checkout at the pinned revision and its existing dependencies. Run these commands on a compute node, with one engine thread per process. Set `TROPIDIST_ROOT` to that checkout and `CHIP_TMP` to a writable temporary directory:

```sh
export CD_ROOT="$TROPIDIST_ROOT"
export PYTHONPATH="$PWD:$TROPIDIST_ROOT:$TROPIDIST_ROOT/bench:$TROPIDIST_ROOT/papers:$TROPIDIST_ROOT/results/defect_study"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
python -c 'from cdist import search,kernel,isd,sparse_dp,tree_dp; search.lib(); kernel.lib(); isd.lib(); sparse_dp.clib(); tree_dp._lib()'
mkdir replay_input replay_raw
mkdir replay_input/logs
cp manifest.json replay_input/
cp logs/historical.jsonl replay_input/logs/
python run_rescue.py replay_input replay_raw/feng_repeat_0.jsonl 0 2 8 5900
python run_rescue.py replay_input replay_raw/feng_repeat_1.jsonl 1 2 8 5900
python check_package.py . circuit_audit_repeat.json
```

The two shard commands may run separately. These fresh directories preserve the bundled records and reproduce the original 23-map target split from historical inputs. Use `.` instead of `replay_input` to resume only maps unresolved after FENG_V1. Rebuild the bundled per-map choices with the standard-library commands above; repeated distance outputs remain separate unless explicitly imported. The driver uses all 100 published period-eight schedules as its candidate pool, prioritizes existing successful first-basis certificates, skips schedules already excluded by a replayed fault of weight at most 9, and stops each map on its first qualifying pair. It runs the positive exact-10 and negative exact-9 controls before targets. It retains the preregistered exact-status requirement, lb = ub >= 10, no error, and a witness replayed in Stim in both bases. Runs have 900 seconds, extended to 3,600 seconds when the measured basis has no dead checks of its type. This is a separate versioned stage, not an amendment to YIELD1 through YIELD4.

The initial 23 unresolved maps are split by their manifest order into 12 and 11 maps. New results can be imported from private raw records with `python ingest_runs.py . RAW_JSONL`, then summarized again. The importer retains only research fields and replaces error details with a generic flag. `gap_feng_v1.*` gives each originally unresolved map's current outcome, new schedules launched, statuses, bounds and record references. `yield_table.csv` keeps historical, new and conditional calculations in separate rows.

The repaired copy and kernel load/build path passed a compute-node smoke run. Both target shards completed successfully and passed the exact-10 positive and exact-9 negative controls with engine checks and Stim replay. Complete records were retrieved and sanitized. All 16 new rescues have exact X/Z certificate pairs and physical witnesses; historical opposite-basis certificates are reused where available. `logs/target_progress.txt` contains the completed runner progress, while the JSONL files contain the certifying evidence. The separate circuit checker passed on a compute node: 188 credited physical witnesses, 25 control witnesses, all 101 live-check ranks and the 11 retained logical observables were checked. All seven deliberately wrong controls were rejected: deleting a fault, an impossible physical location, an invented readout-flip location, a distance-nine rescue claim, a duplicate CNOT slot, a false nine-timestep label and dependent retained observables. The paper's yield function independently reproduced both FENG_V1 estimates. `circuit_audit.json` records the result. The checker does not independently prove the lower bounds. The observed environment was Python 3.12.3, Stim 1.16.0 and NumPy 2.2.6 with GCC 13.3.0, recorded in `runtime_environment.json`. `check_package.py` is a separately written binary Pauli-frame checker for physical fault locations, detector parities, logical flips, schedule validity and dense GF(2) ranks. It also checks the rank and orthogonality of the 11 retained observables, rejects impossible fault locations and invented readout-flip locations, and cross-checks yields against the paper's function. It imports the published circuit builder but neither the search driver nor `cdist.replay`. It does not independently prove the distance lower bounds.

Limits: three noisy cycles, linearised noise at p = 1e-3, the released 200-chip samples, no decoder simulation or logical error rate, and one lower-bound engine family. m = 7 and 9 use the paper's interpolation; no new adaptive rescue is assumed at m = 8 or 10. The logical-sacrifice result changes the retained code and is excluded from the no-cost yield. This package reconciles historical evidence and a bounded rerun. It does not claim a new circuit-distance record.
