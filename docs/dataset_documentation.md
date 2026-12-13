# OASIS-2 Dataset Documentation Review

## Review boundary

This review uses the public OASIS-2 page, the OASIS access page, and the original published paper. No OASIS workbook, MRI archive, or participant-level data was downloaded, opened, or inspected. Statements about what the user's downloaded files contain remain unverified until checked locally by the authorized user.

## Publicly documented dataset facts

The official OASIS-2 page and Marcus et al. (2010) describe:

- 150 participants aged 60–96 and 373 imaging sessions.
- At least two visits per participant, separated by at least one year.
- Three or four individual T1-weighted MRI scans in each imaging session.
- The cohort includes nondemented participants, participants characterized with dementia/AD, and 14 initially nondemented participants later characterized as demented.
- The paper describes CDR-based clinical assessment. At initial visit, it reports 86 participants with CDR 0 and 64 with CDR greater than 0; among the latter, 51 had CDR 0.5 and 13 had CDR 1. The 14 reported converters were initially CDR 0 and later had CDR greater than 0.

These are published cohort-level descriptions, not counts recalculated from downloaded data. The paper describes its clinical diagnosis as based on clinical assessment and CDR, and notes that CDR 0.5 can be considered similar to MCI in some other contexts. This does **not** create a separate MCI dataset class or justify mapping a source field to a project label without checking the actual metadata.

## Published metadata field inventory

The public OASIS page links demographic data and the original paper describes demographic, clinical, and derived imaging measures. The field inventory supplied for this project is:

`Subject ID`, `MRI ID`, `Group`, `Visit`, `MR Delay`, `M/F`, `Hand`, `Age`, `EDUC`, `SES`, `MMSE`, `CDR`, `eTIV`, `nWBV`, and `ASF`.

The following meanings are documented in the original paper's measures table or text. The exact column names, data types, units/codes, missingness, and availability in the user's downloaded workbook still require local verification.

| Published field | Publicly documented meaning | Still verify in the authorized files |
|---|---|---|
| `Subject ID` | Subject identifier in the supplied field inventory | Exact source spelling, identifier consistency, and whether it is stable across visits |
| `MRI ID` | MRI identifier in the supplied field inventory | Whether it uniquely identifies a scan, session, or another record type |
| `Group` | Paper/OASIS summary uses nondemented and demented/AD descriptions | Exact stored values, definition, and whether it is a scan-, visit-, or subject-level field |
| `Visit` | Visit field in the supplied inventory | Stored encoding, ordering, and relation to imaging sessions |
| `MR Delay` | Delay field in the supplied inventory | Reference event, unit, sign convention, and whether it is scan- or visit-level |
| `M/F` | Paper's measures table describes gender coded M or F | Exact source column/value encoding; report the source terminology rather than infer identity |
| `Hand` | The paper reports right-handed participants | Exact source value encoding and field availability |
| `Age` | Age at image acquisition, in years | Confirm source column and any missing/rounded values |
| `EDUC` | Education in years is described in the paper | Confirm source column name and units |
| `SES` | Hollingshead Index categories 1–5; 1 is highest status and 5 lowest | Confirm source coding, missingness, and whether codes are numeric |
| `MMSE` | Mini-Mental State Examination score, 0 (worst) to 30 (best) | Confirm source coding and missingness |
| `CDR` | Clinical Dementia Rating; paper describes 0 as no dementia, 0.5 very mild AD, 1 mild AD, and 2 moderate AD | Confirm which values occur in the downloaded file and whether this is global CDR at each visit |
| `eTIV` | Estimated total intracranial volume, in cm³ | Confirm units and source values |
| `nWBV` | Normalized whole-brain volume, reported as a percent in the paper | Confirm whether the file stores a percentage or a fractional value |
| `ASF` | Atlas scaling factor, unitless | Confirm definition/version and source values |

This table combines the supplied published field inventory with definitions available in the paper. It is not a guarantee that every listed column appears in the current downloaded metadata. The validator therefore treats only linkage fields as required by default, reports missing published fields, and allows an explicit set of required fields. It never silently fills missing values.

