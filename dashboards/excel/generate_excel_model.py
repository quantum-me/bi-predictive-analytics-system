"""
Excel Analytical Model Generator
Creates a professional, multi-tab financial workbook using openpyxl,
featuring formatted tables, KPIs, scenario models, and automated formulas.
"""

import os
import logging
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROCESSED_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data", "processed"
)
REPORTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "reports"
)


def create_excel_model(output_path: str = None) -> str:
    """Generate a high-grade Excel executive model with formatted sheets and formulas."""
    target_path = output_path or os.path.join(REPORTS_DIR, "sales_forecasting_model.xlsx")
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    logger.info(f"Generating professional Excel workbook at {target_path}...")

    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # Styles
    navy_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    dark_gray_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    light_blue_fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
    accent_orange = PatternFill(start_color="F7941D", end_color="F7941D", fill_type="solid")
    zebra_fill = PatternFill(start_color="F2F5F8", end_color="F2F5F8", fill_type="solid")

    font_title = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    font_section = Font(name="Calibri", size=13, bold=True, color="1F497D")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_kpi_label = Font(name="Calibri", size=9, color="595959")
    font_kpi_val = Font(name="Calibri", size=18, bold=True, color="1F497D")
    font_bold = Font(name="Calibri", size=11, bold=True)
    font_regular = Font(name="Calibri", size=11)

    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9")
    )
    double_bottom_border = Border(
        top=Side(style="thin", color="595959"),
        bottom=Side(style="double", color="595959")
    )

    # -------------------------------------------------------------
    # TAB 1: EXECUTIVE DASHBOARD
    # -------------------------------------------------------------
    ws_exec = wb.create_sheet(title="Executive Summary")
    ws_exec.views.sheetView[0].showGridLines = True

    # Title Banner
    ws_exec.merge_cells("A1:G2")
    ws_exec["A1"] = "RETAIL BUSINESS INTELLIGENCE & PREDICTIVE ANALYTICS EXECUTIVE DASHBOARD"
    ws_exec["A1"].font = font_title
    ws_exec["A1"].fill = navy_fill
    ws_exec["A1"].alignment = Alignment(horizontal="center", vertical="center")

    # Load data for summary
    clean_csv = os.path.join(PROCESSED_DIR, "clean_sales.csv")
    clean_df = pd.read_csv(clean_csv)

    total_sales = clean_df["Sales"].sum()
    total_profit = clean_df["Profit"].sum()
    margin_pct = (total_profit / total_sales)
    total_orders = clean_df["OrderID"].nunique()
    total_customers = clean_df["CustomerID"].nunique()

    # KPI Cards (Row 4 to 6)
    kpis = [
        ("TOTAL REVENUE", f"${total_sales:,.2f}", "B4:C5"),
        ("OPERATING PROFIT", f"${total_profit:,.2f}", "D4:E5"),
        ("PROFIT MARGIN", f"{margin_pct*100:.2f}%", "F4:G5")
    ]
    for label, val, rng in kpis:
        top_left = rng.split(":")[0]
        ws_exec.merge_cells(rng)
        cell = ws_exec[top_left]
        cell.value = f"{label}\n{val}"
        cell.font = Font(name="Calibri", size=12, bold=True, color="1F497D")
        cell.fill = light_blue_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Category breakdown table (Row 8)
    ws_exec["A8"] = "PORTFOLIO PERFORMANCE BY CATEGORY"
    ws_exec["A8"].font = font_section

    cat_df = clean_df.groupby("Category").agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum")
    ).reset_index()
    cat_df["Margin"] = cat_df["Profit"] / cat_df["Sales"]

    headers_cat = ["Category", "Total Sales ($)", "Operating Profit ($)", "Units Sold", "Profit Margin (%)"]
    for col_num, h in enumerate(headers_cat, 1):
        c = ws_exec.cell(row=9, column=col_num, value=h)
        c.font = font_header
        c.fill = dark_gray_fill
        c.alignment = Alignment(horizontal="center", vertical="center")

    for r_idx, row in cat_df.iterrows():
        curr_row = 10 + r_idx
        ws_exec.cell(row=curr_row, column=1, value=row["Category"]).font = font_bold
        c_sales = ws_exec.cell(row=curr_row, column=2, value=row["Sales"])
        c_sales.number_format = "$#,##0.00"
        c_profit = ws_exec.cell(row=curr_row, column=3, value=row["Profit"])
        c_profit.number_format = "$#,##0.00"
        c_qty = ws_exec.cell(row=curr_row, column=4, value=int(row["Quantity"]))
        c_qty.number_format = "#,##0"
        c_margin = ws_exec.cell(row=curr_row, column=5, value=row["Margin"])
        c_margin.number_format = "0.00%"

        for col_num in range(1, 6):
            cell = ws_exec.cell(row=curr_row, column=col_num)
            cell.border = thin_border
            if r_idx % 2 == 1:
                cell.fill = zebra_fill

    # Total row with Excel Formulas
    tot_row = 10 + len(cat_df)
    ws_exec.cell(row=tot_row, column=1, value="Total Portfolio").font = font_bold
    ws_exec.cell(row=tot_row, column=2, value=f"=SUM(B10:B{tot_row-1})").number_format = "$#,##0.00"
    ws_exec.cell(row=tot_row, column=3, value=f"=SUM(C10:C{tot_row-1})").number_format = "$#,##0.00"
    ws_exec.cell(row=tot_row, column=4, value=f"=SUM(D10:D{tot_row-1})").number_format = "#,##0"
    ws_exec.cell(row=tot_row, column=5, value=f"=C{tot_row}/B{tot_row}").number_format = "0.00%"
    for col_num in range(1, 6):
        c = ws_exec.cell(row=tot_row, column=col_num)
        c.font = font_bold
        c.border = double_bottom_border

    # -------------------------------------------------------------
    # TAB 2: HISTORICAL MONTHLY SALES
    # -------------------------------------------------------------
    ws_hist = wb.create_sheet(title="Historical Monthly Data")
    ws_hist.views.sheetView[0].showGridLines = True

    monthly_summary = clean_df.groupby("OrderYearMonth").agg(
        TotalSales=("Sales", "sum"),
        TotalProfit=("Profit", "sum"),
        Units=("Quantity", "sum"),
        Orders=("OrderID", "nunique"),
        AvgDiscount=("Discount", "mean")
    ).reset_index()

    headers_hist = ["Year-Month", "Gross Sales ($)", "Operating Profit ($)", "Units Sold", "Unique Orders", "Avg Discount", "Profit Margin"]
    for col_num, h in enumerate(headers_hist, 1):
        c = ws_hist.cell(row=1, column=col_num, value=h)
        c.font = font_header
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center")

    for r_idx, row in monthly_summary.iterrows():
        curr_row = 2 + r_idx
        ws_hist.cell(row=curr_row, column=1, value=row["OrderYearMonth"]).alignment = Alignment(horizontal="center")
        c2 = ws_hist.cell(row=curr_row, column=2, value=row["TotalSales"])
        c2.number_format = "$#,##0.00"
        c3 = ws_hist.cell(row=curr_row, column=3, value=row["TotalProfit"])
        c3.number_format = "$#,##0.00"
        c4 = ws_hist.cell(row=curr_row, column=4, value=int(row["Units"]))
        c4.number_format = "#,##0"
        c5 = ws_hist.cell(row=curr_row, column=5, value=int(row["Orders"]))
        c5.number_format = "#,##0"
        c6 = ws_hist.cell(row=curr_row, column=6, value=row["AvgDiscount"])
        c6.number_format = "0.00%"
        c7 = ws_hist.cell(row=curr_row, column=7, value=f"=C{curr_row}/B{curr_row}")
        c7.number_format = "0.00%"

        for col_num in range(1, 8):
            cell = ws_hist.cell(row=curr_row, column=col_num)
            cell.border = thin_border
            if r_idx % 2 == 1:
                cell.fill = zebra_fill

    # -------------------------------------------------------------
    # TAB 3: 12-MONTH FORECAST & SCENARIO PLANNING
    # -------------------------------------------------------------
    ws_fc = wb.create_sheet(title="12M Forecast Scenarios")
    ws_fc.views.sheetView[0].showGridLines = True

    fc_csv = os.path.join(PROCESSED_DIR, "sales_forecasts.csv")
    fc_df = pd.read_csv(fc_csv)
    all_cat_fc = fc_df[fc_df["Category"] == "All Categories"].copy()

    # Pivot by YearMonth and Scenario
    fc_pivot = all_cat_fc.pivot(index="YearMonth", columns="Scenario", values="PredictedSales").reset_index()
    # Ensure expected columns
    for scn in ["Expected", "Best Case", "Worst Case"]:
        if scn not in fc_pivot.columns:
            fc_pivot[scn] = 0.0

    headers_fc = ["Forecast Month", "Expected Forecast ($)", "Best Case (+15%) ($)", "Worst Case (-15%) ($)", "Scenario Spread ($)", "Upside vs Expected (%)"]
    for col_num, h in enumerate(headers_fc, 1):
        c = ws_fc.cell(row=1, column=col_num, value=h)
        c.font = font_header
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center")

    for r_idx, row in fc_pivot.iterrows():
        curr_row = 2 + r_idx
        ws_fc.cell(row=curr_row, column=1, value=row["YearMonth"]).alignment = Alignment(horizontal="center")
        c2 = ws_fc.cell(row=curr_row, column=2, value=row["Expected"])
        c2.number_format = "$#,##0.00"
        c3 = ws_fc.cell(row=curr_row, column=3, value=row["Best Case"])
        c3.number_format = "$#,##0.00"
        c4 = ws_fc.cell(row=curr_row, column=4, value=row["Worst Case"])
        c4.number_format = "$#,##0.00"
        # Spread formula = Best Case - Worst Case
        c5 = ws_fc.cell(row=curr_row, column=5, value=f"=C{curr_row}-D{curr_row}")
        c5.number_format = "$#,##0.00"
        # Upside % formula = (Best Case - Expected) / Expected
        c6 = ws_fc.cell(row=curr_row, column=6, value=f"=(C{curr_row}-B{curr_row})/B{curr_row}")
        c6.number_format = "0.00%"

        for col_num in range(1, 7):
            cell = ws_fc.cell(row=curr_row, column=col_num)
            cell.border = thin_border
            if r_idx % 2 == 1:
                cell.fill = zebra_fill

    # Total Row for Forecast
    tot_fc_row = 2 + len(fc_pivot)
    ws_fc.cell(row=tot_fc_row, column=1, value="Annual Guidance Total").font = font_bold
    ws_fc.cell(row=tot_fc_row, column=2, value=f"=SUM(B2:B{tot_fc_row-1})").number_format = "$#,##0.00"
    ws_fc.cell(row=tot_fc_row, column=3, value=f"=SUM(C2:C{tot_fc_row-1})").number_format = "$#,##0.00"
    ws_fc.cell(row=tot_fc_row, column=4, value=f"=SUM(D2:D{tot_fc_row-1})").number_format = "$#,##0.00"
    ws_fc.cell(row=tot_fc_row, column=5, value=f"=C{tot_fc_row}-D{tot_fc_row}").number_format = "$#,##0.00"
    ws_fc.cell(row=tot_fc_row, column=6, value=f"=(C{tot_fc_row}-B{tot_fc_row})/B{tot_fc_row}").number_format = "0.00%"
    for col_num in range(1, 7):
        c = ws_fc.cell(row=tot_fc_row, column=col_num)
        c.font = font_bold
        c.border = double_bottom_border

    # -------------------------------------------------------------
    # TAB 4: ML MODEL LEADERBOARD
    # -------------------------------------------------------------
    ws_ml = wb.create_sheet(title="ML Model Leaderboard")
    ws_ml.views.sheetView[0].showGridLines = True

    metrics_csv = os.path.join(PROCESSED_DIR, "model_metrics.csv")
    metrics_df = pd.read_csv(metrics_csv)

    headers_ml = ["Model Name", "Cross-Val MAE ($)", "Cross-Val RMSE ($)", "Cross-Val R² Score", "Cross-Val MAPE (%)", "Selection Status"]
    for col_num, h in enumerate(headers_ml, 1):
        c = ws_ml.cell(row=1, column=col_num, value=h)
        c.font = font_header
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center")

    for r_idx, row in metrics_df.iterrows():
        curr_row = 2 + r_idx
        ws_ml.cell(row=curr_row, column=1, value=row["Model"]).font = font_bold
        c2 = ws_ml.cell(row=curr_row, column=2, value=row["CV_MAE_Mean"])
        c2.number_format = "$#,##0.00"
        c3 = ws_ml.cell(row=curr_row, column=3, value=row["CV_RMSE_Mean"])
        c3.number_format = "$#,##0.00"
        c4 = ws_ml.cell(row=curr_row, column=4, value=row["CV_R2_Mean"])
        c4.number_format = "0.000"
        c5 = ws_ml.cell(row=curr_row, column=5, value=row["CV_MAPE_Mean (%)"] / 100)
        c5.number_format = "0.00%"
        status_cell = ws_ml.cell(row=curr_row, column=6, value="Champion Model" if r_idx == 0 else "Benchmark")
        if r_idx == 0:
            status_cell.font = Font(name="Calibri", bold=True, color="006100")
            status_cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

        for col_num in range(1, 7):
            cell = ws_ml.cell(row=curr_row, column=col_num)
            cell.border = thin_border

    # Adjust column widths dynamically across all sheets
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = max(max_len + 4, 14)

    wb.save(target_path)
    logger.info(f"Excel workbook successfully written to {target_path}")
    return target_path


if __name__ == "__main__":
    create_excel_model()
