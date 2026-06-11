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
        "economic activity",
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

DIAGRAM_COMMANDS = (
    "draw a diagram",
    "using a diagram",
    "with the aid of a diagram",
)

CONTEXT_DEPENDENT_MICRO_PHRASES = ("demand", "supply", "equilibrium price")

FOREIGN_EXCHANGE_PHRASES = (
    "exchange rate",
    "foreign exchange",
    "foreign currency",
    "currency market",
)


@dataclass(frozen=True)
class Classification:
    topics: tuple[str, ...]
    teacher_focus: tuple[str, ...]
    in_scope: bool


def phrase_present(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None


def classify_question(text: str, marks: int | None) -> Classification:
    topics = [
        topic
        for topic, phrases in TOPIC_PHRASES.items()
        if any(phrase_present(text, phrase) for phrase in phrases)
    ]

    micro_topic = "Introduction, demand and supply"
    specific_micro_phrases = tuple(
        phrase
        for phrase in TOPIC_PHRASES[micro_topic]
        if phrase not in CONTEXT_DEPENDENT_MICRO_PHRASES
    )
    generic_micro_context = (
        "Aggregate demand and aggregate supply" in topics
        or any(
            phrase_present(text, phrase)
            for phrase in FOREIGN_EXCHANGE_PHRASES
        )
    )
    if (
        micro_topic in topics
        and generic_micro_context
        and not any(
            phrase_present(text, phrase)
            for phrase in specific_micro_phrases
        )
    ):
        topics.remove(micro_topic)

    topics = tuple(topics)

    focus = []
    if "Economic growth" in topics and marks == 10:
        focus.append("Economic growth 10-marker")
    if phrase_present(text, "laffer curve") and marks == 2:
        focus.append("Laffer curve 2-marker")
    if any(
        phrase_present(text, phrase)
        for phrase in ("lorenz curve", "gini coefficient", "gini index")
    ):
        focus.append("Lorenz curve and calculation")
    if any(phrase_present(text, command) for command in DIAGRAM_COMMANDS) and any(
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
