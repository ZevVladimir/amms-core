---
paths:
  - "src/amms/core/datasets/**"
---

# Observational data (decided 2026-12-10, user)

- Raw obs files live **in the package**: `datasets/data/<source>/`, committed verbatim
  (never edited, never renamed), plus `SOURCE.md` per source dir. Read via
  `importlib.resources`. `/groups` only later, for large or private/unpublished data
  (never commit author-private files: amms-core visibility undecided).
- **One module per paper** (`datasets/<source>.py`, like `patel2020.py`): reader + that
  source's quirks; returns a canonical container per observable. Build only `ObsSFH`
  now; no generic obs schema/registry until 2–3 sources show what varies.
- Directory = where the numbers came from (who handed them over), not who did the
  analysis; `SOURCE.md` "Original analysis" credits the latter.
- Obs data never goes through `products.py` (tiny, instant to read, no dataset_id).
- SOURCE.md template adopted: user wrote it at `datasets/README.md`. Proposed (not yet
  confirmed) 2026-12-10: replace `Committable` with `Status` (published |
  author-supplied + permission date | unpublished) and `Lives` (package | obs_root), plus
  per-file `sha256` when not in git.
- **Non-committable data (proposed, build on first such file):** reader + SOURCE.md stay
  in package; file under a `/groups` obs root (new `machines.yaml` tier + env override);
  sha256 in SOURCE.md verified on load (git commit no longer pins it); figures record
  file + sha in `extra["inputs"]`; never in releases/shares without owner permission.
- **Author-supplied numbers ≠ published.** Massana + Ruiz-Lara files were sent by the
  authors → user to ask permission before committing (git history is forever; scrub
  needed if amms-core ever goes public). Until then: untracked.

## massana2022/ (files observed 2026-12-10)

- Massana, P., et al. 2022, MNRAS 513, L40–L45; 2022MNRAS.513L..40M;
  10.1093/mnrasl/slac030; user citekey `massanaSynchronizedDanceMagellanic2022`.
  **G. Besla is a co-author** → permission question goes to Besla first. Methods = §3
  "SFH calculation"; global SFH = §4.1; Fig. 2. Never commit the Zotero BBT JSON export
  (local paths, Zotero user id); copy bibcode/DOI/citekey into SOURCE.md.
- **Advisor plan (2026-12-10):** two model variants — inner 0.5 kpc excluded vs included.
  Open (asked user): projected-on-sky R (recommended; Massana excluded along the LOS) vs
  disk-frame cylindrical R vs current 3D r (`b12_analysis/sfh_orbits_b12` cell 7 `load_sfh`, silent mismatch); and
  outer radius / whether "included" = r<2 kpc or all SMC.

- `Massana22_Fig2_SFR_table_completeness25.txt` (sent by Massana): SMC global SFH, 126
  contiguous bins 0.03–13.9 Gyr lookback, asymmetric lo/hi absolute. **Units 10^-9
  Msun/yr/pc^2 (Σ_SFR, not SFR)** → ×1e-3 to Msun/yr/kpc^2.
- **"Global" = 68 of 74 SMASH Voronoi bins, 6 shallow central (crowded) bins excluded**
  (Massana+22 §4.1). B12 SMC "<2 kpc" is roughly the excluded region → region mismatch.
  Normalising area not in the paper text → ask Massana. Until then compare **shapes**
  (normalised over a common window); only the ~0.45 Gyr peak + ongoing fall in B12's ~1 Gyr.
- `completeness25` most likely = 50% completeness at **M_I = 2.5** (paper's cut), not
  25% — inferred, confirm with Massana.
- Massana Fig. 2's LMC curve = Ruiz-Lara+2020b **global** LMC — not in hand.

## ruizlara2020/ (user moving files there 2026-12-10; from Ruiz-Lara, not Massana)

- `RuizLara_region_{north,south}_SFH.txt`: same edges as each other and as Massana,
  symmetric `err_SFR`; sfr−err < 0 in 2 (N) / 8 (S) bins — don't clip in the reader.
  Units 10^-9 Msun/yr/pc^2 (user confirmed from figure). Edges carry fp noise
  (`0.0700000000001`) → cross-file compare with `np.isclose`. N/S work deferred (user:
  revisit when recreating the full Fig. 2); ties to `b12.LMC_BAR_SPLIT`.
