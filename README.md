# Occupational health and well-being of uniformed personnel

**Data Mining and Visualization · Topic 45 · IIIT Sonepat**  
Tejas Singh Bhati · Roll No. 12413036 · DSA 2024–28  
Submitted to Dr. Mukesh Mann · Academic session 2026–27

[Open the project report (PDF)](Topic_45_Personnel_Wellbeing.pdf)

How do stress and working conditions vary across day, rotating and night shifts? This study uses a synthetic survey of 720 uniformed personnel in 36 units. The mean stress score in night units exceeded that in day units by 10.2 points on a 0–100 scale (95% bootstrap interval 7.4 to 13.0).

## Project materials

- [Analysis and data generator](wellbeing.py)
- [Synthetic data](data/wellbeing/) and [data dictionary](data/README.md)
- [Shift profiles](outputs/wellbeing/shift_profiles.csv), [dashboard](outputs/wellbeing/dashboard.png) and [distribution plots](outputs/wellbeing/distributions.png)
- [Full results](outputs/wellbeing/results.json), [console output](outputs/wellbeing/console.txt) and [all output tables](outputs/wellbeing/)

## Reproduce the report

Run these commands from the repository root with Python 3.13.

```sh
python -m pip install -r requirements.txt
python wellbeing.py
python src/build_report.py
```

The analysis uses roll number 12413036 as its random seed and regenerates the bundled data and output files. To rebuild only the PDF from the saved results, run the last command. The report includes the analytical code and console output in its appendices.

The assignment follows *Experiments for Data Analytics and Visualization*, Dr. Mukesh Mann, Section 13, Topic 45, printed page 52. The cover uses the [official IIIT Sonepat logo](https://iiitsonepat.ac.in/assets/logo-Vlr40RHh.png).
