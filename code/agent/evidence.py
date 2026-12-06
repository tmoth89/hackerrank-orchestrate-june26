def check_evidence(
    requirements,
    obj,
    issue,
    vision_result
):


    matching = [

        r for r in requirements

        if r["claim_object"] in [
            obj,
            "all"
        ]

        and issue in r["applies_to"]

    ]


    if not matching:

        return True,"No specific evidence rule"


    explanation = matching[0][
        "minimum_image_evidence"
    ]


    if vision_result["valid_image"]:

        return True, explanation


    return False,"Image quality insufficient"
