"""d3-fig-litvak-stn-meg (Figshare 10.6084/m9.figshare.31254136, CC BY 4.0) -> iEEG-BIDS DERIVATIVE dataset.

Source: 7 zips subj<N>.zip, each <N>/{off,on}/subj<N>_<off|on>_<COND><k>.mat in FieldTrip raw format
(data.label 12x1, data.trial{1} 12xN float64, data.time{1}; measured fs = 300 Hz for every file), plus subject_details.csv.
Per the record: bipolar STN LFPs, EMG (bilateral FDI), virtual electrodes reconstructed from MEG (SMA, left/right M1;
MNI coordinates stated), an event channel with button-press timing. Acquisition/preprocessing: Litvak et al. Brain 2011,
J Neurosci 2012. Downsampled, bipolar-referenced and beamformed signals => DatasetType derivative.
Values are written unchanged as float32 BrainVision (units are not stated in the release => 'n/a').
Usage: python b3w11_convert_litvak.py <work_dir> <bids_root>
"""
import csv
import glob
import json
import os
import re
import shutil
import sys

import numpy as np
import scipy.io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w3_common import sha256_file, wjson, write_vhdr, wtsv  # noqa: E402

W, OUT = sys.argv[1], sys.argv[2]
TASK = {"R": ("rest", "Rest (record: 'R: rest')"),
        "SL": ("simpleleft", "Simple left-hand movement: simultaneous button press with digits 2 to 4 (record)"),
        "SR": ("simpleright", "Simple right-hand movement: simultaneous button press with digits 2 to 4 (record)"),
        "CL": ("complexleft", "Complex left-hand sequence: successive presses of digits 2, 4 and 3 (record)"),
        "CR": ("complexright", "Complex right-hand sequence: successive presses of digits 2, 4 and 3 (record)")}
VE_MNI = {"SMA": "[-2 -10 59]", "leftM1": "[-37 -25 62]", "rightM1": "[37 -25 62]"}


def ctype(lab):
    if lab.startswith("STN_"):
        return "DBS", "bipolar STN LFP, contacts %s-%s of the %s DBS lead (record: bipolar subthalamic LFPs)" % (lab[-2], lab[-1], "right" if lab[4] == "R" else "left")
    if lab in VE_MNI:
        return "MISC", "MEG beamformer virtual electrode (record: MNI %s, affine-transformed to individual anatomy); not an intracranial signal" % VE_MNI[lab]
    if lab.startswith("EMG"):
        return "EMG", "surface EMG, first dorsal interosseous, %s (record)" % ("right" if lab.endswith("R") else "left")
    if "EOG" in lab:
        return "EOG", "%s electro-oculogram (record: electro-oculography)" % ("horizontal" if lab.startswith("H") else "vertical" if lab.startswith("V") else "n/a")
    if lab.lower() == "event":
        return "TRIG", "event channel with button-press timing (record: 'Event timings for button presses are stored in the event channel')"
    return "MISC", "n/a"


