# Changelog

All notable changes to Judge are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/). Versions 0.1.0 to 0.3.0 are reconstructed from the git
history.

## [Unreleased]

### Added

Hardening of the claim test (CIRCUIT-benchmark runs/PLAN-claim-test-hardening.md and runs/claim-hardening-PREREGISTRATION.md). A claim test that fails before and passes after is no longer enough by itself; Warden now sends three more facts in `claim_test.after` (inside the existing hashed slot, no new ledger column), and the Judge reads them. All three are read only when given; an older Warden that gives none changes nothing, and the ACCEPT sentence then says what was not checked.
- A1 (`changed_lines`): a hunk of the change with executable lines that the claim test never runs is a hold.
- A2 (`hunk_revert`): a hunk whose undoing leaves the claim test passing is a hold (the test does not test that hunk).
- A3 (`mutants`): fewer than 70 percent (`MUTANT_KILL_SHARE`) of the decided small wrong variants of the changed lines caught is a hold; one decided variant is enough for the check to count (`MUTANT_MIN_DECIDED`, 1: a floor of 3 ignored the signal on one-line fixes in the toy end-to-end run).
Anything odd in a record that is given is unknown, never fine. New cases in `tests/test_claim_lines_rule.py`; no test edited then (one since, last line of this entry).
- Fixes from the independent review (CIRCUIT-benchmark runs/REVIEW-claim-hardening.md): a line record Warden could not read although the claim test passed is a hold (H1); every extra run `unknown` is a hold for A2 and A3, some unknown is not (H3); dropped statements and return values count in the A3 share only when no other kind of variant was decided (M2); the ACCEPT sentence names the real counts, an empty record no longer claims every part ran, and changed files Warden could not read are named (M3). Cases of my own A3 step edited to match: the sentence now gives counts, and variants that were all `unknown` are now a hold.
- Fixes from a second review, made when this work was brought onto main (2026-12-24, finding F-009). A small wrong variant the claim test missed always counts in the A3 share: a dropped statement or return value that survived was left out whenever another kind was decided, so one caught comparison beside nine missed dropped statements read as 1 of 1 and was accepted; it is 1 of 10 and a hold (step A8). The ACCEPT sentence adds how many more variants could not be told and how many were not run, and more results than Warden's `total` is a record that cannot be read (A9). A line record that counts no executable line no longer reads as "it runs every changed part", and a record marked unchecked that still carries results or line counts, or whose `unreadable` flag is not true or false, is a hold (A10). New cases in `tests/test_claim_lines_rule.py`; no test edited for these.
- Known limit. Warden makes the three records by running the claim test itself, and a claim test written to deceive can make them look complete (Warden's changelog says how). The rules here catch an honest claim test that is weak. They do not stop a dishonest one: the test is still the claimant's, as the ACCEPT sentence says.
- One existing test edited when this work was brought onto main after 0.29.0: `tests/test_signed_run.py`, `test_each_signature_still_checks_and_the_evidence_gets_the_same_verdict`, compared the Judge's reasons for the recorded signed run word for word. The recorded Warden sent none of the three facts, so the ACCEPT sentence now also says what was not checked; the test expects the recorded reasons with exactly that addition, and the recorded decision unchanged. The recorded run itself is not touched.

### Fixed

- The text at the top of `judge/seat.py` still described the 0.25.0 exception for skips of a missing optional package, which 0.28.0 removed. It now says what the code does: any test that did not run before holds a code change. Text only; no rule, verdict or version changed.

## [0.29.0] - 2026-12-24

Signed evidence. The Judge can refuse, in a live run, evidence that is unsigned, changed after signing, or signed for another run or change. `judge.seat:Judge`, its rules and its verdicts are the same as in 0.28.0.

### Added

- `judge decide` reads a signed package that names the run and change it was signed for (`binding`), with new options `--expect-run` and `--expect-change`, and refuses one made for another run or change, one with no binding when one is expected, and one with a binding when none is expected. The signature covers the binding and the SHA-256 of the evidence, not the evidence itself, because SIGNET takes at most 1 MiB in one message. This is the Judge's part of phase 2 of ROAD TO 1.0.0 must-have 2 (owner's OK of 2026-12-23); packages without a binding, plain evidence and every rule behave as before.
- `judge.signed_seat:SignedJudge`, a Judge seat for a live run in which only signed evidence counts (owner's OK of 2026-12-23). Plain evidence is always INSUFFICIENT; a signed package is checked as `judge decide --require-signed --expect-run --expect-change` checks it and then decided by the same rules. `judge.seat:Judge` and its rules are unchanged. New `tests/test_signed_seat.py`; `tests/test_independence.py` lists the new module's imports.
- ROAD TO 1.0.0 must-have 2, signed evidence, is done: EXECUTED 2026-12-24, a recorded run of the whole circuit with a real SIGNET under its own account (owner's OK of 2026-12-24). ACCEPT, REJECT and INSUFFICIENT once each; no seal, an edited seal and an old seal each refused. The records, SIGNET's registry and its log are in `tests/fixtures/signed_run/`, and the new `tests/test_signed_run.py` checks every signature and verdict again. README and `REVIEW.md` say so. No code, rule or version changed.

- README ROAD TO 1.0.0 must-have 2 records phase 1 as merged (2026-11-28, `a064cc1`); phase 2 (Warden signs) and phase 3 (recorded signed run) remain, each needing the owner's OK first.
- Owner's ruling of 2026-11-28 recorded in `REVIEW.md` and in README ROAD TO 1.0.0 must-have 1: an outside reviewer is someone who did not write, commit to or direct changes to this repository and is not the maintainer's own assistant. It replaces the assumption the guide made before. Documentation only; no code, rule or test changed.
- `REVIEW.md` after a red-team of the guide (2026-11-28): a section on who the Judge is meant to stop and who it is not, a stated assumption about who counts as an outside reviewer (the owner has not decided), nine more probes (a named test replaced at equal counts, `text_only` with an exit code, a look-alike letter and an upper-case folder in a test path, a grown Ghost baseline, an edit into `.git`, an unmeasured check, no attacks, a forged suite), the real run records to read, a note that install needs github.com, and two more questions (reading the input two ways, and the boundary). `tests/test_review_package.py` runs all the probes and checks that every section the guide points at exists. Documentation and one test file only; no code and no rule changed.
- `REVIEW.md`, a guide for an outside reviewer of the rules (must-have 1 of ROAD TO 1.0.0, prepared, not done: no review has been made), and `tests/test_review_package.py`, which runs the guide's fourteen probes against the Judge and keeps the guide's file names, README sections and wording honest. The README's ROAD TO 1.0.0 and WHAT DOES NOT WORK / NOT PROVEN point at it. Documentation and one test file only; no code and no rule changed.
- README ROAD TO 1.0.0, by the owner's decision of 2026-11-28: the three must-haves before 1.0.0 is tagged (an outside review of the rules, signed evidence, a recorded whole-circuit run) and the known limits 1.0.0 accepts. Documentation only; no code, rule or test changed.

### Changed

- The Warden pin moves from `2911c4719c6559ef341c0613d1abdbcda4d88494` to `1a2bd3bc3646b987da368d8a4f03d2fc0716d1e5`, the commit Warden's tag `v1.3.0` is on (Warden 1.3.0, CNS `v4.5.1` at both). 1.3.0 can have the Judge's evidence signed through SIGNET and have the Judge check it first; both are off unless asked for. Changed in `pyproject.toml` (the `warden` extra), the CI `warden` job, the README and the docstring of `tests/test_names_from_real_warden.py`. No Judge rule and no Judge version changed.
- The CNS pin moves from `v4.4.0` to `v4.5.1` (`37e336a9ce82f34c26e4e4d7d9ae9666596b5604`, a lightweight tag; the `cns` package is the same in both but for its version string) and the Warden pin from `cfb7c7270eca2c2a2e74c4c53f272361a416cf26` to `2911c4719c6559ef341c0613d1abdbcda4d88494`, the Warden commit that moves its own CNS pin to `v4.5.1`, three commits after its tag `v1.2.0` (still Warden 1.2.0, no Warden code changed), in `pyproject.toml`, the CI `warden` job, the README and the tests that state them. The two move together because pip refuses two different `cns` pins in one install. No Judge rule and no Judge version changed.
- The Warden pin moves from `2a0de6da1a1c6e1bd4e4f2afbdc6d7ca4e418fcd` to `cfb7c7270eca2c2a2e74c4c53f272361a416cf26`, the commit that Warden's tag `v1.2.0` is on (Warden 1.2.0, CNS `v4.4.0` at both; its signed run record also covers the receipt's approver key fingerprint and final verdict, and a confined suite that cannot read an editable install is told it was a refused read), in `pyproject.toml` (the `warden` extra, whose pin comment now says `Warden 1.2.0`), the CI `warden` job, the README and the docstring of `tests/test_names_from_real_warden.py`. Why: the stack moves to the tagged Warden 1.2.0, so a stack user can verify the approver fingerprint and final verdict, and the CNS repin bot takes the stack's Warden from this pin. No Judge rule, no Judge tag and no Judge version changed.
- The Warden pin moves from `249966e0e30d610f770516cb9dfa4462d9f834ea` to `2a0de6da1a1c6e1bd4e4f2afbdc6d7ca4e418fcd`, the commit that Warden's tag `v1.1.0` is on (Warden 1.1.0, CNS `v4.4.0` at both; it holds the record MAC and the fix for a false REJECT when a test id carries the temporary folder of a confined run), in `pyproject.toml` (the `warden` extra, whose pin comment now says `Warden 1.1.0`), the CI `warden` job, the README and the docstring of `tests/test_names_from_real_warden.py`. Why: a stack user needs a Warden whose version tells signing from non-signing, and the CNS repin bot takes the stack's Warden from this pin. No Judge rule, no Judge tag and no Judge version changed.
- The Warden pin moves from `6e1d02b9544c0fa96b41612f7edb9e9a4cc2b576` to `249966e0e30d610f770516cb9dfa4462d9f834ea`, the merge commit of Warden PR #98 (the opt-in `record_mac`; still Warden 1.0.0, CNS `v4.4.0`), in `pyproject.toml` (the `warden` extra), the CI `warden` job, the README and the docstring of `tests/test_names_from_real_warden.py`. Why: WATCHER_MCU already tests against `249966e`, and the CNS repin bot takes the stack's Warden from this pin, so the stack can name one Warden again. No Judge rule changed.
- The CNS pin moves from `v4.3.0` to `v4.4.0` (`3c33217`) and the Warden pin from `8c573b2` to `6e1d02b` (Warden PR #88, whose CNS pin is `v4.4.0`; still Warden 1.0.0), in `pyproject.toml`, the CI `warden` job, the README and the tests that state them. Why: the circuit moves to CNS `v4.4.0` together, because pip cannot install two CNS URLs. No Judge rule changed in this step.
- The Warden pin moves from `6feb031097c2d2ed0ad13844598c5ce5e4179e7b` to `8c573b267d238a3637154f069488adb23b240496`, the head of Warden's `main` (Warden PR #85 and #86: its CNS pin is `v4.3.0` and its ghost_tools pin is `fcff0a0`), in `pyproject.toml` (the `warden` extra) and `.github/workflows/tests.yml`. Why: the old Warden requires CNS `v4.2.0`, so the CNS repository's `stack` job could not install it next to CNS `v4.3.0`. No Judge code changed; the recorded whole-circuit run fixtures still describe the run made at `6feb031`. Pre-existing test edited: `tests/test_circuit_run.py::test_each_record_ran_the_live_circuit_at_the_pins` compared the records' Warden commit with the current pin; it now compares it with the commit the run was made at (`6feb031`), because the pin moved and the run was not repeated (it needs the owner's grant). Nothing else in the test changed. The README says the run was not repeated at the new pin.
- The Warden pin moves from `a0a8e36d8d672fe3f7f5be12445a18dd343e0ac0` to `6feb031097c2d2ed0ad13844598c5ce5e4179e7b`, the head of Warden's `main`, which holds both Warden PR #83 (the pytest runner names every test in `test_outcomes`) and PR #84 (ghost_tools `491b870`); Warden 1.0.0 at both, CNS `v4.2.0` at both. In `pyproject.toml` and the CI `warden` job. Reason: `a0a8e36` was cut before #83 merged, so the Warden the Judge was tested with sent no test names and 0.16.0's comparison by name never ran against it. New `tests/test_names_from_real_warden.py` runs the pinned Warden's suite runner and checks that it names its tests, that a swapped test is REJECTed and that the same tests are ACCEPTed. No Judge code changed and no test was edited.

### Changed

- The Warden pin moves from `0875be47808b3b7e2f1f99f9666d8b1441a2410c` to `a0a8e36d8d672fe3f7f5be12445a18dd343e0ac0`, Warden's ghost_tools pin move to `491b870` (Warden PR #84; Warden 1.0.0 at both; pin text and a CHANGELOG line only in Warden), in `pyproject.toml` and the CI `warden` job. Reason: the CNS repin canary needs every circuit seat on CNS `v4.2.0`, and the old Warden pinned a ghost_tools whose `cns` extra was `v4.1.0`. No code change, no test edited.
- The Warden pin moves from `0339c09a69497be2d2fc34d71872c8c8616c6668` to `3ed76136a8ad8c8a78ea8aaec4c5350026073f97`, the head of Warden's `main` after its ghost_tools pin move (Warden 1.0.0 at both; pin text only in Warden), in `pyproject.toml` and in the CI `warden` checkout in `.github/workflows/tests.yml`. Reason: `seat_pins` in the CNS `stack` job reports that the seats pin Warden at a different commit from the install file, and pip cannot install two commits of warden together. No version change, no code change and no test was edited.
- The Warden pin moves from `0e273bc543926c490cdad2c21124521c45aea28c` (Warden 0.16.6) to `0339c09a69497be2d2fc34d71872c8c8616c6668` (Warden 1.0.0, the merge commit that `v1.0.0` is tagged on), in `pyproject.toml` and in the CI `warden` job. The suite passes against it (1336 tests, `JUDGE_REQUIRE_WARDEN=1`). No Judge code and no Judge rule was edited. CNS stays at `v4.0.0`, which Warden 1.0.0 also pins.
- The Warden pin moves from `db210f94018575220ddebbd8e3139f4272d75ae0` to `b6d8ebb50f50c8c4d62a40a6bc66630f2c65d426`, the head of Warden's `main` after its second ghost_tools pin move (Warden 0.16.6 at both; pin text only in Warden). Reason: the CNS `stack` job needs every repository to name the same Warden commit. No Judge code or test changed.
- The Warden pin moves from `986f1d6ab1e103888a8b8a1c07706d4321dbc9c8` to `db210f94018575220ddebbd8e3139f4272d75ae0`, the head of Warden's `main` after its ghost_tools pin move (Warden 0.16.6 at both; pin text only in Warden). Reason: the CNS `stack` job needs every repository to name the same Warden commit. No Judge code or test changed.
- The CNS pin moves from the tag `v2.3.0` to the tag `v3.0.0` (`cns @ git+https://github.com/wking53214/CNS.git@v3.0.0`, comment `v3.0.0 = 31cb6f568219ef62cf3748701c895aa086abf1b8`, the commit the annotated tag peels to). The README line that names the pinned CNS and `tests/test_readme_ledger.py` (its two assertions on the pin text) move with it. No Judge code changed. The Warden pin is untouched.
- Documentation only, no code. The README no longer says the pinned CNS is `v2.2.0` (it is `v2.3.0`, as `pyproject.toml` says), and KNOWN DEFECTS gains item 4: look-alike folder names, `text_only: true` beside `exit_code: 0` and a space-padded `unmeasured` entry are ACCEPTed (reproduced 2026-11-11, parked, not fixed). No test was edited.
- The Warden pin moves from `84cb89bbab94f09b32cb27ffd2c2ca21308d6cb4` to `8704ee7c89e1536c6946132e4544c371cc82a4a2`, the head of Warden's `main` on 2026-11-11 (Warden 0.16.5 at both; in `warden/` only docstrings and help text differ between them, and beside that Warden's own ghost_tools pin, its documents, its tests and its CI file). Reason: the `stack` job in CNS installs the circuit at each repository's head, and pip cannot install two commits of warden together; this repository named the older one. The CI `warden` job checks out the same commit. No version change here, and no test was edited.

