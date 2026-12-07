"""Rebuild this project's PDF from its saved results, figures and analytical code."""
import json
import textwrap

import pandas as pd

from course_methods import ROOT
from report_layout import Report, WIDTH, fonts, source_listings

TITLE = "Topic 45. Occupational health and well-being of uniformed personnel"
PDF = ROOT / "Topic_45_Personnel_Wellbeing.pdf"
OUTPUT = ROOT / "outputs" / "wellbeing"


def table_data(name):
    return pd.read_csv(OUTPUT / (name + ".csv"))


def num(value, digits=2):
    return f"{value:,.{digits}f}"


def prob(value):
    return f"{value:.3g}"


def study_report(r, m):
    r.page(TITLE)
    r.para("The assignment examines occupational stress, physical and psychological well-being, "
           "work-life balance, coping and institutional support. The study asks whether the typical "
           "stress score differs across units assigned to day, rotating or night shifts.")
    r.heading("Survey design")
    r.para("The generated workforce includes 720 personnel in 36 units. Each unit contributes "
           "20 unique responses. Three zones each contain four units of each shift type. The CSV "
           "contains one survey per person. A nested JSON roster supplies each unit’s zone, "
           "shift and support-access category. The sample is a census of this simulated workforce.")
    r.para("Weekly hours and nightly sleep are measured in hours. Stress, physical well-being, "
           "work-life balance, quality of life and perceived work performance use 0–100 scales. "
           "Higher stress means more strain. Higher values on the other scales mean more favourable "
           "self-ratings. Access describes service availability. Uptake records whether a person "
           "used support. The ratings are illustrative survey measures.")
    r.heading("Statistical analysis")
    r.para("The null hypothesis is that the three shift groups have equal mean unit stress. "
           "One-way ANOVA compares 12 unit means per shift. Using one mean per unit accounts for "
           "shared conditions among respondents when constructing the comparison. Night minus day "
           "is the prespecified contrast. Its 95% interval uses 3,000 resamples of whole units "
           "within each shift. Pearson correlation relates unit mean weekly hours to unit mean stress.")
    r.para("The generator links shifts to hours and sleep, then links working conditions and "
           "support use to stress. An additional unit effect creates within-unit similarity. "
           "Physical well-being, quality of life and performance also share upstream causes. "
           "These built-in relationships guide interpretation of all reported associations.")

    r.heading("Shift profiles")
    groups = table_data("shift_profiles").set_index("shift")
    r.para("The three shift groups each contain 240 personnel. Available responses supply the "
           "means for hours, sleep and work-life balance. Each outcome score is complete.")
    names = {"hours": "Weekly hours", "sleep": "Nightly sleep (hours)", "stress": "Stress",
             "physical": "Physical well-being", "balance": "Work-life balance",
             "quality": "Quality of life", "performance": "Perceived performance"}
    r.table(["Measure", "Day", "Rotating", "Night"], [
        [name]+[num(groups.loc[g, key], 1) for g in ["Day", "Rotating", "Night"]]
        for key, name in names.items()], [212, 92, 92, WIDTH-396])
    r.para(f"Mean unit stress was {m['night_minus_day']:.1f} points higher on nights than days "
           f"(95% bootstrap interval {m['ci'][0]:.1f} to {m['ci'][1]:.1f}). "
           f"The omnibus shift comparison gave F(2, 33) = {m['anova_f']:.2f}, "
           f"p = {prob(m['anova_p'])}. Weekly hours and stress moved together at unit level "
           f"(r = {m['corr']:.2f}, p = {prob(m['corr_p'])}).")
    r.page("Staff well-being dashboard")
    r.figure(OUTPUT / "dashboard.png")
    r.caption("Figure 1. Each dot in panels A and B represents one unit of 20 personnel. Horizontal "
           "bars in panel A mark shift means. Panel C divides support users by all personnel "
           "in each access tier. Panel D compares mean self-ratings on a common scale.")
    r.heading("Support access and coping strategies")
    access = table_data("support_access").set_index("access")
    r.table(["Access", "Personnel", "Support users", "Uptake"], [
        [a, int(access.loc[a, "staff"]), int(access.loc[a, "users"]),
         f"{100*access.loc[a, 'uptake']:.1f}%"] for a in ["Limited", "Standard", "Extended"]],
        [140, 110, 120, WIDTH-370])
    coping = table_data("coping").sort_values("staff", ascending=False)
    r.para("Primary coping responses were " + ", ".join(
           f"{v.coping.lower()} ({v.staff})" for v in coping.itertuples()) +
           ". These counts describe preferences. Assessing whether a strategy improves outcomes "
           "would require follow-up observations.")

    r.para("Review roster hours and access to support in units that combine longer hours with "
           "higher mean stress. Offer support appointments compatible with each shift and protected "
           "time to attend. Track reach and uptake separately. Repeat the same survey after one "
           "roster cycle and compare changes across participating and comparison units. Aggregate "
           "reporting by unit keeps the framework focused on working conditions.")

    r.page("Stress distributions and data quality")
    r.figure(OUTPUT / "distributions.png")
    r.caption("Figure 2. The histogram shows all 720 stress scores. The cumulative curves, boxes "
           "and violins separate staff by shift. The curves move to the right for night personnel, "
           "but the overlapping boxes show why shift alone cannot determine an individual’s stress.")
    r.para("The simulated workforce shows an access gap and a shift gradient. A one-wave survey "
           "cannot establish that support use changed stress. People choose whether to use services, "
           "and hours, sleep and stress were measured together. A real follow-up would need "
           "repeated measures and records of availability, scheduling barriers and uptake. "
           "The ratings provide no basis for individual clinical or personnel decisions.")