rep = {"recordings": []}
files = sorted(glob.glob(os.path.join(W, "extracted", "subj*", "subj*", "*", "subj*.mat")))
scans = {}
for f in files:
    m = re.match(r"subj(\d+)_(off|on)_([A-Z]+)(\d+)\.mat$", os.path.basename(f))
    assert m, f
    n, med, cond, blk = int(m.group(1)), m.group(2), m.group(3), int(m.group(4))
    task, _ = TASK[cond]
    d = scipy.io.loadmat(f, squeeze_me=True, struct_as_record=False)["data"]
    lab = [str(x) for x in np.atleast_1d(d.label)]
    X = np.asarray(d.trial, dtype=np.float64)
    t = np.asarray(d.time, dtype=np.float64)
    fs = 1.0 / float(np.median(np.diff(t)))
    assert abs(fs - 300.0) < 1e-6 and float(np.ptp(np.diff(t))) < 1e-9, (f, fs)
    fs = 300.0
    sub, ses = f"sub-{n:02d}", f"ses-med{med}"
    D = os.path.join(OUT, sub, ses, "ieeg")
    os.makedirs(D, exist_ok=True)
    stem = f"{sub}_{ses}_task-{task}_run-{blk}"
    X32 = np.ascontiguousarray(X.T.astype("<f4"))
    X32.tofile(os.path.join(D, stem + "_ieeg.eeg"))
    write_vhdr(os.path.join(D, stem + "_ieeg"), len(lab), fs, lab, ["n/a"] * len(lab),
               comment=f"b3w11_convert_litvak.py: {os.path.relpath(f, W)} data.trial{{1}} unchanged values as float32; units not stated in the release")
    back = np.fromfile(os.path.join(D, stem + "_ieeg.eeg"), dtype="<f4").reshape(-1, len(lab)).T.astype(np.float64)
    relerr = float(np.max(np.abs(back - X)) / max(1e-12, float(np.max(np.abs(X)))))
    rt = back.shape == X.shape and relerr < 1e-6
    rows = []
    for c in lab:
        ty, desc = ctype(c)
        rows.append([c, ty, "n/a", "n/a", "n/a", fs, "STN_R" if c.startswith("STN_R") else ("STN_L" if c.startswith("STN_L") else "n/a"), "good", "n/a", desc])
    wtsv(os.path.join(D, stem + "_channels.tsv"), ["name", "type", "units", "low_cutoff", "high_cutoff", "sampling_frequency", "group", "status", "status_description", "description"], rows)
    types = [ctype(c)[0] for c in lab]
    wjson(os.path.join(D, stem + "_ieeg.json"), {
        "TaskName": task, "TaskDescription": TASK[cond][1],
        "Instructions": "n/a",
        "SamplingFrequency": fs, "PowerLineFrequency": 50,
        "SoftwareFilters": {"AuthorsPreprocessing": {"Description": "Signals released at 300 Hz in FieldTrip raw format after the authors' preprocessing (Litvak et al. 2011 Brain; 2012 J Neurosci); MEG channels replaced by beamformer virtual electrodes; STN LFPs bipolar."}},
        "HardwareFilters": "n/a",
        "iEEGReference": "bipolar (adjacent contacts of each DBS lead)",
        "Manufacturer": "n/a (record: simultaneous MEG and STN LFP recordings; acquisition details in Litvak et al. 2011)",
        "RecordingType": "continuous", "RecordingDuration": round(X.shape[1] / fs, 6),
        "DBSChannelCount": types.count("DBS"), "ECOGChannelCount": 0, "SEEGChannelCount": 0,
        "EMGChannelCount": types.count("EMG"), "EOGChannelCount": types.count("EOG"), "MiscChannelCount": types.count("MISC"), "TriggerChannelCount": types.count("TRIG"),
        "ElectricalStimulation": False,
        "MedicationState": "OFF (overnight withdrawal of dopaminergic medication)" if med == "off" else "ON (usual dopaminergic medication)",
    })
    scans.setdefault((sub, ses), []).append([f"ieeg/{stem}_ieeg.vhdr", "n/a"])
    rep["recordings"].append(dict(src=os.path.relpath(f, W), sub=sub, ses=ses, task=task, run=blk, labels=lab, n_samples=int(X.shape[1]), sfreq=fs,
                                  max_rel_err_float32=relerr, roundtrip_ok=bool(rt)))
    print(stem, len(lab), X.shape[1], "rt", rt, f"{relerr:.2e}", flush=True)

for (sub, ses), r in scans.items():
    wtsv(os.path.join(OUT, sub, ses, f"{sub}_{ses}_scans.tsv"), ["filename", "acq_time"], sorted(r))
    D = os.path.join(OUT, sub, ses, "ieeg")
    pref = f"{sub}_{ses}"
    wtsv(os.path.join(D, f"{pref}_space-Other_electrodes.tsv"), ["name", "x", "y", "z", "size", "group", "region_stated"],
         [[f"STN_{s}{k}", "n/a", "n/a", "n/a", "n/a", f"STN_{s}", "subthalamic nucleus (stated in the record; not localised)"] for s in "RL" for k in range(4)])
    wjson(os.path.join(D, f"{pref}_space-Other_electrodes.json"), {"region_stated": {"Description": "Target structure stated in the Figshare record / Litvak et al. 2011; no contact coordinates are released"},
                                                                  "SpatialReference": "none: no electrode coordinates are released"})
    wjson(os.path.join(D, f"{pref}_space-Other_coordsystem.json"), {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "n/a",
                                                                    "iEEGCoordinateSystemDescription": "No DBS contact coordinates are released; contacts 0-3 of each lead listed with x, y, z = n/a. The MEG virtual electrodes (MISC channels) have stated MNI coordinates, given in channels.tsv descriptions."})

