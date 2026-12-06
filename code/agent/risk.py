
def evaluate_history(history):

    flags=[]


    if history is None:
        return "none"


    if history["past_claim_count"] > 5:

        flags.append(
            "user_history_risk"
        )


    if history["manual_review_claim"] > 0:

        flags.append(
            "manual_review_required"
        )


    return ";".join(flags) if flags else "none"