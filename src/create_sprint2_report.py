
import pandas as pd
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "DATA" / "PROCESSED"
REPORTS_DIR = PROJECT_DIR / "reports"

OUTPUT_FILE = REPORTS_DIR / "Sprint_2_Progress_Report.docx"

# --------------------------------------------------
# 2. LOAD PROJECT DATA
# --------------------------------------------------

data = pd.read_csv(
    PROCESSED_DIR / "ev_sales_gdp_merged.csv"
)

global_trends = pd.read_csv(
    PROCESSED_DIR / "global_ev_trends.csv"
)

# --------------------------------------------------
# 3. CREATE WORD DOCUMENT
# --------------------------------------------------

doc = Document()

# Page layout
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

# Default font
styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10)

# Heading styles
for style_name, size in [
    ("Title", 26),
    ("Heading 1", 17),
    ("Heading 2", 12)
]:
    styles[style_name].font.name = "Aptos"
    styles[style_name].font.size = Pt(size)
    styles[style_name].font.bold = True
    styles[style_name].font.color.rgb = RGBColor(23, 54, 93)

# --------------------------------------------------
# 4. HEADER AND FOOTER
# --------------------------------------------------

header = section.header.paragraphs[0]
header.text = "EV TRANSITION INTELLIGENCE | SPRINT 2"
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT

footer = section.footer.paragraphs[0]
footer.text = "Sprint 2 Progress Report | 2026"
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

# --------------------------------------------------
# 5. HELPER FUNCTIONS
# --------------------------------------------------

def add_paragraph(text):
    doc.add_paragraph(text)


def add_bullet(text):
    doc.add_paragraph(text, style="List Bullet")


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    for i, heading in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = heading
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "17365D")
        cell._tc.get_or_add_tcPr().append(shading)

        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(9)

    # Data rows
    for row in rows:
        cells = table.add_row().cells

        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

            for run in cells[i].paragraphs[0].runs:
                run.font.size = Pt(9)

    doc.add_paragraph()


def add_figure(filename, caption):
    image_path = REPORTS_DIR / filename

    doc.add_paragraph(caption)

    if image_path.exists():
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.add_run().add_picture(
            str(image_path),
            width=Inches(6.0)
        )
    else:
        add_paragraph(
            f"Figure not inserted. Image not found: {filename}"
        )


# --------------------------------------------------
# 6. COVER PAGE
# --------------------------------------------------

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(65)

run = title.add_run("SPRINT 2\nPROGRESS REPORT")
run.bold = True
run.font.size = Pt(28)
run.font.color.rgb = RGBColor(23, 54, 93)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = p.add_run("EV Transition Intelligence")
run.bold = True
run.font.size = Pt(20)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run(
    "Predicting and Explaining the Global Shift "
    "from Fossil-Fuel Transport to Electric Mobility"
).italic = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(40)

p.add_run(
    "Sprint Focus: Data Preparation and Initial Analysis\n"
    "Checkpoint Date: 24 November 2026\n"
    "Report Date: 23 November 2026"
)

doc.add_page_break()

# --------------------------------------------------
# 7. EXECUTIVE SUMMARY
# --------------------------------------------------

doc.add_heading("Executive Summary", level=1)

add_paragraph(
    "Sprint 2 focused on data preparation and initial exploratory "
    "analysis for the EV Transition Intelligence project."
)

add_paragraph(
    "During this sprint, country-level electric vehicle (EV) sales "
    "data from the International Energy Agency (IEA) were integrated "
    "with GDP-per-capita data from the World Bank."
)

add_paragraph(
    "The datasets were cleaned, country names were standardised, "
    "missing values were investigated, and the resulting dataset "
    "was validated. Initial statistical analysis and visualisations "
    "were also completed."
)

add_paragraph(
    "The final merged dataset contains 976 country-year observations, "
    "covering 61 countries/economies from 2010 to 2025."
)

