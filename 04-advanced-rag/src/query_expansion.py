
import re


VOCABULARY = [
    (r"\b(?:swap|replace|replacement)\b",
     "replacement maintenance installed components"),

    (r"\b(?:exemption|waiver)\b",
     "engineering waiver authorization"),

    (r"\b(?:went down|outage|shutdown|tripped)\b",
     "incident automatic trip shutdown"),

    (r"\b(?:rinse|rinsing|flush)\b",
     "flush procedure"),

    (r"\b(?:cap|salinity|outfall)\b",
     "brine discharge salinity limit"),

    (r"\b(?:called|call|page|told|notification)\b",
     "escalation notification policy"),

    (r"\b(?:gear|equipment|elements|cartridges)\b",
     "installed components membrane elements"),

    (r"\b(?:recall|recalled|defective)\b",
     "vendor bulletin recall manufacturing lot"),

    (r"\b(?:expiry|expiration|expire)\b",
     "waiver expiration validity"),

    (r"\b(?:used to|historical|previous|old)\b",
     "historical superseded previous procedure"),

    (r"\b(?:sensor job|calibration|calibrated)\b",
     "incident sensor calibration"),

    (r"\b(?:limit|setpoint|threshold)\b",
     "operational limit threshold setpoint"),
]


def expand_query(query):
    normalized = re.sub(
        r"\b([ABC])\b",
        lambda m: f"Train {m.group(1)}",
        query,
    )

    normalized = re.sub(
        r"\btrain\s+train\b",
        "Train",
        normalized,
        flags=re.I,
    )

    additions = []

    for pattern, terms in VOCABULARY:
        if re.search(pattern, query, re.I):
            additions.append(terms)

    return " ".join(
        [normalized] + additions
    )
