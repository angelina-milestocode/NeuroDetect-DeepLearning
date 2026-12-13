# Initial Metadata Data Contract

## Status and boundaries

This is a **project-internal schema**, not a guarantee about the user's OASIS-2 files. Published field names and documented meanings are summarized in `dataset_documentation.md`; exact availability, stored values, and source layout still require authorized local verification. The JSON parsers do not read OASIS workbooks or images.

The development fixture at `tests/fixtures/synthetic_metadata.json` is explicitly synthetic. It contains no real participant records, clinical records, or MRI image data. Never point automated tests or the coding agent at the external participant-data directory.

## Proposed hierarchy

| Entity | Proposed fields | Notes |
|---|---|---|
| Dataset | `schema_version`, `data_origin`, `participants` | `data_origin` must identify synthetic fixtures as synthetic. |
| Participant | `participant_key`, `visits` | Use a stable local key. Source identifiers remain local and access-controlled. |
| Visit | `visit_key`, `visit_order`, `age_years`, `recorded_sex`, `source_diagnosis`, `project_target`, `diagnosis_mapping_status`, `clinical_measurements`, `image_reference` | Visits per participant may differ. Unknown/unverified values stay unset, not guessed. |
| Image metadata (future) | `image_format`, dimensions, voxel spacing, affine/orientation, QC status | Populate only from a successfully inspected local file. Phase 1 does not inspect images. |
| Provenance (future) | source field, mapping rule/version, exclusions | Preserve traceability from documented source values to any approved project label. |

`clinical_measurements` is a mapping so verified measures can be added with their source name, units, and missingness documented. Do not assume a particular cognitive score or column exists until official definitions are checked.

## Canonical participant/visit validation

`src/neurodetect/data/data_validation.py` validates this internal format without opening referenced image files. `src/neurodetect/data/metadata_parser.py` reads only a caller-supplied JSON manifest. The local CLI requires an explicit `--metadata-json` path and reports aggregate counts only; it does not print record keys or values.

- `schema_version` is the string `"1"`.
- `data_origin` is `synthetic` for fixtures or `authorized_local` for a user-created local manifest.
- Participant and visit keys are non-empty and unique; each participant has one or more visits.
- `visit_order` is a positive, strictly increasing integer within each participant. Different participants may have different numbers of visits.
- Age may be absent/null; if present it must be a positive finite number. This is a schema sanity check, not a dataset inclusion criterion.
- Recorded sex and source diagnosis are optional strings; their source encodings and clinical meanings are not inferred.
- `diagnosis_mapping_status` is `not_mapped`, `unverified`, or `verified`. A non-null `project_target` requires status `verified`.
- Clinical measurement names are non-empty strings and values are finite JSON scalars or null.
- `image_reference` is a reference string only. The validator does not test its path, inspect an image, or assume a format.

## Normalized scan-record validation

`src/neurodetect/data/source_metadata_validation.py` accepts a synthetic or explicitly normalized list of scan-level records using the published field labels. It does not parse the original workbook or infer source columns. The three linkage fields `Subject ID`, `MRI ID`, and `Visit` are required by default to validate scan uniqueness and participant/visit relationships. Other published columns are optional; missingness is reported per field and per record. A caller may explicitly designate other fields as required after reviewing the authorized metadata.

- Numeric fields are checked for finite numeric values; `Age`, when supplied, must be positive. The validator does not impose unverified range/coding rules on `MR Delay`, SES, MMSE, CDR, eTIV, nWBV, or ASF.
- `MRI ID` must be unique in the normalized scan table. Multiple distinct MRI IDs may belong to one participant and visit; the number of scans per visit is not hard-coded.
- Stable participant fields (M/F, Hand, EDUC, SES) and visit-level fields (Group, Age, MMSE, CDR) must be consistent across rows representing the same participant or visit. These checks apply only to normalized scan rows and should be revisited if verified source definitions show another grain.
- Group-label validation is opt-in: pass an explicit set of verified values. Unknown values produce an error; no mapping to clinical or project classes is performed.
- The scan validator, JSON parser, and `scripts/validate_dataset.py` never open `image_reference` or MRI files. The CLI outputs aggregate counts and missing-field names only.

## Label rules

- Preserve the source diagnosis/status separately from the project target.
- The fixture uses synthetic status tokens and sets `project_target` to `null`.
- Do not map source categories to binary or multi-class labels until their documented meaning has been reviewed and the mapping recorded.
- Do not assume OASIS-2 supports an MCI class or a complete CN/MCI/AD taxonomy.
- “Demented” status must not automatically be relabeled as an Alzheimer's-specific diagnosis.

## Longitudinal and split rules

- Each visit belongs to exactly one participant.
- Split by participant before fitting or evaluating models; all visits, scans, and slices for a participant stay in the same split.
- Keep variable visit counts. Do not manufacture visits to make sequences rectangular; use explicit sequence lengths/masks if a sequence model is later justified.
- For progression work, state the eligible index visit, allowed input variables, target visit/horizon, and exclusions. Do not use future information as input.
- Fit learned preprocessing on training participants only.
