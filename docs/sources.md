# Sources, versions and notices

This repository contains independent automation, factual experiment records and derived figures. It fetches upstream distributions into a local ignored cache. It does not redistribute the images, analyzer binaries, input programs, upstream source trees, solver packages, witness files, or full transcripts. Consult individual file headers and upstream licenses for reuse. The code license here covers the original scripts only.

| Reference | Reproduction source | Version and scope |
|---|---|---|
| Liew, Cogumbreiro and Lange, [OOPSLA 2024](https://doi.org/10.1145/3689797) | [Faial](https://gitlab.com/umb-svl/faial/), [artifact 12666682](https://zenodo.org/records/12666682) | artifact-855.tar.gz, MD5 93dda4fb9f34b64c548cfee6f795c79e, SHA-256 38a470eba3246a42627df3b150628f9b6e18f9d971d371ef196390571fc2f107. Use the archived image, no inferred Git commit. Tables 1 to 4 and the image's CUDA datasets. |
| Dacík and Vojnar, [TACAS 2025](https://doi.org/10.1007/978-3-031-90660-2_20) | [RacerF svcomp25](https://github.com/TDacik/RacerF/tree/svcomp25), [binary 14507645](https://zenodo.org/records/14507645) | Tag resolves to 96fb1bd88e30f953714c9bfb62fadef3cf58a6f3. racerf.zip MD5 450e0adc22bb60ede523d83d53286f82. No rebuild of Frama-C. |
| [SV-COMP 2025](https://doi.org/10.1007/978-3-031-90660-2_9) | [2025 benchmark archive](https://zenodo.org/records/15012096), [raw RacerF rows](https://sv-comp.sosy-lab.org/2025/results/results-verified/racerf.2024-12-17_18-36-24.results.SV-COMP25_no-data-race.NoDataRace-Main.xml.bz2.fixed.xml.bz2.table.html) | Use every row in the 1,029-task paper roster, including the voided task. SHA-256 values of the 1,029 YAML files and corresponding inputs are in configs/sv25.csv. |

## Component licenses

* The Zenodo record for OOPSLA carries CC BY 4.0 metadata. Docker bundles include separately licensed works. Cite the authors and the linked records. The OOPSLA image includes CUDA kernels from the [CAV 2014 study](https://doi.org/10.1007/978-3-319-08867-9_15), GitHub projects, OpenMM and Megatron-LM. Keep upstream terms with the inputs. No NVIDIA installation is needed.
* RacerF is MIT licensed. See the linked tag and the separate upstream Frama-C and bundled dependency notices. The result priority follows the [BenchExec RacerF adapter](https://github.com/sosy-lab/benchexec/blob/main/benchexec/tools/racerf.py) by Dirk Beyer and Tomáš Dacík, Apache-2.0. We independently parse the output and do not bundle BenchExec. Benchmark licenses vary by directory and file. The 2025 data release states Other (Open).
* The project is an independent reproduction. Table entries taken from the papers and event classifications derived from the published task sets are labelled in configs and docs. Files ending in signals.csv contain status flags and hashes of uncompressed local log bytes. The CUDA dependency records replace potentially identifying file and kernel strings with a hash, retaining the order and multiplicity of observations.

## Changes to experiment execution


The FaialAA container driver is run in full for the target. Its packaged baseline records are excluded from the scores. RacerF uses the competition wrapper for the combined run and its own setup, preprocessing and single-pass command for the independent strategy runs. No witness validator was executed.

## Bund et al., APLAS 2026

[Proceedings chapter](https://doi.org/10.1007/978-981-92-8387-3_4) · [extended author version with Appendix G](https://arxiv.org/abs/2609.00246) · [conference volume](https://link.springer.com/book/10.1007/978-981-92-8387-3). Published online 27 November 2026. The print volume is dated 2027.

* [Goblint author binary](https://zenodo.org/records/24822513) from the SV-COMP 2027 submission, goblint.zip SHA-256 39892b943677261a53fbd7af5fa1ec378b1ce43f31dd8418b0de3252a6bb4a79, reports tag svcomp27 and [commit 69e8eb70b00ffe102e535e8d10c308e2f691b2ec](https://github.com/goblint/analyzer/tree/69e8eb70b00ffe102e535e8d10c308e2f691b2ec). Goblint is MIT licensed. See its LICENSE and separate library notices, including APRON.
* The challenge programs use the initial public GitLab submissions by Daniel Bund to SV-Benchmarks. [Once, MR 1778](https://gitlab.com/sosy-lab/benchmarking/sv-benchmarks/-/merge_requests/1778) pins b728d86d3e3b810a6015ac3ddd001ddf32b3ba52. [Barriers, MR 1779](https://gitlab.com/sosy-lab/benchmarking/sv-benchmarks/-/merge_requests/1779) pins 42df49aff4a73a2fa766508e2f7d16eaf75b7555. [Locked creation, MR 1777](https://gitlab.com/sosy-lab/benchmarking/sv-benchmarks/-/merge_requests/1777) pins bb4423f67230fd237fcf8c50c9aac503b4bfc013. Read the upstream SPDX notices. Many task sources are MIT, build files may be Apache-2.0 and some early submissions lack individual notices. No blanket license is assumed.
* The paper gives no target commit, exact target CLI or individual file hashes. Appendix G.3 gives other tools' options. This is a reconstruction using the authors' implementation and all 90 tasks in the initial submissions. Each of the six feature/property groups matches the published positive and negative counts. The descriptive filenames differ from the anonymous IDs in Tables 5–6. For the 12 barrier race-property cases we use the .c inputs as in the appendix and replay the YAML-designated .i inputs separately. The later 25/31/34 grouping would have the same total as 28/26/36.
* Verification uses the shipped common and level00 JSON files, LP64, the corresponding shipped specification, and 300 seconds per invocation. See scripts/run_gob.py for the exact arguments. Input archives and benchmark programs are obtained from their original sources and are excluded from this repository.

## Figure typography

The plotting script reads [FandolSong Regular](https://ctan.org/pkg/fandol) from the CTAN archive (Fandol team, GPL version 3 with font exception, SHA-256 a3820003227d4abe31fe28b493200d94a849ccfd078b50a019264f70353020b0). scripts/chart_font.py converts only the Chinese glyphs used in the figure to quadratic outlines for searchable PDF text and stores the temporary subset under .cache. No standalone font is distributed. Latin text and numerals use STIXGeneral supplied by Matplotlib.
