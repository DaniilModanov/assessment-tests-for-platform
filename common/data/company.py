"""Expected content of the Why MultiBank Group page.

Headings are compared exactly. Body text is checked by a key phrase: the test must catch a missing or
swapped paragraph and stay green when an editor fixes a comma.
"""

HEADING = "Why MultiBank Group?"
INTRO_PHRASE = "one of the world’s most trusted financial institutions"  # noqa: RUF001

# Figures change with every report, so only the label and the shape of the value are fixed.
STATS = {
    "Annual turnover": r"\$[\d.,]+\s*(trillion|billion)",
    "Customers worldwide": r"[\d,]+\+",
    "Offices globally": r"\d+\+",
}

SECTIONS = {
    "A tradition of global leadership": "Founded in 2005",
    "Innovation with purpose": "technology should simplify finance",
    "Integrity built into every decision": "Trust is earned through consistent action",
}

STRENGTHS = {
    "Regulation at our core": "strict global oversight",
    "Proven track record": "years of global experience",
    "Secure & trusted": "strong risk controls",
}