# participants from subject_details.csv (authors' table)
rows = list(csv.reader(open(os.path.join(W, "sourcedata_dl", "subject_details.csv"), encoding="utf-8-sig")))
hdr = rows[1]
part = []
for r in rows[2:]:
    if not r or not r[0].strip().isdigit():
        continue
    n = int(r[0])
    med = re.sub(r"\s*\n\s*", "; ", r[6].strip()).strip("; ")
    part.append([f"sub-{n:02d}", str(n), r[1] or "n/a", r[2] or "n/a", r[3] or "n/a", (r[4] or "n/a").replace("\n", " "), r[8] or "n/a", r[14] or "n/a", med or "n/a"])
subs = sorted({x["sub"] for x in rep["recordings"]})
assert sorted(p[0] for p in part) == subs, (sorted(p[0] for p in part), subs)
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "source_id", "age", "sex", "disease_duration", "predominant_symptoms", "updrs3_preop_off", "updrs3_preop_on", "preop_medication"], part)
wjson(os.path.join(OUT, "participants.json"), {
    "source_id": {"Description": "Patient number in the release (subj<N>.zip, subject_details.csv 'Patients')"},
    "age": {"Description": "Age (subject_details.csv)", "Units": "year"},
    "sex": {"Description": "Sex (subject_details.csv)", "Levels": {"M": "male", "F": "female"}},
    "disease_duration": {"Description": "Disease duration (subject_details.csv)", "Units": "year"},
    "predominant_symptoms": {"Description": "Predominant symptoms (subject_details.csv)"},
    "updrs3_preop_off": {"Description": "Pre-operative motor UPDRS total OFF medication (subject_details.csv 'Total Pre Off')"},
    "updrs3_preop_on": {"Description": "Pre-operative motor UPDRS total ON medication (subject_details.csv 'Total Pre On')"},
    "preop_medication": {"Description": "Pre-operative medication as listed in subject_details.csv"},
})
SD = os.path.join(OUT, "sourcedata", "figshare-31254136")
os.makedirs(SD, exist_ok=True)
for fn in sorted(os.listdir(os.path.join(W, "sourcedata_dl"))):
    shutil.copy(os.path.join(W, "sourcedata_dl", fn), os.path.join(SD, fn))