## Diagnosis interpretation and label safeguards

- The paper describes clinical Alzheimer’s disease assessment using CDR and gives CDR staging semantics. The OASIS cohort summary also uses nondemented/demented group descriptions.
- Preserve the raw `Group` and `CDR` values. The code does not convert CDR to AD/MCI/CN, does not map `Group` to an Alzheimer's-specific target, and does not infer a three-class structure.
- Unknown `Group` values are rejected only when a caller supplies an explicit allowed-value set verified against the authorized source. No allowed values are assumed by default.
- A future classification target requires a documented source-to-target mapping and review of whether the label applies per participant, visit, or scan.
- The 14 published converters are a small pool; eligible counts after local validation may be smaller. No deep progression model is justified by the cohort summary alone.

## MRI format and processing facts

The original paper states that individual Siemens IMA files were converted to 16-bit NIfTI-1 for distribution. It describes 3–4 individual T1-weighted MP-RAGE scans per imaging session and lists other distributed image variants, including co-registered, atlas-registered, masked, and tissue-segmented images. The article reports sagittal acquisition, 128 slices, and a 256×256 matrix with 1×1 mm in-plane resolution.

This is published information about the described OASIS-2 release, not verification of the user's downloaded archives. Do not select an image variant or assume every file is a raw individual acquisition until the local archive's files, headers, and scan/session mapping are verified by the user. **Phase 2 performs no image loading.**

The paper also notes that the distributed images were not altered to remove facial features. OASIS terms prohibit use for identification/re-identification. Keep all imaging local and access-controlled; never generate face/head representations for identification.

## Access, handling, and acknowledgement

The OASIS access page lists OASIS-2 among the datasets available through its access process. The user must independently follow current access instructions and applicable terms. The page emphasizes secure access controls, non-commercial academic use, limits on retention, no participant identification/re-identification, and acknowledgement/citation for results derived from OASIS data. Keep raw and participant-level records outside Git and third-party services.

The OASIS-2 page requests citation of:

Marcus, D. S., Fotenos, A. F., Csernansky, J. G., Morris, J. C., & Buckner, R. L. (2010). *Open Access Series of Imaging Studies: Longitudinal MRI Data in Nondemented and Demented Older Adults*. Journal of Cognitive Neuroscience, 22(12), 2677–2684. https://doi.org/10.1162/jocn.2009.21407

Follow the current OASIS page for the precise acknowledgement wording and additional citations appropriate to the use.

## Unresolved questions before source parsing or MRI loading

1. Which of the published metadata columns are present in the user's authorized workbook, with exact spelling/case and data types?
2. What are the exact stored values and missing-value codes for `Group`, `M/F`, `Hand`, `CDR`, and other categorical fields?
3. Does `Group` denote a subject-level cohort, a visit diagnosis, or something else in the downloaded version? How does it relate to global `CDR`?
4. What is the definition, reference point, and unit of `MR Delay`?
5. Does each MRI ID denote an individual acquisition, a session, or a derived image? How do IDs relate to subjects and numbered visits?
6. Which image variants exist in the downloaded archives, and which one is intended for the initial experiment?
7. Do the actual archive files have NIfTI-1 headers and the expected 16-bit encoding? Are files uncompressed `.nii`, `.nii.gz`, or another packaging variant?
8. What is the verified folder/file naming scheme and mapping from image files to metadata records?
9. Which images were previously aligned, atlas-registered, masked, or segmented? Which transformations are already present?
10. Which clinical variables are missing at some visits, and were measurements taken at the imaging visit or a nearby clinical assessment?

The user may answer using official documentation and field definitions only. Do not provide workbook rows, participant identifiers, file paths/names containing identifiers, image headers, or scans to the coding agent.

## Sources

- [OASIS-2 dataset page](https://sites.wustl.edu/oasisbrains/home/oasis-2/)
- [OASIS access and data-use page](https://sites.wustl.edu/oasisbrains/home/access/)
- Marcus et al. (2010), [publisher DOI](https://doi.org/10.1162/jocn.2009.21407) and [public full text in PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC2895005/).