# --------------------------------------------------
# 8. SPRINT OBJECTIVES
# --------------------------------------------------

doc.add_heading("1. Sprint Objectives", level=1)

add_paragraph(
    "According to the project plan, Sprint 2 focuses on "
    "Data Preparation and Initial Analysis."
)

add_bullet("Clean and join selected datasets.")
add_bullet("Standardise country-year identifiers.")
add_bullet("Document missing-data decisions.")
add_bullet("Create initial trend and comparison charts.")

# --------------------------------------------------
# 9. DATA SOURCES
# --------------------------------------------------

doc.add_heading("2. Data Sources", level=1)

add_table(
    ["Data source", "Information used"],
    [
        (
            "International Energy Agency (IEA)",
            "Country-level EV sales, 2010–2025"
        ),
        (
            "World Bank",
            "GDP per capita (current US$), indicator NY.GDP.PCAP.CD"
        )
    ]
)

add_paragraph(
    "The IEA dataset provides annual EV sales information by "
    "country/economy. The World Bank dataset provides annual "
    "GDP-per-capita information."
)

# --------------------------------------------------
# 10. DATA PREPARATION
# --------------------------------------------------

doc.add_heading("3. Data Preparation and Integration", level=1)

doc.add_heading("3.1 IEA EV Sales Dataset", level=2)

add_paragraph(
    "The IEA country-level EV sales data were extracted from the "
    "Excel workbook. The dataset initially contained 61 "
    "country/economy records and annual observations from 2010 "
    "to 2025."
)

add_paragraph(
    "The dataset was transformed from wide format into long format, "
    "producing 976 country-year records with three columns: "
    "country, year and ev_sales."
)

doc.add_heading("3.2 World Bank GDP Dataset", level=2)

add_paragraph(
    "World Bank GDP-per-capita data were downloaded for the period "
    "2010–2025. Aggregate and unclassified rows without country codes "
    "were excluded from the cleaned country-level dataset."
)

add_paragraph(
    "The cleaned GDP dataset contains 4,176 rows and 261 unique "
    "country/economy codes."
)

doc.add_heading("3.3 Country Name Standardisation", level=2)

add_paragraph(
    "Initially, 56 of the 61 IEA country/economy names matched "
    "the World Bank names exactly. Five country names required "
    "standardisation."
)

add_table(
    ["IEA country name", "World Bank country name"],
    [
        ("Czech Republic", "Czechia"),
        ("Korea", "Korea, Rep."),
        ("Russia", "Russian Federation"),
        ("Slovakia", "Slovak Republic"),
        ("USA", "United States")
    ]
)

add_paragraph(
    "After applying these mappings, all 61 IEA country/economy "
    "names matched a corresponding World Bank country name."
)

doc.add_heading("3.4 Dataset Merging", level=2)

add_paragraph(
    "The IEA EV sales and World Bank GDP datasets were merged "
    "using country and year as the joint matching identifiers."
)

add_paragraph(
    "A left join was used to retain all 976 IEA country-year "
    "observations. The resulting dataset contains country, year, "
    "ev_sales and gdp_per_capita."
)

# --------------------------------------------------
# 11. MISSING DATA
# --------------------------------------------------

doc.add_heading("4. Missing-Data Analysis and Decisions", level=1)

add_table(
    ["Dataset / field", "Missing values"],
    [
        ("IEA EV sales", 208),
        ("Cleaned World Bank GDP per capita", 133),
        ("Merged GDP per capita", 1)
    ]
)

add_paragraph(
    "The IEA Definitions and Notes worksheets inspected during "
    "the project did not explain whether missing EV-sales values "
    "should be interpreted as zero."
)

add_paragraph(
    "Therefore, missing EV-sales values were retained as NaN "
    "rather than replaced with zero. The original and processed "
    "IEA country datasets both contained 208 missing values."
)

