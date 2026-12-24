
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ==================================================
# 1. PATHS AND INPUT FILES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "DATA" / "PROCESSED"
REPORT_DIR = BASE_DIR / "reports"

OUTPUT_FILE = REPORT_DIR / "Sprint_3_Progress_Report.docx"

comparison_file = REPORT_DIR / "model_comparison_summary.csv"
final_metrics_file = REPORT_DIR / "sprint3_final_test_metrics.csv"
year_errors_file = REPORT_DIR / "test_year_errors.csv"
country_errors_file = REPORT_DIR / "test_country_errors.csv"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. LOAD RESULTS
# ==================================================

comparison = pd.read_csv(comparison_file)
final_metrics = pd.read_csv(final_metrics_file)
year_errors = pd.read_csv(year_errors_file)
country_errors = pd.read_csv(country_errors_file)

best_test = final_metrics.sort_values("MAE").iloc[0]

expected_models = [
    "Persistence Baseline",
    "Linear Regression",
    "Ridge Regression",
    "Random Forest",
]

print("Sprint 3 result files loaded.")


# ==================================================
# 3. DOCUMENT SETUP
# ==================================================

doc = Document()

section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles

styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(10)

for style_name in ["Heading 1", "Heading 2"]:
    styles[style_name].font.name = "Arial"
    styles[style_name].font.color.rgb = RGBColor(31, 78, 121)

styles["Heading 1"].font.size = Pt(16)
styles["Heading 2"].font.size = Pt(12)


# ==================================================
# 4. HELPER FUNCTIONS
# ==================================================

def shade_cell(cell, fill):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_text(cell, value, bold=False, color=None):
    cell.text = str(value)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Arial"
            run.font.size = Pt(9)
            run.bold = bold

            if color:
                run.font.color.rgb = RGBColor(*color)


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_text(cell, header, bold=True, color=(255, 255, 255))
        shade_cell(cell, "1F4E79")

    for row in rows:
        cells = table.add_row().cells

        for index, value in enumerate(row):
            set_cell_text(cells[index], value)

    doc.add_paragraph()
    return table


def add_bullet(text):
    doc.add_paragraph(text, style="List Bullet")


def add_figure(filename, caption, width=6.2):
    path = REPORT_DIR / filename

    if not path.exists():
        print("Figure not found:", filename)
        return

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(
        str(path),
        width=Inches(width)
    )

    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = caption_paragraph.add_run(caption)
    run.italic = True
    run.font.size = Pt(9)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = paragraph.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)


# Add page numbers
for current_section in doc.sections:
    add_page_number(current_section.footer.paragraphs[0])


# ==================================================
# 5. COVER PAGE
# ==================================================

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(90)

run = title.add_run("EV TRANSITION INTELLIGENCE")
run.bold = True
run.font.name = "Arial"
run.font.size = Pt(24)
run.font.color.rgb = RGBColor(31, 78, 121)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = subtitle.add_run(
    "Predicting and Explaining the Global Shift "
    "from Fossil-Fuel Transport to Electric Mobility"
)
run.font.size = Pt(15)

doc.add_paragraph()
doc.add_paragraph()

sprint_title = doc.add_paragraph()
sprint_title.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = sprint_title.add_run("SPRINT 3 PROGRESS REPORT")
run.bold = True
run.font.size = Pt(18)

description = doc.add_paragraph()
description.alignment = WD_ALIGN_PARAGRAPH.CENTER
description.add_run(
    "Modelling and Evaluation\n"
    "Reporting date: 6 December 2026\n"
    "Project checkpoint: 8 December 2026"
)

doc.add_page_break()


# ==================================================
# 6. EXECUTIVE SUMMARY
# ==================================================

doc.add_heading("1. Executive Summary", level=1)

doc.add_paragraph(
    "Sprint 3 focused on developing and evaluating predictive models "
    "for electric vehicle (EV) sales share across countries. The target "
    "variable is the historical EV sales share for new passenger cars, "
    "measured as a percentage."
)

doc.add_paragraph(
    "The modelling workflow included dataset integration, feature "
    "engineering, chronological data splitting, baseline evaluation, "
    "machine-learning experiments and prediction-error analysis."
)