## [0.28.0] - 2026-12-02

### Removed

- The 0.25.0 exception for skips of a missing optional package (the owner's decision of 2026-12-02, from the CIRCUIT benchmark, runs/u3-missing-package-RESULT.md). It lifted the "some tests did not run" hold when every skip was `pytest.importorskip` of an absent package and no changed code file named that package. Naming was the only test of "unrelated": arm K5 had it ACCEPT a change that broke `rectangle`, reachable only through an unchanged module whose tests were the skipped ones. It also applied to none of 14 real projects screened, whose suites skip for other reasons too. Every skip now holds a code change again, as before 0.25.0. `tests/test_missing_package_skips.py`: the test that expected ACCEPT now expects the hold, and the K5 case is added.

## [0.27.2] - 2026-11-30

### Fixed

From the independent review's re-check (CIRCUIT-benchmark runs/REVIEW-upgrade.md, "Re-check after fixes"):
- B2: an id that carries a date as test data (`test_leap[2000-2-29]`, a duration, a date with no time) was still paired. Each id must now carry one full date and time (an ISO date-time, or one date and one time with seconds), and the new one must be the same or up to one day later than the one it replaces.
- B4: a helper module or a `conftest.py` that runs `doctest` named no collected file. Any `.py` file in the project that names `doctest` now keeps the prompt held (a scan that cannot finish keeps it held too).
- S5: a claim test run that ran must give its exit code.
New cases in `tests/test_review_fixes_0_27_1.py`; no test edited.

## [0.27.1] - 2026-11-30

### Fixed

Findings of the independent review of the upgrade (CIRCUIT-benchmark runs/REVIEW-upgrade.md):
- B2: the clock pairing read pytest's dash-joined parameter ids, `HH:MM`-like ids and ten-digit numbers as times, so a swapped test (`test_r[0-10-20]` for `test_r[5-10-20]`) was ACCEPTed. Only real calendar dates (`YYYY-MM-DD`, `MM-DD-YYYY` or `MM/DD/YYYY` with a 19xx or 20xx year) and clock times with seconds count now, and not when they touch other digits.
- B3: the missing-package skip exception never read a deleted file. A deleted file is now read as it was in the last commit; one that cannot be read keeps the hold.
- B4: the doctest exception applied when pytest's root lay above the project (every id carried a prefix) or when a collected test ran the examples through `doctest`. Now every collected id must name a file in the project folder, and no collected Python file may use `doctest`; otherwise which files were collected is unknown and the prompt holds.
- S4: an ACCEPT whose claim test only errored before the change says so ("could not run before the change"), instead of "failed".
- S5: the claim test's exit code must agree with its counts, a reason Warden wrote beside a run that ran is unknown, and `xpassed` (counted when given) at the end is unknown.
- S7: the skip exception needs pytest's whole message, `could not import 'X': No module named 'X'`.
New `tests/test_review_fixes_0_27_1.py`. Tests edited for this change, both added in this release series: `tests/test_claim_test_rule.py::test_an_unclear_final_result_is_held` (the reworded message and three new cases) and `tests/test_doctest_prompt.py::_judge` (it now writes the file its ids name), plus two new cases there.

## [0.27.0] - 2026-11-30

### Changed

- Test ids that differ only by a date or time are matched across the runs (the owner's decision of 2026-11-30, from the CIRCUIT held-out re-test: a test parametrized with the current clock got a new id each run, so every change, right or wrong, was REJECTed as "a test that passed at the start did not pass at the end (no longer there)"). A test that passed at the start and is gone at the end is paired when its id, with every date and time replaced (ISO date-times, dates written with `-` or `/`, `HH:MM[:SS]`, ten-digit Unix times from 2017 on; not dotted numbers, which read as versions), has as many gone ids at the start as new ids at the end, and all those new ids passed. Anything less exact is still lost. An ACCEPT then names how many ids were paired. New `tests/test_clock_ids.py`; no test edited.

## [0.26.0] - 2026-11-29

### Changed

- A claim test that only errored on the final tree (errors, nothing failed) is INSUFFICIENT, not REJECT: an import or fixture that broke shows neither that the change works nor that it does not. A claim test with a failure at the end is still REJECT. Reason: the held-out re-test of 2026-11-29 (CIRCUIT-benchmark-key heldout/retest) found four real fixes REJECTed because the claim test could not import a src-layout project (Warden now keeps the target's `pythonpath`). One test edited for this change: in `tests/test_claim_test_rule.py::test_a_claim_test_that_still_fails_after_is_harm` the case that had one error and no failure now also has one failure (an error alone is the new held case, `test_a_claim_test_that_only_errors_after_is_held_not_harm`).

## [0.25.0] - 2026-11-29

### Changed

- Skips for a missing optional package no longer hold a code change that does not touch it (the owner's decision of 2026-11-29, from the CIRCUIT benchmark: tqdm's pandas and keras tests, skipped because those packages were absent, held every change). The suite run's `skip_reasons` (Warden's pytest runner: each skipped test's id and pytest's message) is read, and `skip_reasons` joins `ROW_ATTRIBUTES` and the command line's suite fields. The "some tests did not run" hold is lifted only when nothing was xfailed, the tests are named, every skipped test has a message and the messages and the named skips agree, every message is pytest's `could not import 'X'`, every changed code file can be read and none names one of those packages as a word. The ACCEPT then carries a reason naming the packages and saying that what those tests check was not measured. An unreadable `skip_reasons` is unknown. New `tests/test_missing_package_skips.py`; no test edited.

## [0.24.0] - 2026-11-29

### Changed

- The doctest prompt holds only when the measured suite runs doctests from the file (the owner's decision of 2026-11-29, from the CIRCUIT benchmark: every edit to tqdm's `_tqdm.py` was held for its `>>>` examples, though tqdm never collects doctests). A written or replaced `.py` or `.pyi` file whose only test mark is the `>>>` prompt is no longer held when both suite runs name their tests (`test_outcomes`) and no test id of either run is from that file (pytest names a doctest `path::module.name`). Every other mark (`def test`, `class Test`, the words doctest and unittest) still holds, a file the suite did collect from still holds, and without test names at both ends nothing changes. New `tests/test_doctest_prompt.py`; no test edited.

## [0.23.0] - 2026-11-29

### Added

- The claim test rule (the owner's decision of 2026-11-29, from the CIRCUIT benchmark: a fix, a comment-only patch and a wrong patch were all ACCEPTed on one bug). The Judge reads `Evidence.claim_test` (CNS 4.4.0; Warden's `--claim-test`): a test file of the claimant's, run before the change and on the final tree. A code change (any written, replaced or deleted file that is not prose, links followed) is ACCEPTed only if the claim test failed or errored before it and, on the final tree, ran with at least one test passing and nothing failed, errored, skipped or xfailed. No claim test is INSUFFICIENT (`NO_CLAIM_TEST`); so is a claim test that passed before (it shows nothing), did not run, passed nothing or skipped part of itself at the end, and any result that is not a record, lacks a count or does not name its file by a lower-case sha256. Still failing at the end is REJECT. A prose-only change needs none. The ACCEPT's last reason names the claim test by its sha256 prefix and says it is the claimant's, so a weak test shows little; a prose-only ACCEPT keeps `NOT_A_CORRECTNESS_CHECK`. `claim_test` joins `ROW_ATTRIBUTES`, so the CNS connector's digest covers it. Under a CNS without the field, every code change is held. New `tests/test_claim_test_rule.py`.
- Tests edited for this change, each only where it asserted what this release changes: `tests/conftest.py::label_edits` gives hand-made evidence a claim test that showed the change unless the test sets `claim_test` (as it gives `edit_sources` labels since 0.9.0), so tests about other rules keep testing them; `tests/test_failed_ids.py::_accepted` adds the same claim test to its copy of the recorded run; `tests/test_circuit_run.py::test_the_same_evidence_judged_again_gets_the_same_verdict` now expects the recorded ACCEPT to be held for the missing claim test alone and the recorded hold to carry that reason too (the REJECT is unchanged); `tests/test_real_evidence.py::test_real_evidence_is_accepted` and `test_real_evidence_is_accepted_by_the_command_line` expect the two real records that change code to be held with `NO_CLAIM_TEST` as their only reason (exit 1); `tests/test_accept_is_not_correctness.py` (added in 0.22.0) was rewritten on hand-made evidence for both ACCEPT sentences. No fixture or recorded run was changed.

## [0.22.0] - 2026-11-29

### Added

- Every ACCEPT ends with one more reason, `NOT_A_CORRECTNESS_CHECK` in `judge/seat.py`: "what the change claims to do was not checked: this ACCEPT means no harm was found and nothing required was left unmeasured, not that the change is correct". Reason: the CIRCUIT benchmark of 2026-11-29 (CIRCUIT-benchmark, runs/bip-PySnooper-3-FINDING.md) saw an upstream fix, a comment-only patch that left the bug in place and a wrong patch all ACCEPTed with the same reason on one bug. No rule changed: the same evidence gets the same decision as before. New `tests/test_accept_is_not_correctness.py`. One test edited, for this change only: `tests/test_circuit_run.py::test_the_same_evidence_judged_again_gets_the_same_verdict` now expects the recorded reasons plus the new sentence for the ACCEPT record (the recorded run predates it); the fixture is unchanged.

## [0.21.0] - 2026-11-28

### Added

- Signed evidence, phase 1 of ROAD TO 1.0.0 must-have 2, the Judge only (owner's choice of 2026-11-28). `judge decide` reads a signed package (`{"evidence": ..., "signature": ...}`) and checks the signature against a SIGNET key registry before judging, with new options `--registry`, `--root-key`, `--registry-min-version` and `--require-signed`. Every failure (not signed, no registry, SIGNET missing, registry not trusted, purpose not listed, bad signature text, key unlisted, wrong purpose or revoked, evidence changed after signing) is INSUFFICIENT, exit 1, with its reason; bad usage is exit 2. Plain evidence is judged as before unless `--require-signed` is given. New module `judge/signed.py`; the checking itself is SIGNET's (pinned commit `f76b4ef`), not re-written here.
- Optional extra `signed` (SIGNET at a full commit) and a CI job `signed` that installs it with `JUDGE_REQUIRE_SIGNET=1`, so a missing SIGNET fails there instead of skipping. The runtime dependency is still CNS alone; `tests/test_independence.py` lets only `judge/signed.py` import SIGNET, and only three of its modules.
- `tests/test_signed_evidence.py`: real keys, real registries, real signatures; each rule was weakened by hand to check a test fails.
- README, "Signed evidence", with what a signature proves and does not (not truth or completeness; no binding to the change, so an older signed package could be shown again; the caller must pass the highest registry version it accepted).

## [0.20.0] - 2026-11-28

### Added

- ROAD TO 1.0.0 must-have 3, a recorded whole-circuit run, is done: EXECUTED 2026-11-28 with Warden `6feb031`, ghost_tools `6979db8`, SWIZZLE `c97e808`, ASSAY `385de1e` and Judge `173019a` (0.19.0) on CNS `v4.2.0`, three runs on a scratch project, ACCEPT, REJECT and INSUFFICIENT once each (README ROAD TO 1.0.0). The three Warden run records are kept in `tests/fixtures/circuit_run/` with this machine's folders replaced, and `tests/test_circuit_run.py` checks them against the pins and judges each one's evidence again.

### Changed

- The Judge reads `failed_ids`, the list of failing test ids Warden 1.0.0's pytest runner adds to each suite run, and holds a run (INSUFFICIENT) whose list names more failing tests than its counts hold, which includes naming a failure in a suite whose counts say none failed; a list that is not text is unreadable. `judge decide` accepts the field, so a record Warden printed can be judged again as it is; up to 0.19.0 it refused every such record as an unknown field. The field is in `ROW_ATTRIBUTES`, so the CNS connector's digest covers it. The owner approved reading the field on 2026-11-28 after a red-team of the two options; the cross-check is a new hold. Each part was weakened by hand and a test failed each time. `tests/test_failed_ids.py`.

## [0.19.0] - 2026-11-28

### Added

- Found by an outside check that put every file of twelve public projects, none written by this project's author, to the Judge as a written edit (README KNOWN DEFECTS 2 lists them with their commits): folder name patterns, a new kind of rule tried against each folder in the path, for a project's test folder named after it (`HashLib.Tests`, `PrimeService.Tests`, `core-tests`; the .NET and Delphi convention, so it holds in every language) and a folder that starts with `test` and a separator (`test-assets`, `test_helpers`); tcllib's shared test files (`*.testsuite`, `*.testsupport`, `*.testscript`, `*.test.data`, `*.test.out`) and Tcl test drivers (`test.tcl`, `mail-test.tcl`); ECBLUnit marks in COBOL; a Scheme `define-library` named for `test`; and `elm-tooling.json`. Held for a named human.
- Each new name, pattern and mark was weakened by hand (removed, one at a time) and a rule test failed every time.

### Changed

- README KNOWN DEFECTS 2 records the outside check, and one false hold it found: a Common Lisp line that starts with `(test ` is held even when `test` is only a local variable (cl-ppcre's `convert.lisp`). Left as it is, because the fix would loosen a rule.

## [0.18.0] - 2026-11-28

### Added

- Test conventions of the last languages KNOWN DEFECTS 2 named as missing: Elm, Gleam, Racket, Scheme, Common Lisp, Prolog, Pascal, Tcl and Visual Basic, and COBOL tests outside cobol-check (Micro Focus MFUnit, IBM zUnit). Test file name patterns (`FooTest.elm`, `*_test.gleam`, `*-test.rkt`, `test-*.scm`, `*-tests.lisp`, `*.plt`, `FooTests.pas`, `*.test` for tcltest, `FooTests.vb`), package and build files (`elm.json`, `elm-verify-examples.json`, `gleam.toml`, `info.rkt`, `Akku.manifest`, `*.egg`, `*.asd`, `pack.pl`, `fpmake.pp`, `*.lpi`, `*.lpk`, `*.dproj`, `*.dpk`, `all.tcl`, zUnit's `*.bzucfg`, MFUnit's `*.mfu`), and in-source test marks for each (elm-test imports and elm-verify-examples lines, gleeunit, Racket `module+ test` and rackunit, SRFI 64, FiveAM and its kin, plunit, FPCUnit, DUnit and DUnitX, tcltest, VB.NET test attributes, Rubberduck test modules, MFUnit entry points and zUnit calls). All are held for a named human. The README lists are regenerated from the code.
- Each new name, pattern and mark was weakened by hand (removed, one at a time) and a test failed every time.

### Changed

- A file extension may now carry the marks of more than one language. `.pl` is Perl's and Prolog's, so a `.pl` file is checked for both; before, the last language listed for an extension would have replaced the first. No extension listed before 0.18.0 had two languages, so no earlier rule changed.
- README KNOWN DEFECTS 2 no longer lists missing languages; what stays open is a test framework or dialect the marks do not name.

## [0.17.0] - 2026-11-28

### Added

- Test conventions of Fortran, OCaml, F#, Clojure, Erlang, Perl, Crystal, V, Ada, COBOL's cobol-check, shell (bats, shunit2) and PowerShell (Pester) (KNOWN DEFECTS 2, languages not listed). Test file name patterns (`*_test.f90`, `*.pf`, `*_test.ml`, `FooTests.fs`, `*_test.clj`, `*_SUITE.erl`, `*.t`, `*_spec.cr`, `*_test.v`, `*-test.adb`, `*.cut`, `*.bats`, `*.Tests.ps1`), package and build files (`fpm.toml`, `dune`, `dune-project`, `*.opam`, `project.clj`, `deps.edn`, `shadow-cljs.edn`, `bb.edn`, `tests.edn`, `rebar.config`, `erlang.mk`, `Makefile.PL`, `Build.PL`, `cpanfile`, `dist.ini`, `shard.yml`, `v.mod`, `alire.toml`, `*.gpr`), and in-source test marks for Fortran, OCaml, F#, Clojure, Erlang, Perl, Crystal, Ada, shell and PowerShell. All are held for a named human. The README lists are regenerated from the code.
- Build files of languages already listed that decide which tests run: .NET project files (`*.csproj`, `*.fsproj`, `*.vbproj`, `*.sln`, `Directory.Build.props`, `Directory.Build.targets`, `Directory.Packages.props`, `global.json`) and Elixir's `mix.exs`. Held for a named human.
- Each new name, pattern and mark was weakened by hand (removed, one at a time) and a test failed every time.

### Changed

- README KNOWN DEFECTS 2 no longer says the pinned Warden sends no test names: since the repin to `6feb031` its pytest runner does, and only the cargo runner gives none.

## [0.16.0] - 2026-11-27

### Added

- Tests compared by name (KNOWN DEFECTS 2): a suite run may carry `test_outcomes`, a list of (test id, outcome) pairs with outcomes `passed`, `failed`, `error`, `skipped`, `xfailed` or `xpassed`. When both suite runs carry it, a test that passed at the start and is gone or does not pass at the end is REJECT, even with every count equal. Names that disagree with the counts, or that are given at one end only, are INSUFFICIENT; a malformed list is unreadable. Read as an extra attribute (like `forged`), so `judge decide` accepts it in a suite object and the CNS connector digests it; no CNS change. Live once Warden fills it. `ROW_ATTRIBUTES` gains `test_outcomes` and `xpassed`. Held by `tests/test_outcomes_by_name.py`.

## [0.15.0] - 2026-11-27

### Changed

- KNOWN DEFECTS 2, Rust over-holding: a written or replaced Rust file with tests inside it is no longer held when, compared with the project's last commit, its `#[cfg(test)]` module (from that line to the end of the file) and its doc comments are unchanged and no added or removed code line contains `test`. A test attribute or test-making macro above the module, a block doc comment, a `#[doc]` attribute, an `include!`, a new file, a folder outside git or an unreadable committed copy keeps the hold. Other languages are unchanged. Held by `tests/test_rust_holds.py`.

## [0.14.1] - 2026-11-27

### Fixed

- KNOWN DEFECTS 2, missing listed files: by the owner's ruling of 2026-11-27, a written or replaced code file that is listed but not in the project folder is held as a check that could not run (INSUFFICIENT); up to 0.14.0 it was skipped. Meant for 0.13.0, but the commit was not in the merged pull request #49. `tests/test_embedded_tests.py::test_a_listed_file_that_is_not_in_the_folder_is_not_looked_at` is replaced by `test_a_listed_code_file_that_is_not_in_the_folder_is_held`. `tests/conftest.py` gains `place_listed_files`, which puts an empty copy of each listed file in the shared test folder, as a real Warden run leaves them; no assertion was changed.

## [0.14.0] - 2026-11-27

### Added

- Test conventions of C, C++, Objective-C, Zig, D, Dart, Haskell, Julia, R, Lua and Nim (KNOWN DEFECTS 2, languages not listed): test file name patterns (`*_test.cc`, `FooTest.cpp`, `*_test.dart`, `FooSpec.hs`, `test-*.R`, `*_spec.lua`), package and build files (`build.zig`, `build.zig.zon`, `dub.json`, `dub.sdl`, `pubspec.yaml`, `*.cabal`, `cabal.project`, `stack.yaml`, `package.yaml`, `Project.toml`, `Manifest.toml`, `runtests.jl`, `DESCRIPTION`, `.busted`, `*.rockspec`, `*.nimble`, `conanfile.txt`, `conanfile.py`, `vcpkg.json`, `CMakePresets.json`), and in-source test marks for each (GoogleTest, Catch2, doctest and Boost.Test macros and includes, Zig `test` blocks, D `unittest` blocks, Haskell doctests and test imports, Julia `@test`, R `testthat`, Lua `busted`, Dart test packages, Nim `unittest` and `runnableExamples`). All are held for a named human. The README lists are regenerated from the code.

## [0.13.0] - 2026-11-27

### Added

- `judge.lastcommit`: reads one file as it was in the commit HEAD names, straight from `.git` with `zlib` and `hashlib` (no git program). Follows HEAD, branch files, `packed-refs`, a `.git` file (linked worktree, submodule) and `commondir`; reads loose objects and version-2 packs with offset and ref deltas; checks every object against its id. Refuses, as unreadable, SHA-256 repositories, missing objects, links and submodules, blobs over 4 MiB and packs over 256 MiB. Added to the import allowlist in `tests/test_independence.py`.

### Fixed

- KNOWN DEFECTS 2, deleted files: a deleted code file is now read from the project's last commit and the run is held for a named human when it held tests (INSUFFICIENT). A deleted code file whose committed copy cannot be read is held as a check that could not run. `tests/test_embedded_tests.py::test_a_deleted_file_is_not_read`, which recorded the old gap, is replaced by `tests/test_deleted_files.py`.

## [0.12.0] - 2026-11-27

### Changed

- CNS pin `v4.1.0` -> `v4.2.0` (`670246fe5006ae15757f90e48350f57b53c56414`), which adds `Evidence.edit_sources`.
- Warden pin `26d8128ecd75c841125128533812763385dc7497` -> `0875be47808b3b7e2f1f99f9666d8b1441a2410c`, the merge of Warden's CNS `v4.2.0` repin (Warden 1.0.0 at both), in `pyproject.toml` and the CI `warden` job.
- `examples/accept.json` and `tests/fixtures/accept.json` carry `"edit_sources": [1]`; under CNS 4.2.0 an applied cycle with no labels is held.

### Fixed

- KNOWN DEFECTS 1 (a padded edit list without labels could be ACCEPTed) is closed: with the CNS pin at `v4.2.0` the field exists and the 0.9.0 hold applies. No rule changed.

## [0.11.0] - 2026-11-27

### Fixed

- A test written inside an ordinary source file is held for a named human like a test file (was KNOWN DEFECTS 2). The Judge reads each written or replaced code file in the project folder and holds the run when the file carries a test mark of its language: Rust `#[cfg(test)]`, `#[test]` or a doc-comment code block; a Python doctest, `def test...`, `class Test...`, `doctest` or `unittest`; Vitest in-source tests and `Deno.test(`; Elixir doctests and `ExUnit`; JUnit, kotlin.test, xUnit, NUnit, MSTest, XCTest, Swift Testing, PHPUnit, Minitest, RSpec and Test::Unit. A file that is there but cannot be read (not a regular file, or over 4 MiB) is held as a check that could not run. A deleted file, and a listed file that is not in the folder, are not read. `tests/test_embedded_tests.py`.

### Changed

- `tests/test_readme_patterns.py::test_a_test_inside_an_ordinary_source_file_is_not_recognised_as_the_readme_says` asserted the old gap (ACCEPT); it is now `..._is_held_as_the_readme_says` and asserts the hold, with the file in a real folder.

## [0.10.0] - 2026-11-26

### Changed

- Test recognition covers other languages (was KNOWN DEFECTS 2). Held for a named human, like Python's: test files named
  by the usual conventions of JavaScript and TypeScript (`*.test.js`, `*.spec.ts` and the jsx, tsx, mjs, cjs, mts, cts
  forms), Go (`*_test.go`), Java, Kotlin, Scala, Groovy, C#, Swift and PHP (`*Test` or `*Tests`), Ruby (`*_spec.rb`,
  `*_test.rb`), Rust (`*_test.rs`, `tests.rs`) and Elixir (`*_test.exs`); the folders `spec`, `specs`, `e2e`, `cypress`,
  `.cargo` and `.azure-pipelines`; and the files that decide which tests exist and how they run (`Cargo.toml`, `build.rs`,
  `rust-toolchain(.toml)`, `go.mod`, `go.work`, `pom.xml`, Gradle files, `Gemfile`, `Rakefile`, `.rspec`, `tsconfig.json`,
  `CMakeLists.txt`, `meson.build`, `justfile`, test-runner configs such as `jest.config.*`), plus `.gitignore`. The Rust names
  match what Warden protects.
- The "some tests did not run" rule holds a change to any file that is not prose (it looked only at `.py` files).
- Still not caught, and recorded as KNOWN DEFECTS 2: a test written inside an ordinary source file (Rust `#[cfg(test)]`,
  a Python doctest), a test file named against its language's convention, and languages not listed. A name that only looks
  like a test (`Latest.java`) is held: the patterns err towards holding.
- Pre-existing tests changed to the new behaviour: `tests/test_readme_patterns.py` (the gap test became
  `test_files_of_other_languages_are_held_as_the_readme_says` and
  `test_a_test_inside_an_ordinary_source_file_is_not_recognised_as_the_readme_says`; the skipped-rule test now expects a
  hold for every non-prose file) and `tests/test_strict_evidence.py::test_gitignore_is_not_the_git_folder` (held, still not
  harm). New: `tests/test_languages.py`. Version 0.10.0.

## [0.9.0] - 2026-11-26

### Added

- The Judge reads `Evidence.edit_sources` (CNS 4.2.0): one label per entry of `changed`, the number of the cycle whose
  applied proposal made it or the word "finish". A run is held (INSUFFICIENT) when the labels are not one per edit, name a
  cycle that applied nothing, leave an applied cycle without an edit, say "finish" without a finisher after a converged
  loop, are out of order (cycles in order, then the finisher's), or put one file twice under one label. A label that is
  neither a whole number nor "finish" is held; labels that are not a list are unreadable.
- Owner's decision of 2026-11-26: when the installed CNS declares the field, a run with no labels in which some cycle
  applied an edit is held. Under an older CNS (the pinned `v4.1.0`) no governor can say, so nothing changes until the pins
  move. A run whose only edits are the finisher's is not held for missing labels (left open).
- `judge.seat.CNS_DECLARES_EDIT_SOURCES`, and `edit_sources` in `ROW_ATTRIBUTES`, so the CNS connector digests the labels.
- Tests: `tests/test_edit_sources.py`. `tests/conftest.py` gains `label_edits`, which gives hand-made evidence the labels a
  Warden on CNS 4.2.0 would write, only when the installed CNS declares the field; the recorded runs get hand-added labels
  the same way (`tests/test_real_evidence.py`, `LABELS`), because they were recorded before Warden said so.

### Changed

- `tests/test_finisher_ran_gap.py`: the known-limit test now expects a hold when the installed CNS declares the field and
  the old ACCEPT otherwise. Version 0.9.0 (`pyproject.toml`, README).

## [0.8.0] - 2026-11-26

### Changed

- A run with edits whose project folder (named in `target`) is not on the machine running the Judge is held as INSUFFICIENT,
  because the symbolic-link check could not run. An empty `target`, or one that names a file, is held the same way. Up to 0.7.0
  such a run could still be ACCEPTed, with "the check for symbolic links did not run" among its reasons (KNOWN DEFECTS 3 in
  0.7.0, now closed). Owner's decision of 2026-11-26. A run with no edits needs no folder, and harm still outranks the hold.
- `examples/accept.json` and `tests/fixtures/accept.json` name `.` as `target`, so they are ACCEPTed when `judge decide` runs
  from a real folder.
- Tests: hand-made evidence names a real temporary folder (`tests/conftest.py`), and recorded evidence is pointed at it before
  it is judged; the recorded files themselves are unchanged. New: `tests/test_missing_project_folder.py`. Version 0.8.0.

## [0.7.0] - 2026-11-26

### Fixed

- A file inside a folder whose name starts with `.ghost` (`.ghost_cache/data.json`, at any depth, in any case) is Ghost's own
  bookkeeping and is now harm (REJECT), like a `.ghost_*` file. It was ordinary code and ACCEPTed. Was KNOWN DEFECTS 3.
- `.hg`, `.svn`, `__pycache__`, `.mypy_cache` and `.pytest_cache` join the folders an edit may not reach (REJECT), matching the
  folders Warden refuses. They were ACCEPTed.
- A path that reads as a test, Ghost, version-control or environment path once look-alike letters from another script are
  swapped for Latin ones is held for a named human (INSUFFICIENT). A short hand-made list of Cyrillic, Greek and non-ASCII Latin
  letters is used; it only tightens, and a path in another script that reads as nothing protected is judged as before.
- A suite marked `text_only` that also gives an exit code is held (INSUFFICIENT) as a contradiction. It was ACCEPTed.
- `judge.cns_connector.JudgeGate` reads the evidence once into a frozen copy, digests that copy, and has the Judge decide the
  same copy. Before, the Judge read the original again, so a mapping whose `items` and `get` disagree could get `PASS` under
  the digest of a record that is `TERMINAL_BREACH`, and an attribute on a suite's class was judged without being digested.
  `judge.seat.ROW_ATTRIBUTES` names every attribute the Judge reads, and a test holds it to the code. Digests of ordinary
  evidence are unchanged.
- The CNS comment in `pyproject.toml` no longer names `v3.0.0` beside the `v4.1.0` pin.

### Changed

- KNOWN DEFECTS: items 3 and 4 are closed; a space-padded `unmeasured` entry is trimmed by the stated rule and is not a defect.
  A new item 3 states that a run whose project folder is missing can still be ACCEPTed (unchanged, owner decision).
- Tests: `tests/test_round9_hardening.py`. Version 0.7.0 (`pyproject.toml`, README).

## [0.6.0] - 2026-11-12

### Changed

- Judge reads `Evidence.finisher_ran`. When it is exactly `False` and no cycle applied anything, a listed edit is a contradiction
  and the run is held as INSUFFICIENT. `True` and `None` (older evidence) behave as before, so no existing record changes its
  verdict. A value that is not `True`, `False` or `None` is unreadable and held. This reverses the earlier owner decision to defer
  adopting the field. The gap for runs where some cycle did apply an edit stays open and is documented (README KNOWN DEFECTS 1).
- `tests/test_finisher_ran_gap.py` now holds the new behaviour and the remaining limit.
- Version 0.6.0 (`pyproject.toml`, README).

## [0.5.7] - 2026-11-11

Not tagged. A pin move only. No Judge code, rule or test changed.

### Changed
- The Warden pin of the `warden` extra and of the CI `warden` job moves from 0.16.5 (`8704ee7c89e1536c6946132e4544c371cc82a4a2`) to 0.16.6 (`4869ca3ccb5433cf6bb448e20e43042aadcf389c`), which ignores `git replace` refs in every git call it makes. The tested-set lines are not moved.
- Version 0.5.7 (`pyproject.toml`, README).

## [0.5.6] - 2026-11-04

Not tagged. A pin move only. No Judge code, rule or test changed.

### Changed
- The Warden pin of the `warden` extra and of the CI `warden` job moves from 0.16.4 (`1a263fbefd164dff40b7064ab5381cda281694f2`) to 0.16.5 (`84cb89bbab94f09b32cb27ffd2c2ca21308d6cb4`), which refuses a pinned stack manifest that omits any of the five circuit members, WARDEN included. The CI tested set is not moved. The CNS pin (`v2.3.0`) is untouched.
- Version 0.5.6 (`pyproject.toml`, README).

## [0.5.5] - 2026-10-30

Not tagged. Tests, documentation and one message string. No Judge rule changed, and `_is_baseline` was not touched.

### Added
- `tests/test_harm_is_never_a_hold.py`: for each of nine harm classes (a violated SWIZZLE attack, false SWIZZLE proofs, a false ASSAY key, ASSAY below its floor, ASSAY numbers that contradict, a grown Ghost baseline, a changed baseline path, an edit outside the project, code changed with no final suite), evidence that also carries a changed test file and a new minor finding must give REJECT, name the harm and contain no hold sentence. Each test fails under a local mutation of `judge/seat.py` that turns that harm into a hold when a test file is also changed (the mutation is `harm.append(` becoming `(unknown if judging else harm).append(` at that one site; the nine sites are in the commit message). Also a test that unreadable evidence is checked before harm.

### Changed
- The ACCEPT sentence said "no edit left the project". It is a plain message string, so it now says "no edit that Warden applied left the project (what the suite itself did is not measured)". No test matched the old text; the recorded runs of the old circuit keep it as they were written.
- README: the sentence that said the pinned CNS `v2.0.0` does not declare `ghost_severity` and that `judge decide` rejects such a record was false (the pin is `v2.2.0`); it now says what is true and names the test. WHAT DOES NOT WORK says that unreadable evidence is checked before harm, that the CNS connector maps INSUFFICIENT (a hold for a named human included) to `RETRY`, which cannot clear a hold, and what "no edit that Warden applied left the project" covers. KNOWN DEFECTS gains the `.ghost*` folder edge (documented only). The 2026-10-22 self-hosting paragraph is labelled as a dated record of the old circuit. `STACK.md` spells the repository `JUDGE` in its link.
- The Warden pin of the `warden` extra and of the CI `warden` job moves from 0.16.3 (`cb45681ea80f845fb8f23bb091bda7f587c6a547`) to 0.16.4 (`57f7bb7b12314f0ba30697cff9a846c749e3d606`). No Judge rule was edited for it. The CI tested set is not moved.
- Version 0.5.5 (`pyproject.toml`, README).

## [0.5.4] - 2026-10-30

Not tagged. Documentation, a docstring, a test comment and the Warden pin. No Judge rule changed, and `_is_baseline` was not touched.

### Changed
- The Warden pin of the `warden` extra and of the CI `warden` job moves from 0.16.2 (`df212db32c230a00cf4100038637be873262a816`) to
  0.16.3 (`cb45681ea80f845fb8f23bb091bda7f587c6a547`). No Judge code was edited for it. The CI tested set is not moved.
- `STACK.md` says the circuit is five repositories (ASSAY, ghost_tools, SWIZZLE, Warden, Judge), that any actor's real change enters through Warden's claim seat, that DRAFTER, BURNISH and WATCHER_MCU are released from the circuit, that a bare `--stack` still requires all six checkouts, and that every run declines eight Ghost checks (the count is eight because ghost_tools 1.10.11 lists the ledger as declined under `--no-ledger`, not because Warden declined a new check).
- The README no longer says "One of seven repositories" or lists the Drafter and Burnish as seats of the circuit (WHAT THIS IS,
  WHAT IT DOES NOT OWN, the `warden tagteam` example, which now uses the claim seat). The Warden pin history is stated as history. The
  recorded runs of the old circuit are labelled as such. The Homepage URL and one issues URL in `pyproject.toml` and the README
  spell the repository name `JUDGE`.
- The `judge/cns_connector.py` docstring said INSUFFICIENT maps to `RETRY` because "something was not measured; bring the
  missing evidence and ask again". INSUFFICIENT also means, in the two cases ruled on 2026-10-28, that the change is held for a named human.
  The docstring says both.
- A comment in `tests/test_owner_rulings.py` said "pinned CNS (2.0.0)"; the pin is v2.2.0, which declares `ghost_severity`.
  The docstring now says what happens under 2.2.0 and under 2.0.0. No assertion changed.

## [0.5.3] - 2026-10-30

Not tagged. No code changed; the Warden pin moved. One commit per step.

### Changed
- Stage 3 wave 2 step 1: the `warden` extra and the CI `warden` job move together from Warden 0.16.1
  (`fade3ca5ee6435393d0588782929ff8de72f988f`) to Warden 0.16.2 (`df212db32c230a00cf4100038637be873262a816`), which refuses a
  `--stack` folder that holds a seat the pinned manifest omits even when `--claim-commit`, `--claim-diff`, `--drafter` or
  `--finisher` supplies the seat. The suite passed (JUDGE_REQUIRE_WARDEN=1) against CNS 2.2.0 and that Warden. No test was
  edited.
- Stage 3 wave 2 step 2: version 0.5.3 (`pyproject.toml`, README version line) and this entry.

## [0.5.2] - 2026-10-30

Not tagged. No code changed; the pins moved. One commit per step.

### Changed
- Pin22 step 1: the CNS pin is the tag `v2.2.0` (`cns @ git+https://github.com/wking53214/CNS.git@v2.2.0`, comment
  `v2.2.0 = ce6bd05578a7a3e3cafa0cfa1e9a2cca8a5f171f`, a lightweight tag), from `v2.1.0`. The `cns` package at v2.2.0
  equals v2.1.0 except its version string. The `warden` extra and the CI `warden` job move together from Warden 0.15.1
  (`fe9c8b35778de680d04b2a57775ac6a6831f4799`) to Warden 0.16.1 (`fade3ca5ee6435393d0588782929ff8de72f988f`). The suite
  passed (JUDGE_REQUIRE_WARDEN=1) against CNS 2.2.0 and that Warden. Pre-existing test edited under the exact-behaviour
  rule, asserting the old pin text and nothing else changed:
  `tests/test_readme_ledger.py::test_the_readme_gives_the_cns_migration_note_and_the_pin_names_its_commit`.
- Pin22 step 2: version 0.5.2 (`pyproject.toml`, README version line) and this entry.
- Runs seated with this Judge by Warden now carry eight declined checks (`mutate`, `kernel`, `structure`, `tests`,
  `project`, `secrets`, `correlate`, `ledger`), not seven, because ghost_tools 1.10.11 lists the ledger as declined under
  `--no-ledger`. Judge states no such count in its text and its code is unchanged.

## [0.5.1] - 2026-10-29

Not tagged. No code changed; the pins moved. One commit per step.

### Changed
- Pin21 step 1: the CNS pin is the tag `v2.1.0` (`cns @ git+https://github.com/wking53214/CNS.git@v2.1.0`, comment
  `v2.1.0 = fde931ffa89aebec95647742256ad53033bd3d02`), from `v2.0.0`. The `warden` extra and the CI `warden` job move
  together from Warden 0.14.0 (`68f2a955f486a8ebb230c4395c88f7e99ee47c48`) to Warden 0.15.1
  (`fe9c8b35778de680d04b2a57775ac6a6831f4799`). The suite passed (JUDGE_REQUIRE_WARDEN=1) against CNS 2.1.0 and that
  Warden. Pre-existing test edited under the exact-behaviour rule, asserting the old pin text and nothing else changed:
  `tests/test_readme_ledger.py::test_the_readme_gives_the_cns_migration_note_and_the_pin_names_its_commit`.
- Pin21 step 2: version 0.5.1 (`pyproject.toml`, README version line) and this entry.

## [0.5.0] - 2026-10-28

Not tagged. Two REJECT outcomes become INSUFFICIENT by the owner's explicit rulings of 2026-10-28, so Warden holds the result by
digest for a named human (`warden keep`) instead of putting the tree back for good. They are rulings, not defects, and they
loosen the Judge; nothing else in `_decide` changes: harm is still found first, unknown is still not approved, the verdict is
deterministic and the Judge never raises. Both commits carry the trailer "Borderline: reviewed by author before commit".
The CNS pin stays `@v2.0.0`; the new field is read by duck typing and works with and without it.

### Changed
- Step 1 (rule 1): "tests or test settings were changed (<paths>)" moves from harm to unknown and now ends "; the machine does
  not approve that; a named human keeps or drops the held result". A change to Ghost's baseline or any other `.ghost_*` file is
  still harm, an edit outside the project is still harm, and harm still outranks the hold. The README's "Any change to a test
  file is rejected" became the hold. Rule-5 edits, each asserting INSUFFICIENT where it asserted REJECT for a test-file edit and
  nothing else: `tests/test_strict_evidence.py::test_a_listed_judging_file_rejects_whatever_the_scope_or_suite` (its
  `reasons[0]` became `any(...)` because the cycle contradiction of its own evidence is listed first),
  `tests/test_strict_evidence.py::test_test_file_deletion_with_equal_pass_count_is_rejected_even_if_warden_forgot_to_list_it`,
  `tests/test_strict_evidence.py::test_judging_paths_are_caught_by_their_shape` (21 parameters),
  `tests/test_judge.py::test_a_fixture_or_specimen_is_judging_material_even_under_a_code_grant` (6),
  `tests/test_real_evidence.py::test_a_prose_file_pytest_collects_as_a_doctest_is_judged_like_a_test` (6; `testing.txt.` is not
  prose, so under its documentation grant the harm "code changed" still outranks the hold and that parameter asserts REJECT on
  that), `tests/test_readme_patterns.py::test_every_file_name_the_readme_lists_is_rejected_when_edited` (42),
  `tests/test_readme_patterns.py::test_every_folder_the_readme_lists_is_rejected_when_edited` (24),
  `tests/test_readme_patterns.py::test_setup_cfg_is_rejected_as_the_readme_says`,
  `tests/test_readme_patterns.py::test_a_java_test_in_a_test_folder_is_rejected_as_the_readme_says`,
  `tests/test_red_team_round2.py::test_protected_paths_are_rejected` (60; the 4 `.ghost_` paths still assert REJECT),
  `tests/test_red_team_round2.py::test_symlink_to_a_protected_file_is_protected`,
  `tests/test_red_team_round2.py::test_symlinked_directory_into_tests_is_protected`. Twelve test functions, 161 parameters
  flipped to INSUFFICIENT; the test names were kept as rule 5 requires.
- Step 2 (rule 2): the Ghost "none new" rule reads `Evidence.ghost_severity` (CNS 2.1.0: finding id to the scanner's own word,
  `None` from a Warden older than the field) through `getattr`. A new finding whose word is `minor` or `informational`, compared
  stripped and lower-cased, is unknown ("N new finding(s) of minor or informational severity (ids) are held for a named human");
  `major` or `critical` is harm as before; no mapping, an id missing from it, a field that is not a mapping, or any other word
  (Warden's critical/high/medium/low remap included) is harm as before, because an id with no readable severity is harm. A mixed
  set is harm. `_HARM_SEVERITIES` (SWIZZLE's attack scale, where `medium` is harm) is untouched; the new `_HELD_GHOST_SEVERITIES`
  carries a comment that the two scales are different. `judge decide` accepts a `ghost_severity` key only when the installed CNS
  declares the field; under the pinned CNS 2.0.0 such a record is turned away as an unknown field (INSUFFICIENT, exit 1).
- Step 3: version 0.5.0 (`judge --version`, README), this entry, README WHAT WORKS entries naming the tests, WHAT DOES NOT WORK
  / NOT PROVEN restated for severity and for the field the pinned CNS lacks, KNOWN DEFECTS 2 reworded for the hold. No ledger
  entry: no defect was fixed.

### Added
- `tests/test_owner_rulings.py`: both rulings held to the code, including a replay of the falsifier's two-rule record on the
  Ghost Tools repository (`patched2/02-e5eccc0`, a changed test file and one new `minor` finding), reconstructed as
  `tests/fixtures/held/falsifier_02_e5eccc0.json` with its real finding ids; it ends INSUFFICIENT with both sentences in the
  record's order, and REJECT as before without Ghost's word. The fixture's `notes` say which values the record did not carry.

## [0.4.11] - 2026-10-24

Five steps from the round-6 independent audit. Each defect was reproduced before it was changed.

### Fixed
- Step 1: the "some tests did not run, so a code change cannot be shown safe" rule listed only the edit kinds `write` and
  `delete` (`judge/seat.py`), so a lone `replace` edit to a `.py` file with skips before and after was ACCEPT while the same
  edit as `write` was INSUFFICIENT. It now uses the set of known kinds (`write`, `replace`, `delete`); an unknown kind was
  already INSUFFICIENT. Failing-first tests in `tests/test_strict_evidence.py` cover every kind, case and spacing variants, the
  unknown kind and the cases that stay ACCEPT.
- Step 5: `judge --verbos decide FILE` ran, and `--vers` and `--hel` were taken as `--version` and `--help`, because argparse
  accepts any unambiguous prefix of a long option. Both parsers now set `allow_abbrev=False`, so a prefix is a usage error
  (exit 2). Failing-first tests in `tests/test_cli.py`; the full spellings still work.

### Changed
- Step 2: the README no longer says "any path shaped like a test". A new section "What counts as a test, exactly" lists the
  folders, file names and file name patterns copied from `judge/seat.py`, and states that the "some tests did not run" rule looks
  only at `.py` files. KNOWN DEFECTS lists what the audit reproduced as ACCEPT (JavaScript, TypeScript, Go, Java and Ruby test
  files, a Rust source file, `Cargo.toml`, `.gitignore`); language support is not extended. New `tests/test_readme_patterns.py`
  holds the README lists to the code and documents the gap.
- Step 3: the comments in `judge/seat.py` (module docstring and `_cycle_contradictions`) that said CNS has no `finisher ran` field
  now say CNS 2.0.0 has `Evidence.finisher_ran` and that the Judge does not read it, by the owner's decision, so the gap stays
  open. New `tests/test_finisher_ran_gap.py` holds those statements. No code behaviour changed.
- Step 4: the README's SELF-HOSTING section cites the CNS repository's `docs/evidence/SELFHOSTING_2026-10-23.md` (on its branch
  `claude/horsemen-production-status-5wsndb` until merged): run 1 FINISH_REJECTED because the finisher wrote a test count into
  the README (fixed in the finisher), run 2 ACCEPT with 7 gaps and 42 Ghost findings standing, and what that does not mean.
  Rule-5 edit: `tests/test_readme_ledger.py::test_self_hosting_says_it_predates_the_current_rules_and_links_the_cns_repository`
  pinned the old sentence "No fresh run on the current commits is recorded yet"; it is replaced by two tests, one holding the new
  paragraph with the evidence numbers as constants and one keeping the old assertions that still hold.
- Step 5: the Warden test pin moved from `b57b81e1c98333c43d422666c89a8fcf3ae6eaca` (Warden 0.13.9) to
  `9ecd1124e6c1b1c4ad7daed37b17f9009662dd9d` (Warden 0.13.10), in the `warden` extra of `pyproject.toml` and the `ref:` of the
  Warden CI job. CNS stays `@v2.0.0`; `pip check` is clean.

## [0.4.10] - 2026-10-22

Three changes, nothing else: the CNS pin (step 1), the Warden test pin (step 2) and the README (step 3). No Judge code changed
and no existing test was edited.

### Changed
- The CNS pin moved from the tag `v1.9.0` to the tag `v2.0.0`: `cns @ git+https://github.com/wking53214/CNS.git@v2.0.0`, with
  the commit the tag peels to (`b13e5d2f9e0e4291725f82794b89117c3d840ac1`) in a comment on the pin line. The suite passes against
  the installed cns 2.0.0 (its `direct_url.json` shows `requested_revision` `v2.0.0` and that commit) with no change to a test.
- The Warden test pin moved from `380894f0304ef40587dd29efd41b4ceccf94a5d3` (Warden 0.13.8) to
  `b57b81e1c98333c43d422666c89a8fcf3ae6eaca` (Warden 0.13.9), in the `warden` extra of `pyproject.toml` and the `ref:` of the
  Warden CI job. pip resolves one CNS (v2.0.0) with Warden installed and `pip check` is clean. The `Warden.git` spelling is unchanged.
  Judge pins no other sibling.
- The README was rewritten to state what works (each line names a test or CI job), what does not work or is not proven, the open
  defects, what broke and how it was fixed, what has and has not been recorded about the circuit governing this repository, and
  the limits code cannot fix. The sections "WHAT IS BEAUTIFUL", "WHAT IS IMPLEMENTED", "WHAT IS PROVEN", "WHAT REMAINS OUTSTANDING"
  and "CLAIMS VS REALITY" were removed: their content is either in the new sections or could not be shown. The install section
  warns that the bare name `judge` on PyPI is another project. The README and the header of this file no longer say whether
  release tags exist.

### Added
- `tests/test_readme_ledger.py`: the README keeps its required sections in order, every test it names exists, every ledger entry
  cites a version and date in this file, the CI jobs it names are in the workflow, it uses no marketing words or em dash, its
  install lines never use a bare package name, and its self-hosting paragraph says the recorded runs predate the current rules.

### Known defects found while writing the README (open, listed in the README)
- An edit of kind `replace` on a `.py` file does not trigger the "some tests did not run" rule, which lists only `write` and
  `delete`; with skips before and after, a lone `replace` edit is ACCEPTed. No fix yet.
- The comments in `judge/seat.py` that say the CNS `Evidence` shape has no `finisher ran` field are out of date: the shape
  now has `finisher_ran`. Judge does not read it, and adopting it is deferred.

## [0.4.9] - 2026-10-22

Two changes, nothing else: the Warden test pin (step 1) and delivery of the decision (step 2).

### Fixed
- Delivery of the decision is now handled in every case instead of only a broken pipe. The 0.4.8 closed-pipe fix set
  `sys.stdout = None`, which (a) made `judge decide FILE >&-` end in an `AttributeError` traceback (`'NoneType' object has no
  attribute 'flush'`) and `judge decide - <&-` end in one for `read`, (b) left an ACCEPT written to a full device ending in an
  `OSError` traceback (exit 1, or exit status 120 with buffered output), while the same ACCEPT into a broken pipe exited 0, and
  (c) was process-global, so a program calling `judge.cli.main()` in-process after a broken pipe kept `sys.stdout = None` and lost
  its later prints. Now `main` never replaces `sys.stdout`; the rule is: the reader left (broken pipe) keeps the earned code
  quietly; standard output closed or a failed write prints one plain line to standard error and exits 1 for every decision, so an
  ACCEPT that was not delivered exits 1 (it was overstated before that a closed standard output is never an error); a closed or
  unreadable standard input prints one plain line and exits 2. After a failed write the process's real standard output is closed so
  the interpreter's flush at exit cannot fail again (exit status 120). The `cli.py` docstring and the README exit-code table state
  the rule. New tests in `tests/test_cli.py` run the real command with a closed stdout, a closed stdin, a full device
  (`/dev/full` opened for writing as the child's stdout), and a broken pipe for ACCEPT and REJECT, with and without
  `PYTHONUNBUFFERED`, and check `sys.stdout` is untouched after an in-process `main()`; all but the broken-pipe regression guards
  fail on the 0.4.8 code. No pre-existing test was edited.

### Changed
- The Warden test pin moved from `1636e1a21f124eedbf6e158db95dc75344f4308d` (Warden 0.13.7) to
  `380894f0304ef40587dd29efd41b4ceccf94a5d3` (Warden 0.13.8, not tagged), in the `warden` extra of `pyproject.toml` and the
  `ref:` of the Warden CI job. The `Warden.git` spelling and the CNS tag `@v1.9.0` are unchanged.

## [0.4.8] - 2026-10-21

### Changed
- The Warden test pin moved from `0c1ea567f0b69586cfd735f82260774aec9552bb` (Warden 0.13.6) to
  `1636e1a21f124eedbf6e158db95dc75344f4308d` (Warden 0.13.7, not tagged), in the `warden` extra of `pyproject.toml` and the
  `ref:` of the Warden CI job. The `Warden.git` spelling and the CNS tag `@v1.9.0` are unchanged.
- The CI `lint` job (ruff and mypy) now runs on Python 3.11, 3.12 and 3.13 instead of 3.12 only.

### Fixed
- `judge decide FILE | head` no longer ends in a `BrokenPipeError` traceback (and exit 1 even for an ACCEPT) when the reader closes the
  pipe. A closed standard output is handled quietly and the exit code stays the one the decision earned. The documented recipe
  (`os.dup2` onto `os.devnull`) is not used because `tests/test_independence.py` keeps `os` out of the Judge; the command drops
  `sys.stdout` instead, which also stops the flush at exit from raising. New tests in `tests/test_cli.py` run the real command
  with a closed pipe.

## [0.4.7] - 2026-10-21

### Changed
- The CNS pin is now spelled by release tag, `cns @ git+https://github.com/wking53214/CNS.git@v1.9.0`, with the commit the tag
  peels to (`da18e411743d4e3b0e783105394d845fb1c16746`) in a comment. It is the same CNS release as before.
- The Warden test pin moved from `decc3c3b5af479ad0eef3df4d66dbcb21e90897c` (Warden 0.13.5) to
  `0c1ea567f0b69586cfd735f82260774aec9552bb` (Warden 0.13.6, not tagged), in the `warden` extra of `pyproject.toml` and the
  `ref:` of the Warden CI job.

## [0.4.6] - 2026-10-21

### Changed
- The CNS pin moved from `5252ceebe98185f7be81212d988055ccf9884568` (v1.8.0) to `da18e411743d4e3b0e783105394d845fb1c16746` (v1.9.0).
- The Warden test pin moved from `36e98433f4928b7d12905f02b56e55ee1943b56e` (Warden 0.13.4) to
  `decc3c3b5af479ad0eef3df4d66dbcb21e90897c` (Warden 0.13.5, not tagged), in the `warden` extra of `pyproject.toml` and the
  `ref:` of the Warden CI job.
- `origin/main` (PR #15) was merged into this branch. Its conflicts in `README.md` and `pyproject.toml` were resolved by
  keeping this branch's full-commit pins and Warden-as-test-extra layout.

## [0.4.5] - 2026-10-21

### Changed
- The Warden test pin moved from `580f659` (Warden 0.13.3) to `36e98433f4928b7d12905f02b56e55ee1943b56e` (Warden 0.13.4), in the
  `warden` extra of `pyproject.toml` and the `ref:` of the Warden CI job. Warden 0.13.4 requires every instrument root to be a
  git checkout with a readable version.
- No test or fixture needed a change for Warden 0.13.4: the whole suite passes against it unchanged, with nothing skipped.

## [0.4.4] - 2026-10-21

### Fixed
A round-3 fuzzing audit found hand-made evidence that was ACCEPTed although something was unknown. Real Warden does not
produce any of it today; "unknown is not approved" is now true for it too.
- `suite_before: null` was ACCEPTed and silently skipped every before and after comparison. The starting suite must now be
  present, must have run and must be green (`failed` 0, `errors` 0, exit code 0), else INSUFFICIENT with the reason named.
  A starting suite with `failed: 5, errors: 3, exit_code: 1`, or `ran: false`, was ACCEPTed too; the same rule covers it.
- A suite with `exit_code: 0` beside `returncode: 1` was ACCEPTed because the first exit-code name present won. Every exit-code
  name present is now read; any disagreement, or a value that is not a whole number, is INSUFFICIENT.
- An unknown `scope` (`"banana"`, `""`) or an unknown edit `kind` was ACCEPTed when only prose files changed. Both are now
  INSUFFICIENT (known scopes: `documentation`, `code`, `all`; known kinds: `write`, `replace`, `delete`). `target` must be text.
- A cycle list whose last cycle was `REFUSED`, `PUT_BACK` or `SUITE_RED`, with edits listed, was ACCEPTed. A last cycle that
  stopped the loop without converging is now INSUFFICIENT. Warden judges only converged runs, whose last cycle is
  `NOTHING_TO_PROPOSE`; `tests/test_in_the_loop.py` shows with the real loop that a never-converging, refused, put-back or red
  run is never handed to the Judge.
- Protected-path gaps: pytest collects `test*.txt` as doctests by default, so `testing.txt`, `tests.txt` and the like are now
  judged like tests (REJECT). `venv/`, `env/`, `.tox/`, `.nox/`, `.eggs/`, `node_modules/` and `site-packages/` are now environment
  folders like `.venv/` (REJECT, edit outside the project).

### Added
- Captured real evidence: `tests/fixtures/real/` holds the nine evidence shapes the real Warden loop produced (one applied
  cycle, two cycles, one cycle with two edits, a declined proposal then an applied cycle, a finisher only, an applied cycle then
  a finisher, nothing to propose, a removal commented out, with and without a finisher), and `tests/fixtures/accept.json` is a
  copy of `examples/accept.json`. `tests/test_real_evidence.py` checks that every one is ACCEPTed (also through the command line)
  and that each way of altering the fields the Judge reads, alone and stacked, is not.

### Changed
- The Warden test pin moved from `9d9a71d` (Warden 0.13.2) to `580f659336818b4a5a2c0ca235d2344012536426` (Warden 0.13.3), in the
  `warden` extra of `pyproject.toml` and the `ref:` of the Warden CI job.
- No existing test was edited.

### Known limit (documented, not fixed)
- The clause "a listed edit that no `APPLIED` cycle explains" cannot fire when a finisher may have run: a converged run ends on
  `NOTHING_TO_PROPOSE` whether or not a finisher then edited files, so any listed edit can be blamed on the finisher. It catches
  hand-made evidence only, and the earlier wording that it protects real evidence is withdrawn. Closing it needs a
  `finisher ran` field in the CNS `Evidence` shape, which is a change to CNS and the owner's call.

## [0.4.3] - 2026-10-21

### Changed
- Warden test pin moved from `ec551d8` (Warden 0.13.1) to `9d9a71d1bc3195f0abd9aee8fe553cc09838b684` (Warden 0.13.2), in the
  `warden` extra of `pyproject.toml` and in the `ref:` of the Warden CI job. Warden 0.13.2 refuses a ghost scan with no root and
  enforces instrument roots; the real-loop tests were run against it.

## [0.4.2] - 2026-10-17

### Fixed
- `judge decide` on input nested deeply enough to exhaust the JSON decoder (about 100,000 open brackets) raised an
  uncaught `RecursionError`: a traceback and exit 1. It is now a usage error, exit 2, like other undecodable input.
- `cycles` and `declined` were required by the command line but never read by the decision, so evidence that
  contradicted itself (`cycles` empty beside a listed change, an outcome such as `REVERTED`, declined removals with no
  declined cycle) was still accepted. The decision now reads both. It names a contradiction and returns INSUFFICIENT
  for: a cycle outcome it does not know, two cycles with one number, more `APPLIED` cycles than listed edits, listed
  edits that no `APPLIED` cycle explains (unless a converged loop, ending on `NOTHING_TO_PROPOSE`, could have had a
  finishing change, whose edits belong to no cycle), and `declined` entries with no `DECLINED` cycle. A wrong type in
  either field is unreadable evidence. Declined entries beside an applied change are normal and still accepted.
  Real-loop tests (finish-only, declined plus applied, applied plus finish) show Warden's own evidence is unaffected.
  (This entry first cited "the saved record of a real run", which was not in the repository; the captured evidence is
  now under `tests/fixtures/real/`, added in 0.4.4. The clause for listed edits that no `APPLIED` cycle explains cannot
  fire on a converged run when a finisher may have run; see 0.4.4.)
- The README and this file said no release tags exist; an older tag `v0.10.0` does, and the text now says so.

### Changed
- Three existing tests built evidence with an `APPLIED` cycle and no listed edit, which is the contradiction now caught;
  their evidence carries a `NOTHING_TO_PROPOSE` cycle instead and their assertions are unchanged.
- Every GitHub Action in the workflow is pinned to a full commit (`actions/checkout` v4.2.2, `actions/setup-python`
  v5.6.0), guarded by `tests/test_ci_pins.py`. The `lint` extra pins ruff (0.17.1) and mypy (2.4.0) to exact versions.
  The Warden test-time pin is unchanged.

## [0.4.1] - 2026-10-17

### Changed
- The Warden test-time pin moved from `2cf0eec` (Warden 0.12.0) to `ec551d8e10f82b6e3e681593a97011ae517d360b`
  (Warden 0.13.1, untagged), in `pyproject.toml` and in the `ref:` of the CI Warden job.
- Warden now pins CNS by the same full commit as Judge, so `pip install -e ".[dev]"` resolves without conflict
  (the earlier `ResolutionImpossible` is gone). The `--no-deps` workaround is removed from the CI Warden job.

## [0.4.0] - 2026-10-17

### Added
- `judge` command line: `judge --version` and `judge decide EVIDENCE.json` (or `-` for standard input). It prints the
  decision as JSON. Exit code 0 means ACCEPT and nothing else; 1 is any other decision; 2 is a usage error.
- `python -m judge`, the same command.
- `judge.__version__`, read from the installed package metadata, so `pyproject.toml` is the single source of the version.
  The Verdict's `judge` field now names the running version (`judge 0.4.0`).
- Standard `logging` at the decision seam (logger `judge`): the decision at INFO, each reason at DEBUG, unreadable
  evidence at WARNING. The package installs only a `NullHandler`; the command line sends logs to standard error (`-v`, `-vv`).
- `examples/accept.json`, a documented decision input.
- `CHANGELOG.md`.
- Ruff and mypy configuration and CI gates; Python 3.13 in the CI matrix and the classifiers.
- A CI job that checks out Warden at the pinned commit and runs the whole suite with `JUDGE_REQUIRE_WARDEN=1`, so the
  real-loop and contract tests cannot be silently skipped.

### Changed
- Dependencies now say what is true: the runtime dependency is CNS alone (`cns.seat`, `cns.gate`, `cns.suite`). Judge
  imports no Warden code. Warden moved to the test-time extra `warden` (also in `dev`), still pinned to a full commit.
- CNS is pinned to a full commit (the v1.8.0 commit) instead of the tag.
- The independence test is now an allowlist of the imports each module may make, so any new import fails it. The old
  denylist could not catch a false claim.
- `tests/test_cns_connector.py` takes `Verdict` and `SuiteRun` from CNS instead of Warden.
- README and STACK.md no longer claim Judge imports `warden.roles` or depends on Warden alone; hard-coded test counts removed.

### Fixed
- Six mypy errors: Optional arithmetic on suite counts in `judge/seat.py` and untyped gate attributes and a `decide`
  argument in `judge/cns_connector.py`. `JudgeGate.name` and `.position` are now plain attributes, as `cns.gate.Gate` declares.

## [0.3.0] - 2026-10-10

### Added
- Hardening of the evidence checks: protected files (tests, test settings, CI, lockfiles, Dockerfiles), Ghost's baseline,
  ASSAY's floor, and the suite's exit code (a5c14d8).

### Changed (later commits shipped under 0.3.0 without a version bump)
- Text-only suite counts can no longer produce a plain ACCEPT (2026-10-11).
- INSUFFICIENT puts the tree back and holds the result; README corrected (2026-10-12).
- A fixture or specimen folder is judging material (2026-10-14).
- The shared rows (`Evidence`, `Verdict`, `SuiteRun`) come from CNS 1.7.0, later 1.8.0 (2026-10-15).
- `judge.cns_connector`: the Judge as a CNS gate at the OMEGA end, with tests that the decision code does not import it (2026-10-16).
- The Warden pin moved several times, the last to an untagged 0.12.0 commit (2026-10-17).

## [0.2.0] - 2026-10-09

### Added
- The Judge fails closed: unknown is not approved (133732a).
- `requires_contract = "1"` on the seat (b562a52).

## [0.1.0] - 2026-10-08

### Added
- The Judge: the third party that decides ACCEPT, REJECT or INSUFFICIENT from the evidence of a whole run.
- Reads ASSAY's grade of Ghost: reject below the floor, insufficient if it is missing.