def techniques(r, m):
    primary = "weekly hours"
    model = m["model"]
    r.heading("Source reconciliation")
    r.para("Start with 725 survey rows. Five are exact duplicates. The 720 remaining IDs "
           "link to the unit roster, which resolves 12 zone conflicts. Hours, sleep and balance "
           "each have 29 originally missing values. Six further weekly-hour entries exceed "
           "168 hours and are set to missing. All stress outcomes are observed.")
    r.heading("Missing values, noise and redundant measurements")
    r.para(f"In training data, the absolute Z-score rule (>3) flagged {model['zflag']} valid "
           f"{primary} readings. Tukey’s 1.5-IQR fences flagged {model['iqrflag']}. "
           "Plausible extremes were retained. An exported smoothing example replaces observations "
           "with the median of their training quintile. That transformation is diagnostic. "
           "The regression uses the original feature after imputation.")
    association = "shift versus primary coping strategy"
    decision = "The sample gives little evidence of an association between these categories."
    r.para(f"The chi-square redundancy check for {association} gave "
           f"χ²({model['chi_df']}) = {model['chi']:.2f}, p = {prob(model['chi_p'])}. "
           f"{decision} This exploratory feature audit uses training rows.")

    r.page("Survey data reduction and model validation")
    r.heading("Imputation accuracy")
    r.para("The audit masks about 10% of observed training cells and measures reconstruction "
           f"error in original units. The table shows {primary}. Predictive models use median "
           "imputation as a fixed, reproducible baseline. The duplicate measurement was excluded "
           f"from model inputs (training Pearson r = {model['duplicate_r']:.3f}).")
    comp = table_data("imputation_comparison")
    part = comp[comp.variable.eq(model["feature"])]
    r.table(["Training-mask reconstruction", "Masked values", "Mean absolute error"], [
            [v.method, v.masked_cells, num(v.MAE, 3)] for v in part.itertuples()],
            [224, 106, WIDTH-330])
    r.heading("Held-out prediction")
    desc = "weekly hours, sleep, balance and support use"
    output = "stress points"
    r.para(f"The regression predicts {output} from {desc}. Whole "
           f"units were allocated as groups, with {model['train_groups']} for training "
           f"({model['train']} rows) and {model['test_groups']} for testing ({model['test']} rows). "
           "The scikit-learn pipeline fits median imputation and median/IQR scaling on training "
           "rows, then fits ordinary least squares. Held-out targets enter only the evaluation.")
    r.table(["Validation measure", "Result"], [
        ["Model mean absolute error", f"{model['mae']:.2f} {output}"],
        ["Training-median baseline error", f"{model['baseline']:.2f} {output}"],
        ["Held-out R²", num(model["r2"], 3)],
        ["Principal components 1 and 2", " + ".join(f"{100*v:.1f}%" for v in model["variance"])
                                          +" of variance"],
        ["Equal-fraction stratified training sample", f"{model['sample']} rows"],
        ["Supervised tree cut points for "+primary, ", ".join(num(v, 1) for v in model["thresholds"])]
    ], [258, WIDTH-258])
    r.para("The model reduces absolute error against the training-median baseline. It explains "
           "part of the held-out variation generated by this simulation. This evaluates the "
           "workload variables as predictors of the simulated score.")
    r.heading("Data reduction")
    centers = table_data("cluster_centroids")
    r.para(f"Two-component PCA retains {100*sum(model['variance']):.1f}% of training variance. "
           f"Three k-means centroids summarize the training rows. Their {primary} ranges from "
           f"{centers[model['feature']].min():.1f} to {centers[model['feature']].max():.1f}. "
           "The linear model compresses the predictor–outcome relationship into a fitted equation. "
           "The stratified extract retains about one quarter of each training stratum. The tree "
           "learns one-variable intervals by minimizing squared error against the training outcome.")
    r.heading("OLAP analysis")
    roll = table_data("cube_roll_up").set_index("zone").loc["Central", "measure"]
    r.para(f"The Central-zone roll-up gives mean stress {roll:.2f}. Drill-down adds shift and access. "
            "Slice selects night staff. Dice selects night staff with limited or standard access. "
            "Pivot lays out shifts by zone. Every mean divides total stress by staff count.")


