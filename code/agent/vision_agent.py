# code/agent/vision_agent.py

from agent.backends.mlx_backend import MLXBackend

from agent.cache import (
    get_cached,
    store_cache
)

from utils.transcript import log_turn



# Initialize backend once
# This loads Qwen2.5-VL through MLX
backend = MLXBackend()



def inspect_images(
    image_paths,
    claim
):
    """
    Analyze images for a claim.

    Flow:

    image
        |
        v
    cache lookup
        |
        +--> hit
        |       return cached result
        |
        +--> miss
                |
                v
            MLX VLM inference
                |
                v
            store result

    """

    cached_results = []

    uncached_images = []



    # Check image cache first
    for image_path in image_paths:


        cached = get_cached(
            image_path
        )


        if cached:

            cached_results.append(
                cached
            )

        else:

            uncached_images.append(
                image_path
            )



    # If every image was cached,
    # avoid model call completely
    if not uncached_images:


        return merge_results(
            cached_results
        )



    # Build vision prompt

    prompt = f"""
You are a damage claim inspection agent.

Images are the primary source of truth.

User claim:

{claim}


Analyze the submitted images.

Return ONLY valid JSON:

{{
    "issue_type":
        "dent | scratch | crack | glass_shatter |
         broken_part | missing_part |
         torn_packaging | crushed_packaging |
         water_damage | stain | none | unknown",

    "object_part":
        "relevant damaged part",

    "severity":
        "none | low | medium | high | unknown",

    "valid_image":
        true,

    "quality_flags":
        [],

    "supporting_images":
        [],

    "explanation":
        "short image grounded explanation"
}}

Rules:

- Do not trust the claim if images disagree.
- Do not infer hidden damage.
- Mention only visible evidence.
"""



    # Call MLX + Qwen backend

    log_turn(
        "user",
        f"""
IMAGES:
{uncached_images}

PROMPT:
{prompt}
"""
    )
    try:
        vision_result = backend.analyze(

            uncached_images,

            prompt

        )
    except Exception as e:
        log_turn("system", f"ERROR: {repr(e)}")
        raise
    log_turn("assistant", str(vision_result))



    # Store each image analysis

    for image_path in uncached_images:


        store_cache(

            image_path,

            vision_result

        )



    # Combine cached + new findings

    return merge_results(

        cached_results
        +
        [
            vision_result
        ]

    )





def merge_results(results):

    """
    Combine multiple image observations.

    The VLM sees multiple images together,
    so normally the newest result is the best.

    This function exists so we can later add:
    - confidence scoring
    - multi-image voting
    - contradiction handling
    """


    if not results:


        return {

            "issue_type":"unknown",

            "object_part":"unknown",

            "severity":"unknown",

            "valid_image":False,

            "quality_flags":[
                "damage_not_visible"
            ],

            "supporting_images":[],

            "explanation":
                "No usable image evidence"

        }



    return results[-1]