doc.add_paragraph(
    "Four approaches were evaluated: a persistence baseline, Linear "
    "Regression, Ridge Regression and Random Forest. The persistence "
    "baseline achieved the lowest error on the held-out test data. "
    "Ridge Regression performed best among the three machine-learning "
    "models, but did not outperform the baseline."
)

doc.add_paragraph(
    "These results provide an evidence-based comparison of the tested "
    "approaches. They also show that more complex models do not "
    "necessarily provide better forecasts for the current dataset "
    "and evaluation design."
)


# ==================================================
# 7. SPRINT OBJECTIVES
# ==================================================

doc.add_heading("2. Sprint 3 Objectives and Scope", level=1)

doc.add_paragraph(
    "The purpose of this sprint was to establish a modelling and "
    "evaluation workflow for predicting EV adoption."
)

for item in [
    "Define and validate the target variable.",
    "Prepare explanatory variables and engineered features.",
    "Establish a chronological training, validation and test split.",
    "Create a persistence baseline.",
    "Train and evaluate suitable candidate regression models.",
    "Compare model performance using MAE and RMSE.",
    "Review prediction errors across countries and years.",
]:
    add_bullet(item)


# ==================================================
# 8. DATA AND TARGET
# ==================================================

doc.add_heading("3. Data and Target Variable", level=1)

doc.add_paragraph(
    "The primary EV dataset was obtained from the International Energy "
    "Agency (IEA) Global EV Data Explorer workbook. The target dataset "
    "contains historical EV sales-share observations for 61 countries "
    "and economies, covering the period from 2010 to 2025."
)

doc.add_paragraph(
    "The target is EV sales share for new passenger cars. Values are "
    "already expressed as percentages and were retained in their "
    "original percentage units."
)

doc.add_paragraph(
    "GDP per capita and total population were integrated from World "
    "Bank datasets. Country names were standardised before merging. "
    "The resulting target dataset contains 762 country-year "
    "observations."
)

doc.add_paragraph(
    "One GDP per capita observation was missing for the United Arab "
    "Emirates in 2025. This missing value was retained rather than "
    "replaced with zero or an arbitrary estimate."
)

doc.add_paragraph(
    "Historical charging-point information was also examined. "
    "Coverage was incomplete, with charging data available for "
    "43 of the 61 countries. Because missing charging records could "
    "not safely be interpreted as zero, charging infrastructure was "
    "kept separate from the main modelling features."
)


# ==================================================
# 9. FEATURE ENGINEERING
# ==================================================

doc.add_heading("4. Feature Engineering", level=1)

doc.add_paragraph(
    "The following features were prepared for the modelling "
    "experiments:"
)

for item in [
    "EV sales share in the previous year (lag 1).",
    "Log-transformed GDP per capita.",
    "Log-transformed total population.",
    "Calendar year.",
    "Country identifier, encoded using one-hot encoding.",
]:
    add_bullet(item)

doc.add_paragraph(
    "A lag-1 feature was used to represent the previous year's EV "
    "sales share. Lag values were retained as missing where the "
    "required consecutive historical year was unavailable. "
    "Missing numerical predictor values were handled within the "
    "model preprocessing pipelines using training-data medians."
)


# ==================================================
# 10. CHRONOLOGICAL SPLIT
# ==================================================

doc.add_heading("5. Training, Validation and Test Strategy", level=1)

add_table(
    ["Dataset", "Years", "Observations", "Purpose"],
    [
        ["Training", "2010–2020", "462", "Model fitting"],
        ["Validation", "2021–2022", "119", "Model comparison"],
        ["Test", "2023–2025", "181", "Held-out evaluation"],
    ],
)

doc.add_paragraph(
    "The split was chronological to ensure that earlier years were "
    "used for training and later years for validation and testing. "
    "This avoids randomly mixing future observations into the "
    "training dataset."
)

doc.add_paragraph(
    "The final baseline and machine-learning model comparison used "
    "the same observations where a valid lag-1 value was available: "
    "114 validation observations and 180 test observations. "
    "One test observation and five validation observations were "
    "not eligible for this comparison because a valid previous-year "
    "target value was unavailable."
)


# ==================================================
# 11. MODELS
# ==================================================

doc.add_heading("6. Models Evaluated", level=1)

doc.add_heading("6.1 Persistence Baseline", level=2)

