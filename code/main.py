"""Generate a complete, submission-ready ``output.csv`` for all claims.

Run from the repository root with ``python code/main.py``. The output location
is anchored to the repository root unless ``OUTPUT_PATH`` is supplied.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable

import pandas as pd

from utils.transcript import log_turn


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "dataset"
REQUIRED_COLUMNS = [
    "user_id", "image_paths", "user_claim", "claim_object",
    "evidence_standard_met", "evidence_standard_met_reason", "risk_flags",
    "issue_type", "object_part", "claim_status", "claim_status_justification",
    "supporting_image_ids", "valid_image", "severity",
]


def output_path() -> Path:
    """Return a stable path, independent of the shell working directory."""
    configured = Path(os.environ.get("OUTPUT_PATH", "output.csv")).expanduser()
    if not configured.is_absolute():
        configured = PROJECT_ROOT / configured
    return configured.resolve()


def safe_log(role: str, content: str) -> None:
    """Runtime transcript logging must never prevent a prediction from being saved."""
    try:
        log_turn(role, content)
    except OSError:
        pass


def fallback_row(row: pd.Series, error: Exception | str) -> dict[str, Any]:
    """Return a conservative, schema-valid result after a per-claim failure."""
    return {
        "user_id": row["user_id"],
        "image_paths": row["image_paths"],
        "user_claim": row["user_claim"],
        "claim_object": row["claim_object"],
        "evidence_standard_met": False,
        "evidence_standard_met_reason": "Image evidence could not be evaluated automatically.",
        "risk_flags": "manual_review_required",
        "issue_type": "unknown",
        "object_part": "unknown",
        "claim_status": "not_enough_information",
        "claim_status_justification": (
            f"Automated review unavailable ({type(error).__name__}); manual review required."
        ),
        "supporting_image_ids": "none",
        "valid_image": False,
        "severity": "unknown",
    }


def history_flags(history: dict[str, dict[str, Any]], user_id: str) -> str:
    record = history.get(user_id)
    if not record:
        return "none"
    flags = []
    if record.get("past_claim_count", 0) > 5:
        flags.append("user_history_risk")
    if record.get("manual_review_claim", 0) > 0:
        flags.append("manual_review_required")
    return ";".join(flags) or "none"


def build_pipeline() -> tuple[Callable[..., dict[str, Any]], Callable[..., dict[str, Any]], Callable[..., tuple[bool, str]], Callable[..., str]]:
    """Load model-dependent code lazily so dependency failure produces fallbacks."""
    from agent.claim_parser import extract_claim
    from agent.decision import decide
    from agent.evidence import check_evidence
    from agent.vision_agent import inspect_images

    return extract_claim, inspect_images, check_evidence, decide


def run() -> Path:
    safe_log("system", "Production run started")
    claims = pd.read_csv(DATASET_DIR / "claims.csv")
    history_rows = pd.read_csv(DATASET_DIR / "user_history.csv")
    history = {row["user_id"]: row.to_dict() for _, row in history_rows.iterrows()}
    requirements = pd.read_csv(DATASET_DIR / "evidence_requirements.csv").to_dict("records")

    try:
        extract_claim, inspect_images, check_evidence, decide = build_pipeline()
        pipeline_error: Exception | None = None
    except Exception as error:
        pipeline_error = error
        extract_claim = inspect_images = check_evidence = decide = None  # type: ignore[assignment]
        safe_log("system", f"PIPELINE INITIALIZATION ERROR: {error!r}")

    outputs: list[dict[str, Any]] = []
    for _, row in claims.iterrows():
        try:
            if pipeline_error:
                raise pipeline_error
            claim = extract_claim(row["user_claim"])
            images = [DATASET_DIR / part.strip() for part in str(row["image_paths"]).split(";")]
            vision = inspect_images([str(path) for path in images], claim)
            evidence, reason = check_evidence(
                requirements, row["claim_object"], claim["issue_type"], vision
            )
            status = decide(evidence, vision)
            outputs.append({
                "user_id": row["user_id"],
                "image_paths": row["image_paths"],
                "user_claim": row["user_claim"],
                "claim_object": row["claim_object"],
                "evidence_standard_met": evidence,
                "evidence_standard_met_reason": reason,
                "risk_flags": history_flags(history, row["user_id"]),
                "issue_type": vision.get("issue_type", "unknown"),
                "object_part": vision.get("object_part", "unknown"),
                "claim_status": status,
                "claim_status_justification": vision.get(
                    "explanation", "No image-grounded explanation returned."
                ),
                "supporting_image_ids": ";".join(vision.get("supporting_images", [])) or "none",
                "valid_image": bool(vision.get("valid_image", False)),
                "severity": vision.get("severity", "unknown"),
            })
        except Exception as error:
            safe_log("system", f"CLAIM ERROR user_id={row['user_id']!r}: {error!r}")
            outputs.append(fallback_row(row, error))

    result = pd.DataFrame(outputs, columns=REQUIRED_COLUMNS)
    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(destination, index=False)
    safe_log("system", f"Production run completed: {len(result)} rows written to {destination}")
    return destination


if __name__ == "__main__":
    written_path = run()
    print(f"Wrote {written_path}")
