"""Step 5: run the accounting for every consecutive same-program pair in the 55 countries.
Writes data/accounting_pairs.csv (aggregates; gitignored with the rest of data/)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ivs.explore import analysis_frame, ODD_SCALE
from ivs.accounting import pairs

d = analysis_frame()
p = pairs(d, exclude=ODD_SCALE, reps=100)
p.to_csv("data/accounting_pairs.csv", index=False)
print(len(p), "pairs in", p.country.nunique(), "countries")