doc.add_paragraph(
    "The persistence baseline predicts that the EV sales share "
    "will remain equal to the previous year's observed EV sales share. "
    "It provides a simple reference against which more complex "
    "models can be compared."
)

doc.add_heading("6.2 Linear Regression", level=2)

doc.add_paragraph(
    "Linear Regression was trained using the engineered numerical "
    "features and one-hot encoded country identifiers. Numerical "
    "features were imputed and scaled within the preprocessing "
    "pipeline."
)

doc.add_heading("6.3 Ridge Regression", level=2)

doc.add_paragraph(
    "Ridge Regression uses the same feature and preprocessing "
    "approach as Linear Regression, with regularisation to reduce "
    "the influence of large coefficients."
)

doc.add_heading("6.4 Random Forest", level=2)

doc.add_paragraph(
    "Random Forest was evaluated as a non-linear ensemble regression "
    "approach. The experiment used 300 trees, maximum depth 8, "
    "minimum split size 5 and minimum leaf size 2."
)


# ==================================================
# 12. EVALUATION METRICS
# ==================================================

doc.add_heading("7. Evaluation Metrics", level=1)

doc.add_paragraph(
    "The models were evaluated using Mean Absolute Error (MAE) "
    "and Root Mean Squared Error (RMSE). Both metrics are expressed "
    "in EV sales-share percentage points."
)

doc.add_paragraph(
    "MAE measures the average absolute difference between predicted "
    "and observed values. RMSE gives greater weight to larger "
    "prediction errors."
)

doc.add_paragraph(
    "Mean error was also examined to identify average prediction "
    "direction. Positive mean error indicates overprediction, "
    "while negative mean error indicates underprediction."
)


# ==================================================
# 13. VALIDATION AND TEST RESULTS
# ==================================================

doc.add_heading("8. Model Evaluation Results", level=1)

doc.add_heading("8.1 Validation Results", level=2)

validation = comparison[
    comparison["dataset"].str.lower() == "validation"
].sort_values("MAE")

validation_rows = []

for _, row in validation.iterrows():
    validation_rows.append([
        row["model"],
        int(row["observations"]),
        f'{row["MAE"]:.4f}',
        f'{row["RMSE"]:.4f}',
        f'{row["Mean_Error"]:+.4f}',
    ])

add_table(
    ["Model", "Observations", "MAE", "RMSE", "Mean Error"],
    validation_rows,
)

doc.add_paragraph(
    "Ridge Regression achieved the lowest validation MAE and RMSE "
    "among the evaluated approaches. Its validation MAE was 2.6307 "
    "and RMSE was 4.8431."
)

doc.add_heading("8.2 Held-Out Test Results", level=2)

test_rows = []

for _, row in final_metrics.sort_values("MAE").iterrows():
    test_rows.append([
        row["model"],
        int(row["observations"]),
        f'{row["MAE"]:.4f}',
        f'{row["RMSE"]:.4f}',
        f'{row["Mean_Error"]:+.4f}',
    ])

add_table(
    ["Model", "Observations", "MAE", "RMSE", "Mean Error"],
    test_rows,
)

doc.add_paragraph(
    f'The persistence baseline achieved the lowest test MAE '
    f'({best_test["MAE"]:.4f}) and RMSE '
    f'({best_test["RMSE"]:.4f}). It was therefore the best '
    f'performing approach on the held-out test observations.'
)

doc.add_paragraph(
    "Ridge Regression was the strongest of the three machine-learning "
    "models on the test data, with an MAE of 5.4189 and an RMSE of "
    "8.8304. However, it did not outperform the persistence baseline."
)


# ==================================================
# 14. TEST RESULT CHARTS
# ==================================================

doc.add_heading("9. Visual Analysis of Test Results", level=1)

doc.add_paragraph(
    "The following figures provide visual comparisons of predictions "
    "and test errors. Actual-versus-predicted plots compare each "
    "model's predictions with observed EV sales shares."
)

add_figure(
    "sprint3_test_mae_comparison.png",
    "Figure 1. Test MAE comparison across the four evaluated approaches."
)

add_figure(
    "sprint3_yearly_test_errors.png",
    "Figure 2. Test MAE by year and model."
)