add_paragraph(
    "The merged dataset contains one missing GDP-per-capita value: "
    "United Arab Emirates, 2025. Its corresponding EV-sales value "
    "is 37,000. This missing GDP value was retained."
)

# --------------------------------------------------
# 12. EXPLORATORY DATA ANALYSIS
# --------------------------------------------------

doc.add_heading("5. Initial Exploratory Data Analysis", level=1)

doc.add_heading("5.1 Descriptive Statistics", level=2)

add_table(
    ["Statistic", "EV sales", "GDP per capita"],
    [
        ("Observations", "768", "975"),
        ("Mean", "102,540.4", "30,766.22"),
        ("Median", "3,420", "21,676.49"),
        ("Minimum", "1", "585.28"),
        ("Maximum", "13,300,000", "147,252.18")
    ]
)

add_paragraph(
    "The mean EV sales value is substantially higher than the "
    "median, indicating that a small number of large markets "
    "contribute very high sales values."
)

doc.add_heading("5.2 Pooled Correlation Analysis", level=2)

add_paragraph(
    "The Pearson correlation between EV sales and GDP per capita "
    "was -0.018, calculated using 767 observations with both "
    "variables available."
)

add_paragraph(
    "This value is close to zero and indicates little linear "
    "association in the pooled country-year observations. "
    "It does not establish that GDP per capita has no influence "
    "on EV adoption."
)

doc.add_heading("5.3 Country-Wise Correlation Analysis", level=2)

add_table(
    ["Result", "Number of countries/economies"],
    [
        ("Positive correlation (> 0.1)", 57),
        ("Negative correlation (< -0.1)", 1),
        ("Near-zero correlation", 3)
    ]
)

add_paragraph(
    "The average country-wise correlation was 0.734. "
    "The strongest positive correlations included Costa Rica "
    "(0.991), Lao PDR (0.989) and the United States (0.976). "
    "Japan had the most negative correlation (-0.724)."
)

add_paragraph(
    "These results are exploratory. Shared time trends and "
    "other factors may influence the observed correlations. "
    "They should not be interpreted as evidence of causation."
)

doc.add_heading("5.4 Global EV Sales Trend", level=2)

add_paragraph(
    "Summed country-level EV sales increased from 6,930 in 2010 "
    "to 20,834,921 in 2025."
)

add_table(
    ["Year", "Summed EV sales", "Annual growth"],
    [
        ("2010", "6,930", "—"),
        ("2015", "522,059", "59.13%"),
        ("2020", "2,974,461", "39.66%"),
        ("2021", "6,501,816", "118.59%"),
        ("2023", "13,669,612", "33.86%"),
        ("2025", "20,834,921", "21.10%")
    ]
)

add_paragraph(
    "The largest annual growth rate in the period was 118.59% "
    "in 2021. Growth remained positive in 2025 at 21.10%."
)

add_paragraph(
    "These figures are calculated by summing the 61 country/economy "
    "records and are not the separate IEA World aggregate."
)

# --------------------------------------------------
# 13. VISUALISATIONS
# --------------------------------------------------

doc.add_heading("6. Data Visualisations", level=1)

add_figure(
    "global_ev_sales_trend.png",
    "Figure 1. Summed country-level EV sales trend from 2010 to 2025."
)

add_figure(
    "top_10_ev_countries_2025.png",
    "Figure 2. Top 10 EV-selling countries in 2025."
)

add_paragraph(
    "China recorded the highest EV sales in the 2025 country "
    "comparison, followed by the USA and Germany."
)

add_figure(
    "ev_sales_vs_gdp.png",
    "Figure 3. EV sales versus GDP per capita, 2010–2025. "
    "Both axes use logarithmic scales."
)

add_paragraph(
    "The scatter plot shows considerable variation in EV sales "
    "among observations with similar GDP-per-capita values. "
    "GDP per capita alone cannot explain differences in EV sales."
)