rep["sourcedata_sha256"] = {fn: sha256_file(os.path.join(SD, fn)) for fn in sorted(os.listdir(SD))}
os.makedirs(os.path.join(OUT, "code"), exist_ok=True)
for fn in (os.path.abspath(__file__), os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3w3_common.py")):
    shutil.copy(fn, os.path.join(OUT, "code", os.path.basename(fn)))
json.dump(rep, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1)

# overlap check against on004998 / ds004998 participants (age, sex, disease duration)
R0 = os.environ.get("R", "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005")
ov = []
dsp = os.path.join(R0, "ledger", "b3w11-dupcheck", "on004998", "participants.tsv")
dsrows = list(csv.DictReader(open(dsp), delimiter="\t"))
for p in part:
    for q in dsrows:
        dd = re.sub(r"[^0-9]", "", q.get("diseaseDuration", ""))
        if q["age"] == p[2] and q["sex"][:1].upper() == p[3][:1].upper() and dd == p[4]:
            ov.append((p[0], q["participant_id"]))
rep["on004998_demographic_matches"] = ov
rep["on004998_n_participants"] = len(dsrows)
OVTXT = ("none of its %d participants matches the age/sex/disease-duration rows of subject_details.csv" % len(dsrows)) if not ov else \
        ("%d participant(s) share age/sex/disease duration with this release (%s), which is weak evidence given the different sites" % (len(ov), ov))
json.dump(rep, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1)
rec = json.load(open(os.path.join(W, "source_record", "figshare_article.json")))
hrs = sum(r["n_samples"] / r["sfreq"] for r in rep["recordings"]) / 3600
AUTH = [a["full_name"] for a in rec["authors"]]
wjson(os.path.join(OUT, "dataset_description.json"), {
    "Name": "Simultaneous subthalamic LFP and MEG-derived cortical activity in Parkinson's disease ON and OFF dopaminergic medication (Litvak et al.; derivative, 300 Hz)",
    "BIDSVersion": "1.10.0", "DatasetType": "derivative", "License": "CC-BY-4.0", "Authors": AUTH,
    "Funding": [x["title"] for x in rec.get("funding_list") or []],
    "HowToAcknowledge": "Cite Litvak V et al. (2011) Resting oscillatory cortico-subthalamic connectivity in patients with Parkinson's disease. Brain 134:359-374, doi:10.1093/brain/awq332; Litvak V et al. (2012) J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012; and the Figshare dataset doi:10.6084/m9.figshare.31254136.",
    "ReferencesAndLinks": rec.get("references") or [],
    "Keywords": ["subthalamic nucleus", "local field potential", "MEG", "deep brain stimulation", "Parkinson's disease", "levodopa", "motor control"],
    "SourceDatasets": [{"DOI": "doi:10.6084/m9.figshare.31254136", "URL": "https://figshare.com/articles/dataset/31254136", "Version": "Figshare version %s (published %s)" % (rec.get("version"), (rec.get("published_date") or "")[:10])}],
    "GeneratedBy": [{"Name": "Authors' preprocessing", "Description": "Acquisition and preprocessing as in Litvak et al. 2011 / 2012; released at 300 Hz in FieldTrip raw format; MEG reduced to beamformer virtual electrodes (SMA, left M1, right M1); bipolar STN LFPs."},
                    {"Name": "b3w11_convert_litvak.py", "Description": "Repackaging only: each FieldTrip file -> BrainVision float32 with unchanged values; code in code/."}],
})
open(os.path.join(OUT, "README"), "w").write(f"""# Simultaneous STN LFP and MEG-derived cortical activity in Parkinson's disease, ON/OFF medication (Litvak et al.) - DERIVATIVE

Simultaneous magnetoencephalography and subthalamic nucleus (STN) local field potential recordings from patients with
Parkinson's disease with externalised DBS leads, recorded after overnight withdrawal of dopaminergic medication
(`ses-medoff`) and on their usual medication (`ses-medon`). This release is a subset of the original cohort
("due to ethical restrictions on data sharing", record).

THIS IS A DERIVATIVE DATASET. The signals were released by the authors at 300 Hz in FieldTrip raw format after
their preprocessing: bipolar STN LFPs, bilateral first-dorsal-interosseous EMG, an event channel, and MEG
represented only by beamformer virtual electrodes for SMA, left M1 and right M1 (stated MNI coordinates
SMA [-2 -10 59], left M1 [-37 -25 62], right M1 [37 -25 62], affine-transformed to each patient's anatomy). The raw
MEG and raw LFP are not part of the release.

## Source
- Figshare: {', '.join(AUTH)}. "{rec.get('title')}". doi:10.6084/m9.figshare.31254136 (CC BY 4.0).
- Acquisition and preprocessing: Litvak et al., Brain 2011 (doi:10.1093/brain/awq332) and J Neurosci 2012
  (doi:10.1523/JNEUROSCI.0767-12.2012). Further references in dataset_description.json.
- All 8 Figshare files were downloaded and matched the Figshare MD5 checksums. The originals (7 zips and
  subject_details.csv) are in `sourcedata/figshare-31254136/`, unchanged.

## Contents
- {len(subs)} patients (`sub-<NN>` = patient number of the release), {len(rep['recordings'])} recordings, {hrs:.2f} h at 300 Hz.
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
LFP) is a Duesseldorf cohort; {OVTXT}. No copy of this release was found on NEMAR, OpenNeuro, DANDI or EEGDash.

## Privacy
The release holds patient numbers only; the participant table holds age, sex and clinical scores. The MAT-file
headers carry the authors' 2026 export date, not a recording date. No names or recording dates were found.
""")
open(os.path.join(OUT, "CHANGES"), "w").write("1.0.0 2026-10-08\n  - Repackaging of Figshare doi:10.6084/m9.figshare.31254136 (derivative) for NEMAR.\n")
open(os.path.join(OUT, ".bidsignore"), "w").write("code/\n")
print(json.dumps({"recordings": len(rep["recordings"]), "subjects": subs, "hours": hrs, "rt_all": all(r["roundtrip_ok"] for r in rep["recordings"]),
                  "max_rel_err": max(r["max_rel_err_float32"] for r in rep["recordings"])}))
print("CONVERT_DONE")
