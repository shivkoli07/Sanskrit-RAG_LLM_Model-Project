
import re


# ==========================================
# BHAGAVAD GITA CONCEPT DICTIONARY
# ==========================================

CONCEPTS = {

    "peace": [
        "peace",
        "inner peace",
        "tranquility",
        "calmness",
        "freedom from desire",
        "freedom from attachment",
        "control of senses",
        "contentment",
        "serenity"
    ],

    "soul": [
        "eternal soul",
        "self",
        "atman",
        "imperishable",
        "immortal",
        "unborn",
        "indestructible",
        "unchanging"
    ],

    "karma yoga": [
        "selfless action",
        "performance of duty",
        "detachment",
        "action without attachment",
        "renunciation of fruits",
        "work without desire for results"
    ],

    "fruits of action": [
        "results of action",
        "fruits of work",
        "attachment to results",
        "detachment from results",
        "desireless action",
        "karma phala"
    ],

    "control the mind": [
        "mind control",
        "self discipline",
        "meditation",
        "concentration",
        "mental restraint",
        "control of senses"
    ],

    "steady wisdom": [
        "person of steady wisdom",
        "stable intelligence",
        "self realization",
        "equanimity",
        "steadfast wisdom",
        "control of desires"
    ],

    "sacrifice": [
        "yajna",
        "selfless offering",
        "duty as sacrifice",
        "detachment",
        "spiritual offering",
        "performance of action"
    ]
}


# ==========================================
# QUERY EXPANSION
# ==========================================

def expand_query(query):

    normalized_query = re.sub(
        r"\s+",
        " ",
        query.lower()
    ).strip()

    expanded_terms = []

    for concept, related_terms in CONCEPTS.items():

        if concept in normalized_query:

            expanded_terms.extend(related_terms)

    # Remove duplicate terms while preserving order.
    expanded_terms = list(
        dict.fromkeys(expanded_terms)
    )

    if not expanded_terms:
        return query

    expanded_query = (
        query + " " + " ".join(expanded_terms)
    )

    return expanded_query


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    test_queries = [
        "What is the nature of the eternal soul?",
        "How can a person attain peace?",
        "What is Karma Yoga?",
        "What does Krishna say about the fruits of action?",
        "How should a person control the mind?"
    ]

    for query in test_queries:

        print("\nOriginal:", query)

        print(
            "Expanded:",
            expand_query(query)
        )
