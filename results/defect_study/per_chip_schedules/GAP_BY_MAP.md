# FENG_V2 continuation, 2026-12-02

The longer rerun resolved all seven outstanding maps under the unchanged exact-status rule.

| map | outcome | authors index | exact X | exact Z | X record | Z record |
|---|---|---:|---:|---:|---|---|
| Y2-03 | rescued | 112 | 11 | 10 | feng_v2_0:R0003 | feng_1:R0016 |
| Y2-09 | rescued | 112 | 11 | 10 | feng_v2_1:R0003 | feng_1:R0017 |
| Y2-12 | rescued | 112 | 11 | 10 | feng_v2_2:R0003 | yield2_B:L63 |
| Y2-14 | rescued | 112 | 11 | 10 | feng_v2_3:R0003 | yield2_B:L64 |
| Y2-18 | rescued | 112 | 11 | 10 | feng_v2_4:R0003 | yield2_B:L66 |
| Y2-25 | rescued | 12 | 11 | 10 | feng_v2_5:R0004 | feng_1:R0013 |
| Y2-27 | rescued | 12 | 11 | 10 | feng_v2_6:R0004 | feng_1:R0018 |

| measurement | no-cost rescues | with cost | unresolved | yield at 99.9% | yield at 99.98% |
|---|---:|---:|---:|---:|---:|
| historical YIELD4 | 77 | 1 | 23 | 69.736603% | 94.078801% |
| FENG_V1 (c2) | 93 | 1 | 7 | 70.850872% | 94.229086% |
| FENG_V2 (c3 to c6) | 100 | 1 | 0 | 71.371301% | 94.295444% |

Every credited pair passed the independent physical replay. The exact-status rule is unchanged: matching map and schedule, exact X/Z bounds at least 10, and saved witnesses. Timeouts and cancelled runs receive no credit. gap_feng_v2.* gives the new records and stop reasons. Original FENG_V1 gap fields remain unchanged; named feng_v2 fields show the follow-up outcome. Earlier explanations follow.

# Remaining FENG_V1 difference, 2026-12-02

The rerun adds 16 exact whole-chip certificate pairs among the 23 historical unresolved maps. Seven remain unresolved. Every one has no dead X check. None is excluded by a sub-10 witness in this rerun. The 100-schedule pool was available, but the driver stopped before completing that pool. Lower bounds of 10 at timeout earn no credit under the frozen exact-status rule.

| map | dead Z | completed rerun evidence | reason no pair was credited |
|---|---|---|---|
| Y2-03 | [0, 67] | authors index 12, X, timeout 10/11, feng_1:R0009; authors index 112, Z, exact 10/10, feng_1:R0016 | X timed out at 3,600 seconds; the next 3,600-second X run would exceed the remaining shard wall. |
| Y2-09 | [8, 12, 32] | authors index 12, X, timeout 10/11, feng_1:R0007; authors index 112, Z, exact 10/10, feng_1:R0017 | X timed out at 3,600 seconds; the next 3,600-second X run would exceed the remaining shard wall. |
| Y2-12 | [15, 20, 71] | authors index 12, X, timeout 10/11, feng_1:R0011 | X timed out at 3,600 seconds; the next 3,600-second X run would exceed the remaining shard wall. |
| Y2-14 | [11, 66, 69] | authors index 12, X, timeout 10/11, feng_1:R0008 | X timed out at 3,600 seconds; the next 3,600-second X run would exceed the remaining shard wall. |
| Y2-18 | [31, 50, 55] | authors index 12, X, timeout 10/11, feng_1:R0010 | X timed out at 3,600 seconds; the next 3,600-second X run would exceed the remaining shard wall. |
| Y2-25 | [14, 25, 34, 63] | authors index 12, Z, exact 10/10, feng_1:R0013 | Z certified 10, but insufficient shard wall remained to launch a 3,600-second X run. |
| Y2-27 | [2, 7, 60, 67] | authors index 12, Z, exact 10/10, feng_1:R0018 | Z certified 10, but insufficient shard wall remained to launch a 3,600-second X run. |

Consequently the measured pass shares are 96.5% at m = 3 and 92.0% at m = 4, versus the authors' reported 98.5% and 93.0%. The four missing m = 3 and two missing m = 4 maps are exactly the rows above. The remaining m = 2 row accounts for its separate translation-weighted difference. FENG_V1 yields are 70.850872% and 94.229086%. The conditional all-missing-rescued calculation remains 71.371301% and 94.295444%, not a measured result.

The complete rerun records, including schedule parameters and physical witnesses, are in logs/feng_0.jsonl and logs/feng_1.jsonl. gap_feng_v1.csv and gap_feng_v1.json retain every newly launched schedule and its status for all 23 maps.

Historical YIELD2 evidence follows. It is unchanged.

# Remaining m = 2 to 4 gap, historical YIELD2 evidence

These 23 maps have no credited exact pair in the available records. The old jobs stopped at their global deadlines with queue entries remaining. They had 900 seconds per run. No new result is asserted here. All indices and ranks are zero based. A killed rank counts as launched, not completed.

