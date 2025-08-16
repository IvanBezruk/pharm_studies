import pandas as pd
from datetime import datetime

data = [
    # USUBJID, VISIT, VISITDY (study day), VALUE (lab result), TRTGRP
    ("SUBJ001", "Screening", -3, 10.0, "A"),
    ("SUBJ001", "Day 1", 1, 11.5, "A"),
    ("SUBJ001", "Week 4", 28, 13.0, "A"),
    ("SUBJ001", "Week 4 (repeat)", 30, 12.6, "A"),  # two visits in the window
    ("SUBJ002", "Screening", -5, 9.0, "B"),
    ("SUBJ002", "Day 1", 1, 9.5, "B"),
    ("SUBJ002", "Week 4", 27, 9.2, "B"),
]

df = pd.DataFrame(data, columns=["USUBJID", "VISIT", "VISITDY", "VALUE", "TRTGRP"])
df

# Identify baseline per subject: last value with VISITDY < 1
baseline = (
    df[df["VISITDY"] < 1]
    .sort_values(["USUBJID", "VISITDY"])
    .groupby("USUBJID", as_index=False)
    .tail(1)[["USUBJID", "VALUE"]]
    .rename(columns={"VALUE": "BASELINE"})
)

# Keep only post-baseline records for change computation
post = df[df["VISITDY"] >= 1].copy()

# Merge baseline onto post-baseline records
post = post.merge(baseline, on="USUBJID", how="left")

# Compute change and percent change
post["CHG"] = post["VALUE"] - post["BASELINE"]
post["PCHG"] = (post["CHG"] / post["BASELINE"]) * 100

post[["USUBJID", "VISIT", "VISITDY", "TRTGRP", "BASELINE", "VALUE", "CHG", "PCHG"]]

# Define a target day per nominal visit
visit_targets = {"Week 4": 28}

# Subset to Week 4-like visits
wk4 = post[post["VISIT"].str.contains("Week 4")].copy()

# Compute absolute distance to target day
wk4["TARGET"] = wk4["VISIT"].map(lambda v: visit_targets["Week 4"])
wk4["DIST"] = (wk4["VISITDY"] - wk4["TARGET"]).abs()

# For subjects with multiple records in the window, pick smallest DIST; if tie, earliest VISITDY
wk4_selected = (
    wk4.sort_values(["USUBJID", "DIST", "VISITDY"])
       .groupby("USUBJID", as_index=False)
       .head(1)
)

wk4_selected[["USUBJID", "VISIT", "VISITDY", "BASELINE", "VALUE", "CHG", "PCHG"]]

print("Original Dataset:")
print(df)
print("\n" + "="*50 + "\n")


print("Post-baseline records with change calculations:")
print(post[["USUBJID", "VISIT", "VISITDY", "TRTGRP", "BASELINE", "VALUE", "CHG", "PCHG"]])
print("\n" + "="*50 + "\n")