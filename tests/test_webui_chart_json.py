import json
from pathlib import Path

import pandas as pd

import webui.app as appmod


class DummyPredictor:
    def predict(self, df, x_timestamp, y_timestamp, pred_len, T=1.0, top_p=0.9, sample_count=1):
        last_close = float(df["close"].iloc[-1])
        last_volume = float(df["volume"].iloc[-1]) if "volume" in df.columns else 0.0
        rows = []
        for i in range(pred_len):
            base = last_close * (1 + 0.001 * (i + 1))
            rows.append(
                {
                    "open": base,
                    "high": base * 1.002,
                    "low": base * 0.998,
                    "close": base * 1.001,
                    "volume": last_volume,
                    "amount": last_volume * base,
                }
            )
        return pd.DataFrame(rows, index=y_timestamp)


def test_predict_chart_uses_plain_json_arrays(monkeypatch):
    monkeypatch.setattr(appmod, "predictor", DummyPredictor())
    monkeypatch.setattr(appmod, "MODEL_AVAILABLE", True)

    client = appmod.app.test_client()
    data_file = Path("data/HK_ali_09988_kline_5min_all.csv").resolve()

    response = client.post(
        "/api/predict",
        json={
            "file_path": str(data_file),
            "lookback": 400,
            "pred_len": 5,
            "temperature": 1.0,
            "top_p": 0.9,
            "sample_count": 1,
            "start_date": "2024-01-02T09:30",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    chart = json.loads(payload["chart"])

    assert len(chart["data"]) == 3
    for trace in chart["data"]:
        for key in ("x", "open", "high", "low", "close"):
            assert isinstance(trace[key], list), f"{trace['name']} trace field {key} should be a plain JSON list"
            if key != "x":
                assert trace[key], f"{trace['name']} trace field {key} should not be empty"
                assert not isinstance(trace[key][0], dict), f"{trace['name']} trace field {key} should not contain typed-array payloads"