| map | m | released sample or class | dead X | dead Z | ranks launched | exact runs | timeouts | killed | remaining difference |
|---|---:|---|---|---|---|---:|---:|---:|---|
| Y2-00 | 2 | Z:(0,11) | [] | [0, 11] | [0, 1, 2, 3, 4, 5, 6] | 7 | 5 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-01 | 2 | Z:(0,20) | [] | [0, 20] | [0, 1, 2, 3] | 1 | 3 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-02 | 2 | Z:(0,58) | [] | [0, 58] | [0, 1, 2, 3, 4, 5, 6] | 7 | 5 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-03 | 2 | Z:(0,67) | [] | [0, 67] | [0, 1, 2, 3] | 1 | 3 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-05 | 3 | 42 | [] | [36, 45, 47] | [0, 1, 2, 3] | 1 | 3 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-07 | 3 | 66 | [] | [26, 40, 46] | [0, 1, 2] | 0 | 3 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-08 | 3 | 71 | [] | [8, 13, 55] | [0, 1, 2, 3, 4, 5, 6] | 7 | 5 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-09 | 3 | 72 | [] | [8, 12, 32] | [0, 1, 2] | 1 | 3 | 0 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-11 | 3 | 77 | [] | [7, 11, 16] | [0, 1, 2] | 1 | 3 | 0 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-12 | 3 | 91 | [] | [15, 20, 71] | [0, 1, 2, 3, 4, 5, 6] | 7 | 5 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-13 | 3 | 134 | [] | [32, 33, 38] | [0, 1, 2] | 1 | 3 | 0 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-14 | 3 | 135 | [] | [11, 66, 69] | [0, 1, 2, 3, 4, 5] | 6 | 5 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-17 | 3 | 164 | [36] | [35, 40] | [0, 1, 2] | 0 | 3 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-18 | 3 | 185 | [] | [31, 50, 55] | [0, 1, 2, 3, 4, 5] | 6 | 4 | 1 | X timed out after Z certified 10; 900 s per run and global deadline |
| Y2-19 | 4 | 8 | [30] | [1, 10, 24] | [0, 1, 2] | 2 | 1 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-21 | 4 | 10 | [] | [15, 42, 45, 65] | [0, 1, 2] | 0 | 3 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-23 | 4 | 40 | [13] | [3, 8, 58] | [0, 1, 2] | 3 | 0 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-25 | 4 | 64 | [] | [14, 25, 34, 63] | [0, 1, 2] | 1 | 2 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-26 | 4 | 70 | [] | [52, 58, 60, 69] | [0, 1, 2, 3, 4, 5] | 6 | 0 | 0 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-27 | 4 | 77 | [] | [2, 7, 60, 67] | [0, 1, 2] | 0 | 2 | 1 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-29 | 4 | 101 | [20, 67] | [4, 56] | [0, 1, 2] | 0 | 2 | 1 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-31 | 4 | 108 | [12, 53] | [46, 51] | [0, 1, 2] | 0 | 2 | 1 | no completed qualifying Z; global deadline left queue ranks untried |
| Y2-33 | 4 | 140 | [5] | [2, 60, 62] | [0, 1, 2] | 0 | 2 | 1 | no completed qualifying Z; global deadline left queue ranks untried |

For each map the following entries give rank, basis, status, lower/upper bound and the record containing px/pz and witness data. Unlisted ranks through rank 15 were never launched.

## Y2-00

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L22.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L42.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L56.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L67.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L69.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L79.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L82.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L91.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L96.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L105.
- Rank 6, Z, exact, lb/ub 10/10, yield2_B:L113.
- Rank 4, X, timeout, lb/ub 10/12, yield2_B:L114.
- Rank 6, X, killed_at_deadline, lb/ub None/None, yield2_B:L124.

## Y2-01

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L23.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L31.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L47.
- Rank 2, Z, timeout, lb/ub 10/12, yield2_C:L63.
- Rank 3, Z, killed_at_deadline, lb/ub None/None, yield2_C:L79.

## Y2-02

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L23.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L43.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L58.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L68.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L70.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L81.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L83.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L94.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L98.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L106.
- Rank 6, Z, exact, lb/ub 10/10, yield2_B:L115.
- Rank 4, X, timeout, lb/ub 10/12, yield2_B:L116.
- Rank 6, X, killed_at_deadline, lb/ub None/None, yield2_B:L125.

## Y2-03

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L21.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L30.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L49.
- Rank 2, Z, timeout, lb/ub 10/12, yield2_C:L65.
- Rank 3, Z, killed_at_deadline, lb/ub None/None, yield2_C:L80.

## Y2-05

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L28.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L36.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L50.
- Rank 2, Z, timeout, lb/ub 9/12, yield2_C:L67.
- Rank 3, Z, killed_at_deadline, lb/ub None/None, yield2_C:L81.

## Y2-07

- Rank 0, Z, timeout, lb/ub 10/12, yield2_C:L29.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L51.
- Rank 2, Z, timeout, lb/ub 9/12, yield2_C:L68.

