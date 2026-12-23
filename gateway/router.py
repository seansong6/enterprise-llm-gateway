"""Pure routing functions. No provider calls; no production security claims."""
from dataclasses import dataclass, asdict
from math import isfinite

def number(value, name, lower=0, upper=float("inf")):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not lower <= value <= upper:
        raise ValueError(f"Invalid {name}: {value!r}")
    return value

@dataclass(frozen=True)
class Settings:
    allowed_models: tuple
    data_class: str
    task: str
    required_capabilities: tuple
    max_cost: float
    max_latency: float
    min_quality: float
    input_tokens: int
    max_output_tokens: int
    weights: tuple

def compile_settings(org, project, request):
    """Intersect restrictions; request metadata can only tighten policy.
    Caller must authenticate identity and establish data class upstream.
    """
    classes = org["data_classes"]
    # A project's default classification is a floor, not a user override.
    default = project["default_data_class"]
    declared = request.get("data_class", default)
    if default not in classes or declared not in classes:
        raise ValueError("Unknown data classification")
    data_class = max((default, declared), key=classes.index)
    allowed = (set(org["allowed_models"]) &
               set(project["allowed_models"]) &
               set(org["data_class_models"][data_class]))
    def tighten(key):
        return min(number(p[key], key) for p in (org, project, request) if key in p)
    min_quality = max(number(p["min_quality"], "min_quality", 0, 1)
                      for p in (org, project, request) if "min_quality" in p)
    caps = set(project.get("required_capabilities", [])) | set(request.get("required_capabilities", []))
    task = request["task"]
    if task not in org["tasks"]:
        raise ValueError("Unknown task; classify or ask for clarification")
    caps |= set(org["tasks"][task])
    weights = tuple(number(project["weights"][k], k) for k in ("quality", "cost", "latency"))
    if sum(weights) == 0:
        raise ValueError("Weights must sum to a positive number")
    tokens = []
    for key in ("input_tokens", "max_output_tokens"):
        v = request[key]
        if type(v) is not int or v < 1:
            raise ValueError(f"Invalid {key}")
        tokens.append(v)
    return Settings(tuple(sorted(allowed)), data_class, task, tuple(sorted(caps)),
                    tighten("max_cost"), tighten("max_latency"), min_quality,
                    *tokens, tuple(w/sum(weights) for w in weights))

def route(settings, models, strategy="weighted"):
    """Return all exclusions and scores. Profiles and prices are explicit inputs."""
    if strategy not in ("weighted", "cheapest", "strongest"):
        raise ValueError("Unknown strategy")
    candidates = []
    for m in models:
        reasons = []
        name = m["id"]
        if name not in settings.allowed_models: reasons.append("policy")
        if not m.get("available", False): reasons.append("unavailable")
        if not set(settings.required_capabilities).issubset(m["capabilities"]): reasons.append("capability")
        if settings.input_tokens + settings.max_output_tokens > m["context_tokens"]: reasons.append("context")
        if settings.max_output_tokens > m["max_output_tokens"]: reasons.append("output_limit")
        quality = m["quality_by_task"].get(settings.task)
        latency = m["latency_by_task_s"].get(settings.task)
        if quality is None or latency is None:
            reasons.append("missing_profile")
        else:
            number(quality, "quality", 0, 1)
            number(latency, "latency")
            if quality < settings.min_quality: reasons.append("quality")
            if latency > settings.max_latency: reasons.append("estimated_latency")
        cost = (settings.input_tokens * number(m["input_usd_per_million"], "input price") +
                settings.max_output_tokens * number(m["output_usd_per_million"], "output price")) / 1_000_000
        # Quoted token estimate, not guaranteed final provider billing.
        if cost > settings.max_cost: reasons.append("estimated_cost")
        score = None
        if not reasons:
            wq,wc,wl = settings.weights
            score = wq*quality - wc*(cost/settings.max_cost if settings.max_cost else 0) - wl*(latency/settings.max_latency if settings.max_latency else 0)
        candidates.append(dict(model=name, reasons=reasons, estimated_cost=cost, expected_quality=quality,
                               estimated_latency=latency, score=score))
    eligible = [c for c in candidates if not c["reasons"]]
    keys = {"weighted":lambda c:(-c["score"],c["model"]),
            "cheapest":lambda c:(c["estimated_cost"],c["model"]),
            "strongest":lambda c:(-c["expected_quality"],c["model"])}
    eligible.sort(key=keys[strategy])
    return {"selected_model": eligible[0]["model"] if eligible else None,
            "status":"selected" if eligible else "no_eligible_model",
            "strategy":strategy, "settings":asdict(settings), "candidates":candidates}
