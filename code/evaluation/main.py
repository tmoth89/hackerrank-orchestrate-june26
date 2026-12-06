import os
import sys
import time
import pandas as pd
from tqdm import tqdm


# Allow imports from code/
sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)


from utils.csv_loader import (
    load_history,
    load_requirements
)

from utils.transcript import log_turn

from agent.claim_parser import (
    extract_claim
)

from agent.vision_agent import (
    inspect_images
)

from agent.evidence import (
    check_evidence
)

from agent.risk import (
    evaluate_history
)

from agent.decision import (
    decide
)



BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "../.."
    )
)


DATASET_DIR = os.path.join(
    BASE_DIR,
    "dataset"
)



def run_pipeline(row, history, requirements):


    claim = extract_claim(
        row.user_claim
    )


    image_paths = [
        os.path.join(
            DATASET_DIR,
            p
        )
        for p in row.image_paths.split(";")
    ]


    vision = inspect_images(
        image_paths,
        claim
    )


    evidence_met, evidence_reason = check_evidence(

        requirements,

        row.claim_object,

        claim["issue_type"],

        vision
    )



    status = decide(
        evidence_met,
        vision
    )


    log_turn(
        "system",
        f"""
Claim:
{claim}

Vision:
{vision}

Evidence:
{evidence_met}

Decision:
{status}
"""
    )


    return {

        "user_id":
            row.user_id,


        "claim_status":
            status,


        "issue_type":
            vision["issue_type"],


        "object_part":
            vision["object_part"],


        "severity":
            vision["severity"],


        "evidence_standard_met":
            evidence_met,


        "valid_image":
            vision["valid_image"],


        "risk_flags":
            evaluate_history(
                history.get(
                    row.user_id
                )
            )
    }



def accuracy(
    predictions,
    truth,
    column
):

    return round(

        (
            predictions[column]
            ==
            truth[column]

        ).mean(),

        3

    )



def main():

    log_turn(
        "system",
        "Evaluation run started"
    )

    start=time.time()



    sample_path=os.path.join(
        DATASET_DIR,
        "sample_claims.csv"
    )


    history_path=os.path.join(
        DATASET_DIR,
        "user_history.csv"
    )


    req_path=os.path.join(
        DATASET_DIR,
        "evidence_requirements.csv"
    )



    samples=pd.read_csv(
        sample_path
    )


    history=load_history(
        history_path
    )


    requirements=load_requirements(
        req_path
    )



    results=[]



    for _,row in tqdm(
        samples.iterrows(),
        total=len(samples)
    ):


        try:
            result = run_pipeline(

                row,

                history,

                requirements

            )
        except Exception as e:
            log_turn("system", f"ERROR: {repr(e)}")
            raise

        results.append(result)



    log_turn(
        "system",
        "Evaluation run completed"
    )

    predictions=pd.DataFrame(
        results
    )



    expected=samples



    metrics={

        "claim_status_accuracy":
            accuracy(
                predictions,
                expected,
                "claim_status"
            ),


        "issue_type_accuracy":
            accuracy(
                predictions,
                expected,
                "issue_type"
            ),


        "object_part_accuracy":
            accuracy(
                predictions,
                expected,
                "object_part"
            ),


        "severity_accuracy":
            accuracy(
                predictions,
                expected,
                "severity"
            ),


        "evidence_accuracy":
            accuracy(
                predictions,
                expected,
                "evidence_standard_met"
            )
    }



    runtime=time.time()-start



    report=f"""

# Multi-Modal Evidence Review Evaluation


## Dataset

Samples evaluated:
{len(samples)}


## Accuracy


"""



    for k,v in metrics.items():

        report += f"""
{k}: {v}
"""



    report += f"""

## Runtime

Approximate runtime:
{runtime:.2f} seconds


## Operational Analysis


Model calls:
{len(samples)}


Images processed:
Estimated from sample image paths


Strategy:

- One multimodal call per claim
- Evidence requirements loaded once
- User history cached in memory
- Retry logic recommended for production
- Batch requests recommended for scaling


"""



    report_path=os.path.join(

        os.path.dirname(__file__),

        "evaluation_report.md"

    )


    with open(
        report_path,
        "w"
    ) as f:

        f.write(report)



    print(
        f"Evaluation complete: {report_path}"
    )



if __name__=="__main__":
    main()