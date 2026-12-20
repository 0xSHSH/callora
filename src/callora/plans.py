"""Convert a local plan into ordinary, confirmation-required CLI arguments."""
import json
import unicodedata


def arguments(filename):
    with open(filename, "rb") as stream:
        raw = stream.read(32769)
    if len(raw) > 32768:
        raise ValueError("plan exceeds 32 KiB")
    try:
        plan = json.loads(raw.decode("utf8"))
    except RecursionError:
        raise ValueError("invalid nesting") from None
    if not isinstance(plan, dict) or set(plan) != {"target", "goal", "context", "provider", "minutes"}:
        raise ValueError("expected a Callora plan")
    if plan["provider"] not in ("gemini", "openai", "local", "grok", "pipeline"):
        raise ValueError("unknown provider")
    if type(plan["minutes"]) is not int or not 1 <= plan["minutes"] <= 30:
        raise ValueError("choose 1–30 minutes")
    args = ["call", "--provider", plan["provider"], "--max-minutes", str(plan["minutes"])]
    for key, limit in (("goal", 500), ("context", 1000), ("target", 100)):
        value = plan[key]
        if not isinstance(value, str) or len(value) > limit:
            raise ValueError(f"invalid {key}")
        value = " ".join(value.split())
        if (key != "context" and not value) or any(
                unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in value):
            raise ValueError(f"invalid {key}")
        if key == "target":
            args.extend(["--", value])
        else:
            args.append(f"--{key}={value}")
    return args
