"""Synthetic-only checks of the frozen analysis. Run as python -m fase3.controles."""

from itertools import product
from math import isclose

from fase3.analisis import Panel, analyze_cohort
from fase3.panel import replay_panel


def verify():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    forecasts = [
        ([50]*6, [50]*6),
        ([0]*6, [100]*6),
        ([10, 20, 30, 40, 50, 60], [90, 85, 45, 50, 20, 5]),
    ]
    checked = 0
    for local, auxiliary in forecasts:
        for labels in product((0, 1), repeat=6):
            trial = replay_panel(local, auxiliary, labels)
            for name in ("guided", "control"):
                policy = trial[name]
                assert policy["decision"] == trial["reference"]
                assert policy["decision_at_four"] == (
                    policy["decision"] if policy["cost"] <= 4 else "abstain")
            checked += 1
    assert replay_panel([50]*6, [50]*6, [1]*6)["reference"] == "pass"
    assert replay_panel([0]*6, [100]*6, [0]*6)["reference"] == "reject"
    missing = replay_panel([50]*6, [50]*6, [None]*6)
    assert missing["reference"] == "indeterminate"
    assert missing["guided"]["decision"] == missing["control"]["decision"] == "abstain"
    assert missing["control"]["cost"] == 1
    missing_prior = replay_panel([None]*6, [50]*6, [0]*6)
    assert missing_prior["guided"]["cost"] == missing_prior["control"]["cost"] == 0
    panels = [Panel(str(i), 3, 6, "pass", "pass", "pass") for i in range(59)]
    ok = analyze_cohort("synthetic", panels)
    assert ok["success"] and ok["relative_saving_lower_95"] == 0.5
    assert analyze_cohort("synthetic", reversed(panels)) == ok
    assert not analyze_cohort("synthetic", panels[:58])["success"]
    tiny = analyze_cohort("synthetic", panels[:3])
    assert isclose(tiny["guided"]["false_pass_rate_upper_95"], 0.6315968501359612)
    assert not analyze_cohort("synthetic", [])["success"]
    print(f"{checked} synthetic panels verified; boundary, missing-data and precision checks passed.")


if __name__ == "__main__":
    verify()
