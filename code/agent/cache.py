import json
import os
import hashlib



CACHE_FILE = os.path.join(
    os.path.dirname(__file__),
    "../data/vision_cache.json"
)



def image_hash(path):

    with open(path,"rb") as f:

        return hashlib.md5(
            f.read()
        ).hexdigest()



def load_cache():

    if not os.path.exists(CACHE_FILE):

        return {}


    with open(CACHE_FILE,"r") as f:

        return json.load(f)



def save_cache(cache):

    os.makedirs(

        os.path.dirname(CACHE_FILE),

        exist_ok=True

    )


    with open(
        CACHE_FILE,
        "w"
    ) as f:

        json.dump(
            cache,
            f,
            indent=2
        )



def get_cached(path):

    cache=load_cache()

    key=image_hash(path)


    return cache.get(key)



def store_cache(path,result):

    cache=load_cache()

    key=image_hash(path)


    cache[key]=result


    save_cache(cache)