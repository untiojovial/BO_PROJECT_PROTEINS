"""Frozen single-cohort analysis for independent position-level panels.

Call analyze_cohort(cohort_id, panels) separately for each cohort. Provide
one Panel for every eligible position, including abstentions and indeterminate
references. Inputs are complete-budget decisions and paired numbers of queries
(0 through 6). No file access or cross-cohort pooling occurs. The caller must
establish eligibility, provenance and independence before supplying records.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from hashlib import sha256
from math import ceil, exp, expm1, lgamma, log, log1p
from random import Random


@dataclass(frozen=True)
class Panel:
    position_id: str
    guided_cost: int
    control_cost: int
    guided_decision: str
    control_decision: str
    reference: str


def _upper_bound(errors: int, passes: int) -> float | None:
    """One-sided 95% Clopper-Pearson upper bound by inversion of binomial CDF."""
    if passes == 0:
        return None
    if errors == passes:
        return 1.0
    if errors == 0:
        return -expm1(log(0.05) / passes)
    log_coefficients = [
        lgamma(passes + 1) - lgamma(i + 1) - lgamma(passes - i + 1)
        for i in range(errors + 1)
    ]
    low, high = 0.0, 1.0
    for _ in range(60):
        p = (low + high) / 2
        if p == low or p == high:
            break
        terms = [
            coefficient + i * log(p) + (passes - i) * log1p(-p)
            for i, coefficient in enumerate(log_coefficients)
        ]
        peak = max(terms)
        log_cdf = peak + log(sum(exp(term - peak) for term in terms))
        if log_cdf > log(0.05):
            low = p
        else:
            high = p
    return high


def _policy_summary(panels: list[Panel], name: str) -> dict:
    decisions = [getattr(row, name + "_decision") for row in panels]
    passed = [row for row, decision in zip(panels, decisions) if decision == "pass"]
    unknown = sum(row.reference == "indeterminate" for row in passed)
    errors = sum(row.reference == "reject" for row in passed)
    upper = None if unknown else _upper_bound(errors, len(passed))
    return {
        "resolved": sum(decision != "abstain" for decision in decisions),
        "resolved_evaluable": sum(
            decision != "abstain" and row.reference != "indeterminate"
            for row, decision in zip(panels, decisions)
        ),
        "passes": len(passed),
        "evaluable_passes": len(passed) - unknown,
        "passes_with_indeterminate_reference": unknown,
        "false_passes_observed": errors,
        "rejects": decisions.count("reject"),
        "false_rejects_observed": sum(
            decision == "reject" and row.reference == "pass"
            for row, decision in zip(panels, decisions)
        ),
        "abstentions": decisions.count("abstain"),
        "false_pass_rate_upper_95": upper,
    }


def _saving(panels: list[Panel], cohort_id: str) -> tuple[float | None, float | None]:
    control = sum(row.control_cost for row in panels)
    if control == 0:
        return None, None
    estimate = 1 - sum(row.guided_cost for row in panels) / control
    seed = sha256(f"PRISM-FOLD-F3-v1|bootstrap|{cohort_id}".encode()).hexdigest()
    rng = Random(int(seed, 16))
    samples = []
    for _ in range(4000):
        batch = [panels[rng.randrange(len(panels))] for _ in panels]
        denominator = sum(row.control_cost for row in batch)
        if denominator == 0:
            return estimate, None
        samples.append(1 - sum(row.guided_cost for row in batch) / denominator)
    samples.sort()
    return estimate, samples[ceil(0.05 * 4000) - 1]


def analyze_cohort(cohort_id: str, panels: Iterable[Panel]) -> dict:
    """Return counts, paired saving, one-sided 95% bounds and success for one cohort.

    Position IDs are unique strings and are sorted lexicographically before the
    paired bootstrap. Both policies must decide every eligible position, every
    reference must be evaluable, and both false-pass upper bounds must be <0.05.
    Saving must have a lower bound >1/6. None marks a non-estimable statistic.
    """
    if not isinstance(cohort_id, str) or not cohort_id:
        raise ValueError("Expected a nonempty string cohort ID")
    records = list(panels)
    seen = set()
    for row in records:
        if not isinstance(row.position_id, str) or not row.position_id or row.position_id in seen:
            raise ValueError("Position IDs must be unique nonempty strings")
        seen.add(row.position_id)
        for cost in (row.guided_cost, row.control_cost):
            if type(cost) is not int or not 0 <= cost <= 6:
                raise ValueError("Each query cost must be an integer from 0 to 6")
        for decision in (row.guided_decision, row.control_decision):
            if decision not in ("pass", "reject", "abstain"):
                raise ValueError("Unknown policy decision")
        if row.reference not in ("pass", "reject", "indeterminate"):
            raise ValueError("Unknown reference")
    records.sort(key=lambda row: row.position_id)
    evaluable = sum(row.reference != "indeterminate" for row in records)
    guided = _policy_summary(records, "guided")
    control = _policy_summary(records, "control")
    estimate, lower = _saving(records, cohort_id)
    success = (
        evaluable == len(records)
        and lower is not None
        and lower > 1 / 6
        and all(
            summary["resolved"] == len(records)
            and summary["false_pass_rate_upper_95"] is not None
            and summary["false_pass_rate_upper_95"] < 0.05
            for summary in (guided, control)
        )
    )
    return {
        "cohort_id": cohort_id,
        "eligible": len(records),
        "evaluable": evaluable,
        "guided": guided,
        "control": control,
        "relative_saving": estimate,
        "relative_saving_lower_95": lower,
        "success": success,
    }
