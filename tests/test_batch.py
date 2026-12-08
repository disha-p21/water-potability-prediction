import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wq.artifacts import load_bundle, load_dataset  # noqa: E402
from wq.batch import BatchError, screen_frame, template, validate_frame  # noqa: E402
from wq.config import FEATURES  # noqa: E402
from wq.predict import predict  # noqa: E402


def test_batch_matches_single_sample_row_for_row():
    df = pd.concat([template(), load_dataset()[FEATURES].sample(40, random_state=3)], ignore_index=True)
    res = screen_frame(validate_frame(df), load_bundle())
    for i, row in df.iterrows():
        single = predict({k: (None if pd.isna(v) else v) for k, v in row.items()})
        assert res.loc[i, "verdict"] == single["verdict"]
        assert res.loc[i, "probability_potable"] == pytest.approx(single["probability_potable"], abs=1e-4)


@pytest.mark.parametrize("bad, msg", [
    (pd.DataFrame(), "no rows"),
    (pd.DataFrame({"ph": [7.0]}), "Missing required columns"),
    (pd.DataFrame(np.ones((5001, 9)), columns=FEATURES), "limit is 5,000"),
])
def test_unscreenable_uploads_are_rejected(bad, msg):
    with pytest.raises(BatchError, match=msg):
        validate_frame(bad)


def test_messy_upload_is_reported_not_dropped():
    df = template()
    df["notes"] = "x"                       # extra column
    df["Hardness"] = df["Hardness"].astype(object)
    df.loc[0, "Hardness"] = "abc"           # non-numeric cell (as read_csv would give)
    df.loc[1, "ph"] = 19                    # impossible value
    df = df.rename(columns={"ph": "﻿ph "})  # BOM + whitespace in header
    v = validate_frame(df)
    assert v.ignored_columns == ["notes"] and v.non_numeric_cells == 1 and v.out_of_range_rows == [1]
    res = screen_frame(v, load_bundle())
    assert len(res) == 3 and res.loc[1, "verdict"] == "invalid"
