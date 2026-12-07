# Data dictionary for Topic 45

All records are synthetic. The generator uses the roll number **12413036** as its seed. Reconciled records retain missing measurements. The model fits its imputer on training observations.

The staff survey contains one record per person plus five deliberately repeated rows. The roster contains one record per unit. Each of 36 units contributes 20 staff. Shift varies by unit. The survey records one cross-section of the simulated workforce.

| Field | Meaning |
| --- | --- |
| `person_id`, `unit_id`, `reported_zone` | Unique survey respondent, roster join key and zone as reported in the source survey. |
| `hours`, `minutes_copy` | Weekly duty hours and a redundant copy in minutes. The model excludes the copy. |
| `sleep` | Average nightly sleep, in hours. |
| `balance`, `stress` | Simulated work-life balance and stress scores on 0–100 scales. Higher stress indicates more strain. Higher balance is favourable. |
| `physical`, `quality`, `performance` | Self-rated physical well-being, quality of life and perceived work performance, from 0 to 100. Higher values are favourable. |
| `coping`, `support_used` | Primary coping strategy and indicator of support use (1 for yes, 0 for no). |
| `unit.key`, `unit.zone` | Roster's canonical unit identifier and zone. |
| `welfare.access`, `welfare.rota` | Unit-level service availability (limited, standard or extended) and shift (day, rotating or night). |
| `zone`, `access`, `shift`, `staff_count` | Reconciled dimensions and a constant one per person for weighted cube calculations. |

The survey deliberately contains missing hours, sleep and balance measurements, inconsistent ID formatting and zone conflicts. Week lengths above 168 hours are set to missing. Descriptive means use available responses. In the generator, rota influences hours and sleep, service availability influences uptake, and workload, sleep, balance, support use and unit-level variation contribute to stress. These design choices limit generalization to actual personnel.
