"""Keyword labeller: the simple baseline a small LLM will have to beat later.

It labels the prompt and passes the original text through unchanged.
"""
import re

# Checked in order; the first group that matches wins.
# Advice comes first: a request for a decision is advice even if it mentions code.
RULES = [
    ("advice", [
        r"\bshould (i|we|my|our)\b", r"\bwhat (should|would|do) (i|we|you) (do|think|suggest|recommend|choose|pick)\b",
        r"\bwould you (do|choose|pick|recommend|suggest)\b", r"\b(is|was) (it|this|that) a (good|bad|smart) idea\b",
        r"\b(is|are) (it|this|that|these) worth\b", r"\b(any|your|some) (advice|thoughts|opinion|suggestions)\b",
        r"\bhow would you (approach|handle)\b", r"\bpros and cons\b",
    ]),
    ("code", [
        r"```", r"\b(python|javascript|typescript|java|sql|html|css|bash|regex|c\+\+|rust|golang)\b",
        r"\b(write|fix|debug|refactor|implement|optimi[sz]e)\b.{0,40}\b(function|script|code|class|query|program|bug|test|api)\b",
        r"\b(traceback|stack trace|exception|syntax error|compile[rs]?|unit tests?|null pointer)\b",
        r"\b(def|class|import|return) \w+", r"\bleetcode\b", r"\b(input|output): ",
    ]),
    ("knowledge", [
        r"\b(calculate|compute|derive|prove|solve|estimate|determine|probability|explain|compare|discuss|describe)\b",
        r"\bfind (the|a|an)\b", r"\bwhy (do|does|did|is|are|was|were)\b", r"\bhow (do|does|did|is|are) (?!(i|we|you)\b)",
        r"\bdifference between\b", r"\bwhat (happens|causes|would happen)\b", r"\bhow (much|long|fast|far) (will|would|does|is)\b",
    ]),
    ("factual", [
        r"\b(who|whom|whose|when|where)\b", r"\b(what|which|in what|in which) (year|day|month|date|city|country|town|person|number)\b",
        r"\b(what|which) (is|was|are|were) the (name|title|capital|full name|first|last)\b",
        r"\bhow (many|old|tall)\b", r"\bwhat (is|was)\b",
    ]),
]

# Signs of private data. This is a rough tripwire, not real data-loss prevention.
PRIVATE = [
    ("an email address", r"\b[\w.+-]+@[\w-]+\.\w{2,}\b"),
    ("a phone number", r"(?<!\d)(\+?\d{1,2}[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)"),
    ("a long card-like number", r"(?<!\d)(\d[ -]?){13,16}(?!\d)"),
    ("a password or key", r"\b(password|api[ _-]?key|secret key|access token)\b"),
    ("the word 'confidential'", r"\bconfidential\b"),
    ("salary or medical details", r"\b(salary|salaries|medical record|diagnosis of)\b"),
]


def label(prompt):
    """Return (label, the words that decided it). 'unsure' when nothing matches."""
    for name, patterns in RULES:
        for pattern in patterns:
            found = re.search(pattern, prompt, re.IGNORECASE | re.DOTALL)
            if found:
                return name, " ".join(found.group(0).split())[:50]
    return "unsure", None


def private_signs(prompt):
    return [name for name, pattern in PRIVATE if re.search(pattern, prompt, re.IGNORECASE)]
