# code/agent/backends/mlx_backend.py

from mlx_vlm import load, generate

import json



class MLXBackend:

    _instance = None


    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance


    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        print("Loading Qwen2.5-VL through MLX...")

        self.model, self.processor = load(
            "mlx-community/Qwen2.5-VL-3B-Instruct-4bit"
        )

        print("Model loaded.")



    def analyze(
    self,
    image_paths,
    prompt
):

     result = generate(
        self.model,
        self.processor,
        prompt=prompt,
        image=image_paths
    )


     return extract_json(
        result.text
    )




    def analyze_text(
    self,
    prompt
):

     result = generate(
        self.model,
        self.processor,
        prompt=prompt
    )


     return extract_json(
        result.text
    )


def extract_json(text):

    if not isinstance(text, str):
        text = str(text)

    candidates = _find_json_candidates(text)

    for candidate in candidates:
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            try:
                cleaned = candidate.replace("\n", " ")
                return json.loads(cleaned)
            except json.JSONDecodeError:
                continue

    raise ValueError(
        f"No valid JSON found in model output:\n{text[:500]}..."
    )


def _find_json_candidates(text):

    candidates = []


    import re
    code_blocks = re.finditer(
        r"```(?:json)?\s*\n?(.*?)```",
        text,
        re.DOTALL
    )
    for m in code_blocks:
        content = m.group(1).strip()
        if content.startswith("{") and content.endswith("}"):
            candidates.append(content)


    start = text.find("{")
    if start != -1:
        depth = 0
        end = None
        for i in range(start, len(text)):
            char = text[i]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end is not None:
            candidate = text[start:end]
            if candidate not in candidates:
                candidates.append(candidate)


    for i in range(len(text)):
        if text[i] == "{":
            depth = 0
            for j in range(i, len(text)):
                if text[j] == "{":
                    depth += 1
                elif text[j] == "}":
                    depth -= 1
                    if depth == 0:
                        candidate = text[i:j+1]
                        if candidate not in candidates:
                            candidates.append(candidate)
                        break


    seen = set()
    unique = []
    for c in candidates:
        h = c
        if h not in seen:
            seen.add(h)
            unique.append(c)
    return unique