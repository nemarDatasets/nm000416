"""jfb1030 fix for nm000416 (external review by J. Gadonneix, Oct 2026; NEMAR issue #1). Idempotent; run from the dataset root:
    python code/jfb1030_fix_nm000416.py
README only. The STN LFP and EMG units stay n/a: the FieldTrip files hold only label/trial/time (no unit field) and the record
does not state units. The review's evidence is added: Litvak et al. 2012 (J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012,
PMC3428626, Methods), one of the record's acquisition references, excluded trials "by thresholding the (nonstandardized) LFP at
20 μV" (quote verified on the PMC full text, Oct 2026), and the measured DBS robust SD (0.7-1.8 units) fits µV. This makes µV
likely but does not state the unit of the released (preprocessed, 300 Hz) values, so the authors would have to confirm it.
"""
import os, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
changed = []
SEC = """
## Units of the STN LFP and EMG (evidence, Oct 2026)
Units stay `n/a`: the released FieldTrip structures hold only `label`, `trial` and `time` (no unit field) and the Figshare
record does not state units. Evidence that the LFP values are probably microvolts, not a statement by the source: Litvak et al.
(2012, J Neurosci, doi:10.1523/JNEUROSCI.0767-12.2012, Methods), one of the acquisition references of the record, write that
"trials with artifacts in the LFP data were excluded by thresholding the (nonstandardized) LFP at 20 μV", and the bipolar STN
channels here have a robust SD of 0.7-1.8 units (see above), a typical µV range for bipolar STN LFP. Whether the released,
preprocessed values (300 Hz) keep that scale, and the unit of the EMG channels, would need confirmation by the authors. If
you assume µV, multiply MNE's values (read as volts) by 1e-6.
"""
rd = open("README", encoding="utf-8").read()
if "## Units of the STN LFP and EMG (evidence" not in rd:
    open("README", "w", encoding="utf-8").write(rd.rstrip("\n") + "\n" + SEC); changed.append("README")
ch = open("CHANGES", encoding="utf-8").read()
bullet = ("  - (Oct 2026, external review by J. Gadonneix, issue #1) README 'Units of the STN LFP and EMG': units stay n/a (no unit in the "
          "FieldTrip files or the record); Litvak et al. 2012's 20 µV LFP threshold and the 0.7-1.8 robust SD documented as evidence "
          "for µV, to be confirmed by the authors. Data and sidecars unchanged (code/jfb1030_fix_nm000416.py).")
if bullet not in ch:
    lines = ch.split("\n"); i = 1
    while i < len(lines) and lines[i].startswith("  "):
        i += 1
    lines.insert(i, bullet); open("CHANGES", "w", encoding="utf-8").write("\n".join(lines)); changed.append("CHANGES")
print("changed:", changed if changed else "nothing (already applied)")
