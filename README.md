[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000416-blue)](https://doi.org/10.82901/nemar.nm000416)

# Sumultaneous subthalamic local field potentials and MEG-derived cortical activity in Parkinson's patients ON and OFF dopaminergic medication

Simultaneous magnetoencephalography and subthalamic nucleus (STN) local field potential recordings from patients with
Parkinson's disease with externalised DBS leads, recorded after overnight withdrawal of dopaminergic medication
(`ses-medoff`) and on their usual medication (`ses-medon`). This release is a subset of the original cohort
("due to ethical restrictions on data sharing", record).

THIS IS A DERIVATIVE DATASET. The signals were released by the authors at 300 Hz in FieldTrip raw format after
their preprocessing: bipolar STN LFPs, bilateral first-dorsal-interosseous EMG, an event channel, and MEG
represented only by beamformer virtual electrodes for SMA, left M1 and right M1 (stated MNI coordinates
SMA [-2 -10 59], left M1 [-37 -25 62], right M1 [37 -25 62], affine-transformed to each patient's anatomy). The raw
MEG and raw LFP are not part of the release.


## Citation and contact

Vladimir Litvak, Ashwani Jha, Ashwini Oswal, Patricia Limousin, Tom Foltynie, Ludvic Zrinzo, Marwan Hariz, Peter Brown. "Sumultaneous subthalamic local field potentials and MEG-derived cortical activity in Parkinson's patients ON and OFF dopaminergic medication". https://doi.org/10.6084/m9.figshare.31254136.v1 (also at https://figshare.com/articles/dataset/31254136/1). This deposit is a signal-identical BIDS derivative conversion of that release.

## Source
- Figshare: Vladimir Litvak, Ashwani Jha, Ashwini Oswal, Patricia Limousin, Tom Foltynie, Ludvic Zrinzo, Marwan Hariz, Peter Brown. "Sumultaneous subthalamic local field potentials and MEG-derived cortical activity in Parkinson's patients ON and OFF dopaminergic medication". doi:10.6084/m9.figshare.31254136.v1 (Figshare v1, spelling as registered; CC BY 4.0).
- Acquisition and preprocessing: Litvak et al., Brain 2011 (doi:10.1093/brain/awq332) and J Neurosci 2012
  (doi:10.1523/JNEUROSCI.0767-12.2012). Further references in dataset_description.json.
- All 8 Figshare v1 files matched the Figshare MD5 checksums during download. The 7 original patient `.zip` archives remain at `doi:10.6084/m9.figshare.31254136.v1` and are omitted from `sourcedata/figshare-31254136/` on public release; `subject_details.csv` is retained in `sourcedata/figshare-31254136/`.

## Contents
- 7 patients (`sub-<NN>` = patient number of the release), 131 recordings, 7.43 h at 300 Hz.
- Tasks (record): `rest` (R); `simpleleft` / `simpleright` (SL/SR: simultaneous button press with digits 2-4);
  `complexleft` / `complexright` (CL/CR: successive presses of digits 2, 4, 3). `run` = the block number in the
  file name (task order within the session).
- Channels: STN_R01, STN_R12, STN_R23, STN_L01, ... = bipolar pairs of adjacent DBS contacts (type DBS);
  SMA / leftM1 / rightM1 = MEG virtual electrodes (type MISC; not intracranial); EMG_R / EMG_L (EMG);
  `event` = analog event channel with button-press timing (TRIG). Values are the release values written as
  float32 (max relative rounding error in code/conversion_report.json). The release does not state units, so
  units are `n/a`.
- No contact coordinates are released. `electrodes.tsv` lists contacts 0-3 of each lead with x, y, z = n/a and the
  stated target (subthalamic nucleus).
- `participants.tsv`: age, sex, disease duration, predominant symptoms, pre-operative motor UPDRS (OFF/ON) and
  pre-operative medication from the authors' subject_details.csv.

## Overlap check
Litvak et al. 2011 recorded patients in London. NEMAR on004998 (OpenNeuro ds004998, Rassoulou et al. 2024, MEG + STN
LFP) is a Duesseldorf cohort; none of its 22 participants matches the age/sex/disease-duration rows of subject_details.csv. No copy of this release was found on NEMAR, OpenNeuro, DANDI or EEGDash.

## Privacy
The release holds patient numbers only; the participant table holds age, sex and clinical scores. The MAT-file
headers carry the authors' 2026 export date, not a recording date. No names or recording dates were found.

## Ethics
Verbatim from Litvak V et al. (2012) "Movement-related changes in local and long-range synchronization in Parkinson's disease
revealed by simultaneous magnetoencephalography and intracranial recordings", J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012
(Europe PMC PMC3428626, Materials and Methods), one of the acquisition references named by the Figshare record:

> "Seventeen patients (age 55 ± 7 years, 6 female, 2 left-handed) participated in the study. [...] The study was approved by
> the joint ethics committee of the National Hospital for Neurology and Neurosurgery and the UCL Institute of Neurology and the
> patients gave written informed consent prior to the study onset."

Scope: the Figshare release holds 7 patients of that cohort ("due to ethical restrictions on data sharing", record).

## Reading channels with units n/a in MNE-Python (added 17 Oct 2026)

Channels whose unit is `n/a` (in channels.tsv and in the BrainVision headers) hold the source values unchanged; their physical unit is not stated by the source (see above). `mne_bids.read_raw_bids` / `mne.io.read_raw_brainvision` read them with scale 1, so MNE reports the stored numbers as volts (a value of 20 appears as 20 V, i.e. 2e7 µV). Treat these numbers as source units, not volts. Measured on 17 Oct 2026 (1 Hz high-pass, 60 s, 8 subjects): DBS robust SD 0.7-1.8 units, EMG ~1.5, MEG-derived MISC ~10^2.

## Units of the STN LFP and EMG (evidence, Oct 2026)
Units stay `n/a`: the released FieldTrip structures hold only `label`, `trial` and `time` (no unit field) and the Figshare
record does not state units. Evidence that the LFP values are probably microvolts, not a statement by the source: Litvak et al.
(2012, J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012, Methods), one of the acquisition references of the record, write that
"trials with artifacts in the LFP data were excluded by thresholding the (nonstandardized) LFP at 20 μV", and the bipolar STN
channels here have a robust SD of 0.7-1.8 units (see above), a typical µV range for bipolar STN LFP. Whether the released,
preprocessed values (300 Hz) keep that scale, and the unit of the EMG channels, would need confirmation by the authors. If
you assume µV, multiply MNE's values (read as volts) by 1e-6.

## Licence and ethics status (2026-12-04)

- Licence recorded for this deposit: CC-BY-4.0 (matching the CC-BY-4.0 licence stated by Figshare 31254136 v1).
- Ethics approvals recorded in dataset_description.json: Approved by the joint ethics committee of the National Hospital for Neurology and Neurosurgery and the UCL Institute of Neurology (London, UK); patients gave written informed consent prior to the study onset. Source: Litvak et al. 2012, J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012 (Materials and Methods), one of the two acquisition references named by the Figshare record; this release is a subset of that cohort..

## At a glance

- 7 participant(s); task(s): complexleft, complexright, rest, simpleleft, simpleright (conversion is signal-identical; details in Conversion below).

## Conversion

Converted to BIDS iEEG (`DatasetType`: `derivative`) using `b3w11_convert_litvak.py` from the authors' 300 Hz FieldTrip raw structures into BrainVision float32 without modifying signal values (bipolar STN LFPs, bilateral EMG, SMA/M1 beamformer virtual electrodes, and trigger channel).
