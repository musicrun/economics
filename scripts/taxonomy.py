import re
from dataclasses import dataclass


TOPIC_PHRASES = {
    "Introduction, demand and supply": (
        "scarcity",
        "opportunity cost",
        "demand",
        "supply",
        "equilibrium price",
        "consumer surplus",
        "producer surplus",
    ),
    "Elasticities": (
        "price elasticity of demand",
        "ped",
        "price elasticity of supply",
        "pes",
        "income elasticity of demand",
        "yed",
    ),
    "Government intervention": (
        "price ceiling",
        "maximum price",
        "price floor",
        "minimum price",
        "subsidy",
        "direct provision",
        "regulation",
    ),
    "Market failure and externalities": (
        "market failure",
        "external cost",
        "external benefit",
        "negative externality",
        "positive externality",
        "pigouvian",
        "social cost",
        "social benefit",
    ),
    "Public goods and common-access resources": (
        "public good",
        "free rider",
        "common access resource",
        "non-rivalrous",
        "non-excludable",
    ),
    "GDP, circular flow and business cycle": (
        "circular flow",
        "gross domestic product",
        "real gdp",
        "gdp per capita",
        "business cycle",
    ),
    "Aggregate demand and aggregate supply": (
        "aggregate demand",
        "aggregate supply",
        "short-run aggregate supply",
        "long-run aggregate supply",
        "ad/as",
        "sras",
        "lras",
    ),
    "Economic growth": (
        "economic growth",
        "long-run growth",
        "short-run growth",
        "production possibilities curve",
        "production possibility curve",
        "potential output",
        "lras",
    ),
    "Income inequality, Lorenz and Gini": (
        "income inequality",
        "lorenz curve",
        "gini coefficient",
        "gini index",
        "income distribution",
    ),
    "Tax systems and Laffer curve": (
        "direct tax",
        "indirect tax",
        "progressive tax",
        "regressive tax",
        "proportional tax",
        "laffer curve",
        "tax revenue",
        "taxation",
        "excise tax",
        "pigouvian tax",
    ),
}

MICRO_TOPICS = (
    "Introduction, demand and supply",
    "Elasticities",
    "Government intervention",
    "Market failure and externalities",
)

PLURALIZABLE_WORDS = frozenset(
    {
        "benefit",
        "ceiling",
        "coefficient",
        "cost",
        "curve",
        "cycle",
        "demand",
        "distribution",
        "elasticity",
        "externality",
        "failure",
        "floor",
        "flow",
        "good",
        "index",
        "inequality",
        "output",
        "price",
        "product",
        "provision",
        "regulation",
        "resource",
        "revenue",
        "rider",
        "scarcity",
        "subsidy",
        "supply",
        "surplus",
        "tax",
    }
)

CONTEXT_DEPENDENT_MICRO_PHRASES = ("demand", "supply", "equilibrium price")

FOREIGN_EXCHANGE_PHRASES = (
    "exchange rate",
    "foreign exchange",
    "foreign currency",
    "currency market",
)

DIAGRAM_COMMAND_PATTERN = re.compile(
    r"(?<![a-z0-9])"
    r"(?:"
    r"(?:draw|use|using)\s+"
    r"(?:(?:an?|the)\s+)?"
    r"(?:(?:appropriate|relevant|labelled|labeled|demand\s+and\s+supply)\s+)?"
    r"diagrams?"
    r"|with\s+(?:the\s+)?aid\s+of\s+(?:a\s+)?diagrams?"
    r")"
    r"(?![a-z0-9])",
    flags=re.IGNORECASE,
)

PRODUCT_EQUILIBRIUM_PATTERN = re.compile(
    r"(?<![a-z0-9])"
    r"(?:market\s+equilibrium|equilibrium\s+prices?\s+(?:of|for)\s+"
    r"(?!foreign\s+currenc(?:y|ies)\b|currenc(?:y|ies)\b|"
    r"exchange\s+rates?\b|price\s+levels?\b)"
    r"[a-z0-9])",
    flags=re.IGNORECASE,
)


@dataclass(frozen=True)
class Classification:
    topics: tuple[str, ...]
    teacher_focus: tuple[str, ...]
    in_scope: bool


def _plural_form(word: str) -> str:
    if word == "index":
        return r"(?:index|indexes|indices)"
    if word.endswith("y") and len(word) > 1 and word[-2] not in "aeiou":
        return rf"(?:{re.escape(word)}|{re.escape(word[:-1])}ies)"
    if word.endswith(("s", "x", "z", "ch", "sh")):
        return rf"(?:{re.escape(word)}|{re.escape(word)}es)"
    return rf"(?:{re.escape(word)}|{re.escape(word)}s)"


def _phrase_pattern(phrase: str) -> str:
    words = phrase.split()
    return r"[\s-]+".join(
        _plural_form(word)
        if word in PLURALIZABLE_WORDS
        else re.escape(word)
        for word in words
    )


def phrase_present(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9])" + _phrase_pattern(phrase) + r"(?![a-z0-9])"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def diagram_command_present(text: str) -> bool:
    return DIAGRAM_COMMAND_PATTERN.search(text) is not None


def classify_question(text: str, marks: int | None) -> Classification:
    matched_topics: tuple[str, ...] = tuple(
        topic
        for topic, phrases in TOPIC_PHRASES.items()
        if any(phrase_present(text, phrase) for phrase in phrases)
    )

    micro_topic = "Introduction, demand and supply"
    specific_micro_phrases = tuple(
        phrase
        for phrase in TOPIC_PHRASES[micro_topic]
        if phrase not in CONTEXT_DEPENDENT_MICRO_PHRASES
    )
    suppressible_context = (
        "Aggregate demand and aggregate supply" in matched_topics
        or any(phrase_present(text, phrase) for phrase in FOREIGN_EXCHANGE_PHRASES)
    )
    explicit_product_market_signal = (
        any(phrase_present(text, phrase) for phrase in specific_micro_phrases)
        or PRODUCT_EQUILIBRIUM_PATTERN.search(text) is not None
        or (
            phrase_present(text, "equilibrium price")
            and any(
                phrase_present(text, phrase)
                for phrase in (
                    "subsidy",
                    "indirect tax",
                    "price ceiling",
                    "price floor",
                    "maximum price",
                    "minimum price",
                )
            )
        )
    )
    topics: tuple[str, ...] = tuple(
        topic
        for topic in matched_topics
        if not (
            topic == micro_topic
            and suppressible_context
            and not explicit_product_market_signal
        )
    )

    focus = []
    if "Economic growth" in topics and marks == 10:
        focus.append("Economic growth 10-marker")
    if phrase_present(text, "laffer curve") and marks is not None and 0 < marks < 5:
        focus.append("Laffer curve 2-marker")
    if any(
        phrase_present(text, phrase)
        for phrase in ("lorenz curve", "gini coefficient", "gini index")
    ):
        focus.append("Lorenz curve and calculation")
    if diagram_command_present(text) and any(
        topic in topics for topic in MICRO_TOPICS
    ):
        focus.append("Microeconomics diagram")
    if (
        "Tax systems and Laffer curve" in topics
        or phrase_present(text, "indirect tax")
    ):
        focus.append("Tax-focused")

    return Classification(
        topics=topics,
        teacher_focus=tuple(focus),
        in_scope=bool(topics),
    )