# --------------------------------------------------
# 14. DATASET VALIDATION
# --------------------------------------------------

doc.add_heading("7. Merged Dataset Validation", level=1)

add_table(
    ["Validation check", "Result"],
    [
        ("Dataset dimensions", str(data.shape)),
        ("Unique countries/economies", data["country"].nunique()),
        ("Year coverage", "2010–2025"),
        (
            "Duplicate country-year records",
            data.duplicated(["country", "year"]).sum()
        ),
        ("Missing EV sales", data["ev_sales"].isna().sum()),
        ("Missing GDP per capita", data["gdp_per_capita"].isna().sum()),
        ("Missing country names", data["country"].isna().sum()),
        ("Missing year values", data["year"].isna().sum()),
        (
            "Negative EV sales",
            (data["ev_sales"] < 0).sum()
        ),
        (
            "Negative GDP values",
            (data["gdp_per_capita"] < 0).sum()
        )
    ]
)

add_paragraph(
    "The merged dataset contains 976 rows and four columns, "
    "with 61 unique countries/economies and no duplicate "
    "country-year records. No negative EV-sales or GDP values "
    "were identified."
)

# --------------------------------------------------
# 15. LIMITATIONS
# --------------------------------------------------

doc.add_heading("8. Limitations and Challenges", level=1)

add_bullet(
    "The current integrated dataset includes EV sales and GDP "
    "per capita only."
)

add_bullet(
    "Population, charging infrastructure, energy mix, oil "
    "dependence and policy data have not yet been integrated."
)

add_bullet(
    "Absolute EV sales are influenced by population and "
    "market size, so additional adoption measures may be needed."
)

add_bullet(
    "Missing EV-sales and GDP values require careful treatment "
    "before machine-learning modelling."
)

add_bullet(
    "Correlation results are descriptive and do not establish "
    "causal relationships."
)

add_bullet(
    "Summed country-level sales may differ from the IEA World "
    "aggregate due to coverage, rounding and aggregation differences."
)

# --------------------------------------------------
# 16. SPRINT OUTCOME
# --------------------------------------------------

doc.add_heading("9. Sprint 2 Outcome", level=1)

add_paragraph(
    "The main Sprint 2 deliverable, a prepared dataset and "
    "initial exploratory analysis, has been substantially achieved."
)

add_paragraph(
    "The selected IEA and World Bank datasets were prepared "
    "and integrated, country names were standardised, missing-data "
    "decisions were documented, and the merged dataset passed "
    "the implemented validation checks."
)

add_paragraph(
    "Initial statistical analysis and three visualisations were "
    "produced. The remaining project factors, including population, "
    "charging infrastructure, energy and oil dependence, will "
    "require additional data integration in subsequent work."
)

# --------------------------------------------------
# 17. CONCLUSION
# --------------------------------------------------

doc.add_heading("10. Conclusion and Next Steps", level=1)

add_paragraph(
    "Sprint 2 established a country-year dataset linking IEA "
    "EV sales with World Bank GDP per capita for 61 countries/"
    "economies over 2010–2025."
)

add_paragraph(
    "The exploratory analysis identified a substantial increase "
    "in summed country-level EV sales over the period and "
    "considerable variation in the relationship between EV sales "
    "and GDP per capita."
)

add_paragraph(
    "The prepared dataset provides a foundation for Sprint 3, "
    "which will focus on defining the target measure, preparing "
    "features, developing candidate machine-learning models "
    "and evaluating model performance."
)

# --------------------------------------------------
# 18. SAVE WORD DOCUMENT
# --------------------------------------------------

doc.save(OUTPUT_FILE)

print("\nSPRINT 2 REPORT CREATED SUCCESSFULLY")
print("------------------------------------")
print("Report location:")
print(OUTPUT_FILE)
print("\nFile size:", OUTPUT_FILE.stat().st_size, "bytes")
print("\nPlease open the Word file and review it.")