def contents(r, m):
    # At this point the study starts on physical page 3, after the cover and contents.
    sections = []
    for number, (title, _) in enumerate(r.pages, start=3):
        sections.append((title, number))
        if title == "Appendix B. Python source code":
            break
    r.page("Contents", first=True)
    r.table(["Section", "Page"], sections, [WIDTH-48, 48],
            destinations=[number for _, number in sections])
    r.heading("Study summary")
    r.para(f"The survey covers {m['staff']} simulated personnel in {m['units']} units. "
           f"Night units averaged {m['night_minus_day']:.1f} points higher on the 0–100 stress "
           f"scale than day units (95% bootstrap interval {m['ci'][0]:.1f} to {m['ci'][1]:.1f}). "
           "The comparison uses one mean per unit.")
    r.heading("Sources and project files")
    r.para("Dr. Mukesh Mann’s Experiments for Data Analytics and Visualization, Section 13, "
           "printed pages 43–52, gives the assignment requirements. Topic 45 appears on "
           "printed page 52. The cover uses the official IIIT Sonepat emblem. The data were "
           "generated for this assignment using roll number 12413036 as the random seed.")
    r.table(["Repository path", "Contents"], [
        ["wellbeing.py", "Survey simulation and shift analysis"],
        ["data/wellbeing/", "Personnel survey and unit roster"],
        ["outputs/wellbeing/", "Reconciled records, tables, figures and console output"],
        ["data/README.md", "Variable definitions, units and missing values"],
        ["src/course_methods.py and src/figures.py", "Analytical methods and plotting code"],
        ["src/build_report.py", "Rebuilds this report from the saved outputs"],
    ], [224, WIDTH-224])
    url = "https://github.com/tejassinghbhati/dmv-personnel-wellbeing"
    r.paragraph(url, "Sans", 9.2, 13, 10, href=url)


def console_output(r):
    r.page("Appendix A. Console output")
    log = (OUTPUT / "console.txt").read_text(encoding="utf-8")
    lines = []
    for line in log.splitlines():
        lines.extend(textwrap.wrap(line, width=91, subsequent_indent="  ",
                                   break_on_hyphens=False) or [""])
    r.code(lines, size=8.4, leading=12)
    r.heading("Reproducing this run")
    r.code(["python -m pip install -r requirements.txt", "python wellbeing.py",
            "python src/build_report.py"], size=9, leading=14)


def main():
    fonts()
    report = Report()
    metrics = json.loads((OUTPUT / "results.json").read_text(encoding="utf-8"))
    study_report(report, metrics)
    techniques(report, metrics)
    console_output(report)
    source_listings(report, [ROOT / "wellbeing.py", ROOT / "src/course_methods.py",
                             ROOT / "src/figures.py"])
    contents(report, metrics)
    report.write(PDF, TITLE, "Data Mining and Visualization | Section 13 | Topic 45 | IIIT Sonepat")
    print(PDF)


if __name__ == "__main__":
    main()
