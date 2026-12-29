# AGENTS.md: working rules for this repository

For AI coding agents, and for anyone running the generator scripts. The design itself is in
[docs/SPEC.md](docs/SPEC.md); read its status block, §7 (work plan) and §9 (open questions) first.

## Ground rules

1. **Everything an agent creates is a draft until the owner approves it.** Approval is recorded in
   SPEC §6a (the "Passed" column, ticked by the owner).
2. **The printer is read-only.** Query Klipper/Moonraker, never send commands that move or change it.
3. **The owner edits `docs/SPEC.md` and saves `CAD/kossel.FCStd` themselves.** Before touching either, run
   `git status` and `git diff docs/SPEC.md`, and commit the owner's changes on their own first.
4. **`CAD/kossel.FCStd` is the live CAD.** Change it only through `CAD/scripts/assemble_kossel.py`
   (headless), which backs it up first and only adds or replaces objects named `KV_*`. The one exception is an object of
   the owner's that the owner asked to have removed: it is listed by label in the script's `OWNER_REMOVE`; a shape of the owner's put right on request is in `FIX_MOUNT` / `FIX_COVERS`. Never run it
   while FreeCAD has the file open: check for a running FreeCAD process, and if there is one, wait.
5. **Never overwrite or regenerate the owner's hand-edited files:** everything in `CAD/effector/`, and
   the study files in `CAD/review/` (`toolboard_mounts_r2.FCStd`, `motor_check.FCStd`,
   `option1_worst.FCStd` and their backups). The owner's slicer projects reload STLs from `CAD/review/`.
6. **Cleanup is limited** to the generators' own leftovers: `CAD/enclosure_*.FCBak`,
   `CAD/enclosure.*.FCBak` and `CAD/scripts/__pycache__`. Never delete `kossel.*.FCBak`.

## Design constraints for printed parts

- Must fit a 195 × 235 mm bed. No cut sheet panels, no sewing.
- ABS, 0.4 mm nozzle, 0.2 mm layers; no overhang beyond 45° in the print pose (no supports).
- Heat-set inserts M3 × 5 × 4: Ø4.4 hole, at least 5 deep, at least 1.3 wall.
- Keep: the 3-screw bed mount, the optical endstops, the PEI sheet's tab, the 680 mm towers, the spool
  outside the chamber.

## Running the scripts

FreeCAD runs headless from its Flatpak (no GUI, and do not use the offscreen GUI):

```sh
flatpak run --filesystem=home --filesystem=/tmp --command=freecadcmd org.freecad.FreeCAD CAD/scripts/<script>.py
```

Scripts print `CHECK` and `REPORT` lines; read them, they are the tests. A part must be valid and one solid.

| Change in | Run, in this order |
|---|---|
| Cage D (`cage_d.py`, `spool_mount.py`) | `cage_d.py` → `hardware.py` → `assemble_kossel.py` |
| Enclosure (sockets, ledge, lid, door, clamp strips) | `enclosure_skeleton.py` → `hardware.py` → `assemble_kossel.py` |
| Toolhead (`adaptor.py`, `toolboard_mount_*.py`) | the part's script → `upper_assembly.py` → `hardware.py` → `assemble_kossel.py` |

- Shared parameters and the list of approved STLs are in `CAD/scripts/enclosure_geom.py`
  (`APPROVED_STLS`, `ACCENT_STLS`). An STL in that list is exported to `STLs/Top_Cage/` (cage parts, `CAGE_STLS`) or `STLs/Enclosure/`, any other to
  `CAD/review/`. Toolhead scripts name their output folder themselves.
- Running `cage_d.py` rewrites approved STLs with mesh noise; restore them with
  `git checkout -- STLs/Enclosure/ STLs/Top_Cage/` unless the geometry really changed.
- `render_kossel.py` redraws `docs/kossel-canopy.png` (the README picture) from `kossel.FCStd`; rerun it after a
  merge that changes how the printer looks. Pictures that SPEC shows live in `docs/images/` (some scripts redraw theirs there); pictures of dropped
  drafts go to `archive/docs_wip/`.
- `assemble_kossel.py` writes its backup to `archive/cad_backups/` and its log to
  `CAD/build/assemble_kossel.log`.
- Inputs that are not in the repository (ignored: third-party or owner files): `reference/`,
  `CAD/review/toolboard_mounts_r2.FCStd`, `archive/kossel_enclosure_wip/Angle_Small.step`, and the
  ProtoXtruder files that `toolhead.py` reads from outside the project.

## Folders

| Path | Committed | What |
|---|---|---|
| `README.md`, `AGENTS.md`, `LICENSE` | yes | the only files in the root |
| `docs/` | yes | all documents: `SPEC.md` (specification and provenance record), `CHANGELOG.md`, `BOM.md`, `wiring.md`, the render, `images/`, `gallery/` (photos of the machine: no metadata, at most 1600 px; the originals stay in `archive/gallery_originals/`) |
| `CAD/scripts/` | yes | generators, studies, macros |
| `STLs/<Section>/` | yes | approved parts only (the `.3mf` slicer projects beside them are ignored) |
| `CAD/kossel.FCStd` | no | main assembly; a zipped copy goes with each release |
| `CAD/build/` | no | generated FreeCAD files |
| `CAD/review/` | no | drafts waiting for approval, study files |
| `CAD/effector/` | no | owner's effector CAD |
| `reference/` | no | third-party models and photos (licences apply) |
| `archive/` | no | everything else not for release: CAD backups, superseded parts and scripts, third-party prints kept for the owner (`archive/STLs/Extras/`, read by `upper_assembly.py`), pictures of dropped drafts (`archive/docs_wip/`), measurements |

**Keep `.gitignore` short.** It lists only what has to stay in its folder (the rows marked "no" above).
Anything else that should not be released is **moved** to `archive/` or `reference/`, not ignored in
place. Do not delete files; move them to `archive/`.

## Naming and git

- STLs: `lower_snake_case`, `_xN` = quantity, `[a]_` prefix = accent colour.
- Atomic commits. Commit only release files: `README.md`, `AGENTS.md`, `LICENSE`, `docs/`, `CAD/scripts/`,
  approved STLs. `CAD/kossel.FCStd` is not tracked any more: a merge changes it on disk only. An STL moves from `CAD/review/` to `STLs/` only after
  the owner's approval.
- SPEC is a provenance record as well as a specification: keep the dated notes of who decided or measured what,
  mark a superseded note as such instead of deleting it, and reduce abandoned drafts to a short summary.
- When a part changes: update its SPEC section and its §6a row, and add a line to `docs/CHANGELOG.md`.
