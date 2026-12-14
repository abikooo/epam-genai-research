# plausible but irrelevant records for the "noisy corpus" condition (synthetic)
_ROWS = [
    ("draft_sop_uf.md", "UF skid backwash triggers at 3 bar differential pressure. Flush for 5 minutes."),
    ("old_incidents.md", "Intake pump P-02 tripped on motor overload during storm turbidity in March 2025."),
    ("old_incidents.md", "Permeate tank level alarm cleared by the shift lead after a sensor restart."),
    ("vendor_bulletin_pumps.md", "Vendor bulletin: seal kits for high-pressure pumps need inspection within 60 days."),
    ("chemical_permit.md", "Antiscalant dosing permit: monthly usage report goes to the regulator."),
    ("maintenance_notes.md", "Cartridge prefilters replaced on all trains during the June outage."),
    ("waste_policy.md", "Spent membrane elements are stored 30 days before disposal by a licensed contractor."),
    ("training.md", "Operators renew confined space training every 12 months."),
    ("energy_report.md", "Energy recovery device efficiency fell 2 percent over the third quarter."),
    ("visitor_policy.md", "Visitors sign in at the gate and wear eye protection near the RO building."),
    ("lab_methods.md", "Salinity probes at the intake are calibrated weekly against a lab standard."),
    ("audit_2025.md", "The 2025 audit closed two findings about late logbook signatures."),
]
DISTRACTORS = [
    {"file_name": f, "status": "active", "text": f"[{f}]\n{t}"} for f, t in _ROWS
]
