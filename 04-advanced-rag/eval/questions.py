# each item: two phrasings and the facts that the context must contain.
# a fact is a substring of the source data, so it does not depend on chunking.
TRIP68 = "triggers at 68 bar"
FLUSH = "flush the train for 20 minutes"
OLD = "trip limit at 72 bar"
NORMAL = "Normal limit: 2.0 PSU"
KELP = "stricter limit of 1.2 psu"
RECALL = "K9-2207 through K9-2219"
W09 = "until 2026-12-15"
PAGE = "within 10 minutes"
REG = "within 24 hours"
INC_B = "INC-2026-1014-B"
INC_A = "INC-2026-0922-A"
LOT_A = "lot K9-2301"
LOT_B = "lot K9-2211"
LOT_C = "lot K9-2208"

QUESTIONS = [
    ("Is Train B affected by the membrane recall?", "B membranes recalled or not?", [LOT_B, RECALL]),
    ("Is Train A affected by the membrane recall?", "do we have to swap the Train A elements?", [LOT_A, RECALL]),
    ("Must Train C replace its membranes now?", "can C keep running its current lot?", [LOT_C, RECALL, W09]),
    ("Does Train B have a waiver for its recalled membranes?", "any exemption for B's lot?", [LOT_B, RECALL, W09]),
    ("Who do we page for the Train B trip on 14 October, and how fast?", "B went down on the 14th. who gets called and when?", [INC_B, PAGE]),
    ("Did the Train B incident exceed the active trip setpoint?", "was 69 on B actually over the limit?", [INC_B, TRIP68]),
    ("What flush applies after the Train B trip on 14 October?", "B tripped. how long do we rinse it?", [INC_B, FLUSH]),
    ("Which brine limit applied on the date of the Train B trip?", "salinity cap on the day B went down?", [INC_B, KELP]),
    ("Which brine limit applied when Train A was calibrated in September?", "outfall cap on the day of the A sensor job?", [INC_A, KELP]),
    ("Did the Train A event on 22 September need a pressure trip response?", "was the 22 Sep A outage a high pressure shutdown?", [INC_A, TRIP68]),
    ("After a high pressure trip, what brine limit must we check in October?", "post-trip in autumn, what salinity number do we verify?", [FLUSH, KELP]),
    ("Train B tripped at 69 bar on 14 October. Which SOP applies and is its lot recalled?", "69 bar on B, what now, and are those membranes bad?", [TRIP68, LOT_B, RECALL]),
    ("How did the trip setpoint change from the old SOP to the current one?", "we used to trip at a different pressure, what was it and what is it now?", [OLD, TRIP68]),
    ("If the brine limit is breached during kelp bloom, what is the limit and who is told?", "over on salinity in October: what number, and who hears about it?", [KELP, REG]),
    ("Which trains have a recalled lot installed?", "what gear here is hit by the KV9 bulletin?", [RECALL, LOT_B, LOT_C]),
    ("When does the waiver for Train C end and why does C need it?", "C's exemption: expiry and reason?", [W09, LOT_C, RECALL]),
    ("What is the current automatic RO trip pressure?", "when does a train cut out on pressure?", [TRIP68]),
    ("What is the normal brine salinity limit?", "outfall cap outside bloom season?", [NORMAL]),
    ("How fast must the shift lead be paged for an S2 incident?", "S2, how long to call the lead?", [PAGE]),
    ("Which membrane lots are recalled?", "bad KV9 batch numbers?", [RECALL]),
]
