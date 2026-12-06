
def decide(
    evidence,
    vision
):


    if not evidence:

        return "not_enough_information"


    if vision["issue_type"]=="none":

        return "contradicted"


    if vision["supporting_images"]:

        return "supported"


    return "not_enough_information"