for model, filename in [
    ("Persistence Baseline", "actual_vs_predicted_persistence_baseline.png"),
    ("Ridge Regression", "actual_vs_predicted_ridge_regression.png"),
    ("Linear Regression", "actual_vs_predicted_linear_regression.png"),
    ("Random Forest", "actual_vs_predicted_random_forest.png"),
]:
    add_figure(
        filename,
        f"Actual versus predicted EV sales share: {model}."
    )


# ==================================================
# 15. ERROR ANALYSIS
# ==================================================

doc.add_heading("10. Prediction Error Analysis", level=1)

doc.add_paragraph(
    "The test results show differences in prediction behaviour "
    "between the models. The persistence baseline had a negative "
    "mean error, indicating average underprediction. The three "
    "machine-learning models had positive mean errors, indicating "
    "average overprediction."
)

doc.add_paragraph(
    "The year-level analysis showed that 2024 was particularly "
    "challenging for the machine-learning models. The persistence "
    "baseline had lower MAE in 2024 than in 2023 or 2025, while "
    "its 2025 error was higher."
)

doc.add_paragraph(
    "Country-level error summaries are based on only three test-year "
    "observations per country. They are useful for identifying "
    "countries with larger errors in this experiment, but should "
    "not be interpreted as stable country rankings."
)

add_figure(
    "country_errors_persistence_baseline.png",
    "Figure 3. Countries with the highest test errors for the persistence baseline."
)

add_figure(
    "country_errors_ridge_regression.png",
    "Figure 4. Countries with the highest test errors for Ridge Regression."
)


# ==================================================
# 16. LIMITATIONS
# ==================================================

doc.add_heading("11. Limitations", level=1)

for item in [
    "Historical EV sales-share coverage differs between countries.",
    "The main modelling dataset contains one missing GDP observation.",
    "Charging infrastructure data are incomplete and were not included in the main model feature set.",
    "One-hot encoding cannot learn country-specific effects for countries not represented in the training data.",
    "Country-level error analysis uses only three test-year observations per country.",
    "The evaluation is a one-year-ahead rolling prediction setup using the actual previous-year EV sales share. It is not a recursive multi-year forecast.",
    "Predictive associations do not establish causal relationships.",
    "The results reflect the available historical data and the specific features and model configurations tested.",
]:
    add_bullet(item)


# ==================================================
# 17. CONCLUSION
# ==================================================

doc.add_heading("12. Conclusion and Sprint Outcome", level=1)

doc.add_paragraph(
    "Sprint 3 established a chronological modelling and evaluation "
    "workflow for predicting EV sales share. The persistence baseline, "
    "Linear Regression, Ridge Regression and Random Forest were "
    "evaluated using consistent validation and test observations."
)

doc.add_paragraph(
    "The persistence baseline achieved the strongest held-out test "
    "performance. Ridge Regression was the best-performing machine-"
    "learning model, but its test errors were higher than those of "
    "the baseline. The experiments demonstrate the importance of "
    "comparing machine-learning models against a simple baseline "
    "rather than assuming that greater model complexity guarantees "
    "better predictive performance."
)

doc.add_paragraph(
    "The sprint produced model comparison results, prediction "
    "visualisations, country-level and year-level error analysis, "
    "and reproducibility documentation. These outputs provide "
    "the modelling results needed to support the next project stage."
)


# ==================================================
# 18. NEXT SPRINT
# ==================================================

doc.add_heading("13. Next Steps", level=1)

doc.add_paragraph(
    "The next project stage is to develop the interactive dashboard "
    "and final project deliverables, following the approved project "
    "plan. The modelling results from Sprint 3 will provide the "
    "evidence and outputs used in the dashboard."
)



# ==================================================
# 19. REPRODUCIBILITY AND SUPPORTING OUTPUTS
# ==================================================

doc.add_heading("14. Reproducibility and Supporting Outputs", level=1)

doc.add_paragraph(
    "The modelling experiments and results are supported by "
    "the processed EV dataset, engineered features, chronological "
    "data split, model predictions, evaluation metrics and "
    "visualisations. The corresponding Python scripts are "
    "maintained in the project's src directory."
)

# ==================================================
# 20. SAVE REPORT
# ==================================================

doc.save(OUTPUT_FILE)

print("\nSPRINT 3 REPORT CREATED SUCCESSFULLY")
print("Output:", OUTPUT_FILE)
print("File exists:", OUTPUT_FILE.exists())
print("File size:", OUTPUT_FILE.stat().st_size, "bytes")