## Y2-08

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L24.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L44.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L60.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L71.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L77.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L84.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L88.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L95.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L99.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L107.
- Rank 6, Z, exact, lb/ub 10/10, yield2_B:L117.
- Rank 4, X, timeout, lb/ub 10/12, yield2_B:L118.
- Rank 6, X, killed_at_deadline, lb/ub None/None, yield2_B:L126.

## Y2-09

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L26.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L34.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L52.
- Rank 2, Z, timeout, lb/ub 9/12, yield2_C:L69.

## Y2-11

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L27.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L35.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L53.
- Rank 2, Z, timeout, lb/ub 9/12, yield2_C:L70.

## Y2-12

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L27.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L46.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L63.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L72.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L75.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L85.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L86.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L97.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L100.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L108.
- Rank 6, Z, exact, lb/ub 10/10, yield2_B:L119.
- Rank 4, X, timeout, lb/ub 10/12, yield2_B:L120.
- Rank 6, X, killed_at_deadline, lb/ub None/None, yield2_B:L127.

## Y2-13

- Rank 0, Z, exact, lb/ub 10/10, yield2_C:L25.
- Rank 0, X, timeout, lb/ub 10/11, yield2_C:L33.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L54.
- Rank 2, Z, timeout, lb/ub 9/12, yield2_C:L72.

## Y2-14

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L26.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L45.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L64.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L73.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L76.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L87.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L93.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L101.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L104.
- Rank 5, Z, exact, lb/ub 10/10, yield2_B:L109.
- Rank 4, X, timeout, lb/ub 10/12, yield2_B:L121.
- Rank 5, X, killed_at_deadline, lb/ub None/None, yield2_B:L123.

## Y2-17

- Rank 0, Z, timeout, lb/ub 10/12, yield2_C:L32.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L55.
- Rank 2, Z, timeout, lb/ub 10/12, yield2_C:L73.

## Y2-18

- Rank 0, Z, exact, lb/ub 10/10, yield2_B:L35.
- Rank 0, X, timeout, lb/ub 10/11, yield2_B:L59.
- Rank 1, Z, exact, lb/ub 10/10, yield2_B:L66.
- Rank 1, X, timeout, lb/ub 10/12, yield2_B:L74.
- Rank 2, Z, exact, lb/ub 10/10, yield2_B:L80.
- Rank 2, X, timeout, lb/ub 10/11, yield2_B:L90.
- Rank 3, Z, exact, lb/ub 10/10, yield2_B:L92.
- Rank 4, Z, exact, lb/ub 10/10, yield2_B:L102.
- Rank 3, X, timeout, lb/ub 10/12, yield2_B:L103.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L111.
- Rank 4, X, killed_at_deadline, lb/ub None/None, yield2_B:L122.

## Y2-19

- Rank 0, Z, timeout, lb/ub 9/11, yield2_C:L37.
- Rank 1, Z, exact, lb/ub 9/9, yield2_C:L48.
- Rank 2, Z, exact, lb/ub 9/9, yield2_C:L64.

## Y2-21

- Rank 0, Z, timeout, lb/ub 9/12, yield2_C:L39.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L57.
- Rank 2, Z, timeout, lb/ub 9/11, yield2_C:L74.

## Y2-23

- Rank 0, Z, exact, lb/ub 9/9, yield2_C:L38.
- Rank 1, Z, exact, lb/ub 9/9, yield2_C:L56.
- Rank 2, Z, exact, lb/ub 9/9, yield2_C:L66.

## Y2-25

- Rank 0, Z, timeout, lb/ub 9/11, yield2_C:L40.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L58.
- Rank 2, Z, exact, lb/ub 9/9, yield2_C:L71.

## Y2-26

- Rank 0, Z, exact, lb/ub 9/9, yield2_B:L47.
- Rank 1, Z, exact, lb/ub 9/9, yield2_B:L62.
- Rank 2, Z, exact, lb/ub 9/9, yield2_B:L78.
- Rank 3, Z, exact, lb/ub 9/9, yield2_B:L89.
- Rank 4, Z, exact, lb/ub 9/9, yield2_B:L110.
- Rank 5, Z, exact, lb/ub 9/9, yield2_B:L112.

## Y2-27

- Rank 0, Z, timeout, lb/ub 9/12, yield2_C:L41.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L59.
- Rank 2, Z, killed_at_deadline, lb/ub None/None, yield2_C:L75.

## Y2-29

- Rank 0, Z, timeout, lb/ub 10/12, yield2_C:L42.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L60.
- Rank 2, Z, killed_at_deadline, lb/ub None/None, yield2_C:L76.

## Y2-31

- Rank 0, Z, timeout, lb/ub 10/12, yield2_C:L43.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L61.
- Rank 2, Z, killed_at_deadline, lb/ub None/None, yield2_C:L77.

## Y2-33

- Rank 0, Z, timeout, lb/ub 9/12, yield2_C:L44.
- Rank 1, Z, timeout, lb/ub 9/10, yield2_C:L62.
- Rank 2, Z, killed_at_deadline, lb/ub None/None, yield2_C:L78.

