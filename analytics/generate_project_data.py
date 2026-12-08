# -*- coding: utf-8 -*-
"""
Генератор аналитических данных для Power BI и Excel по проекту «Seifullin Campus».
Создаёт:
  1) /analytics/csv/*.csv (UTF-8-SIG для корректного импорта кириллицы в Power BI и Excel)
  2) /analytics/Seifullin_Campus_PowerBI_Data.xlsx (форматированная книга с 7 листами)
"""

from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from project_source_of_truth import (
    BUDGET_ITEMS,
    BURNDOWN_WEEKLY,
    KPI_METRICS,
    MONTHS,
    PROJECT_META,
    RISKS_REGISTER,
    SPRINTS_BACKLOG,
    WBS_TASKS,
)


BASE_DIR = Path(__file__).resolve().parent
CSV_DIR = BASE_DIR / "csv"
XLSX_PATH = BASE_DIR / "Seifullin_Campus_PowerBI_Data.xlsx"


def build_wbs_df() -> pd.DataFrame:
    df = pd.DataFrame(WBS_TASKS)
    start_p = pd.to_datetime(df["Start_Plan"])
    end_p = pd.to_datetime(df["End_Plan"])
    start_f = pd.to_datetime(df["Start_Fact"])
    end_f = pd.to_datetime(df["End_Fact"])
    df["Duration_Plan_Days"] = (end_p - start_p).dt.days + 1
    df["Duration_Fact_Days"] = (end_f - start_f).dt.days + 1
    df["Schedule_Variance_Days"] = (end_p - end_f).dt.days
    return df


def build_sprints_df() -> pd.DataFrame:
    return pd.DataFrame(SPRINTS_BACKLOG)


def build_burndown_df() -> pd.DataFrame:
    return pd.DataFrame(BURNDOWN_WEEKLY)


def build_budget_df() -> pd.DataFrame:
    rows = []
    for item in BUDGET_ITEMS:
        for idx, (month_key, month_label) in enumerate(MONTHS):
            pv = item["PV_Monthly"][idx]
            ac = item["AC_Monthly"][idx]
            ev = item["EV_Monthly"][idx]
            rows.append(
                {
                    "Cost_ID": item["Cost_ID"],
                    "Category": item["Category"],
                    "Item_Name": item["Item_Name"],
                    "Role_Or_Vendor": item["Role_Or_Vendor"],
                    "Month_Key": month_key,
                    "Month_Label": month_label,
                    "Month_Num": idx + 1,
                    "PV_Plan_KZT": pv,
                    "EV_Earned_KZT": ev,
                    "AC_Fact_KZT": ac,
                    "Variance_KZT": pv - ac,
                }
            )
    return pd.DataFrame(rows)


def build_risks_df() -> pd.DataFrame:
    df = pd.DataFrame(RISKS_REGISTER)
    assert (df["Probability"] * df["Impact"] == df["Score"]).all(), "Risk score mismatch!"
    return df


def build_kpi_df() -> pd.DataFrame:
    return pd.DataFrame(KPI_METRICS)


def validate_single_source_of_truth(
    wbs_df: pd.DataFrame,
    sprints_df: pd.DataFrame,
    burndown_df: pd.DataFrame,
    budget_df: pd.DataFrame,
    risks_df: pd.DataFrame,
) -> None:
    assert len(wbs_df) == 15, f"Expected 15 WBS tasks, got {len(wbs_df)}"
    assert len(sprints_df) == 12, f"Expected 12 user stories, got {len(sprints_df)}"
    assert int(sprints_df["SP_Plan"].sum()) == 110, "SP_Plan sum must equal 110"
    assert int(sprints_df["SP_Fact"].sum()) == 110, "SP_Fact sum must equal 110"

    sp_1_2 = int(sprints_df[sprints_df["Sprint"].isin([1, 2])]["SP_Plan"].sum())
    sp_3_4 = int(sprints_df[sprints_df["Sprint"].isin([3, 4])]["SP_Plan"].sum())
    sp_5_6 = int(sprints_df[sprints_df["Sprint"].isin([5, 6])]["SP_Plan"].sum())
    assert sp_1_2 == 34, f"Sprint 1-2 must be 34 SP, got {sp_1_2}"
    assert sp_3_4 == 39, f"Sprint 3-4 must be 39 SP, got {sp_3_4}"
    assert sp_5_6 == 37, f"Sprint 5-6 must be 37 SP, got {sp_5_6}"

    assert int(burndown_df.iloc[0]["Plan_Remaining_SP"]) == 110
    assert int(burndown_df.iloc[-1]["Fact_Remaining_SP"]) == 0

    total_pv = int(budget_df["PV_Plan_KZT"].sum())
    payroll_pv = int(budget_df[budget_df["Category"] == "ФОТ команды"]["PV_Plan_KZT"].sum())
    infra_pv = int(budget_df[budget_df["Category"] == "Инфраструктура и лицензии"]["PV_Plan_KZT"].sum())
    reserve_pv = int(budget_df[budget_df["Category"] == "Резерв на риски (10%)"]["PV_Plan_KZT"].sum())

    assert payroll_pv == PROJECT_META["payroll_budget_kzt"], f"Payroll PV {payroll_pv} != 10 425 000"
    assert infra_pv == PROJECT_META["infra_budget_kzt"], f"Infra PV {infra_pv} != 575 000"
    assert payroll_pv + infra_pv == PROJECT_META["baseline_budget_kzt"], "Baseline must be 11 000 000"
    assert reserve_pv == PROJECT_META["risk_reserve_kzt"], f"Reserve PV {reserve_pv} != 1 100 000"
    assert total_pv == PROJECT_META["total_budget_kzt"], f"Total PV {total_pv} != 12 100 000"

    assert len(risks_df) == 8, f"Expected 8 risks, got {len(risks_df)}"


def style_workbook(xlsx_path: Path) -> None:
    wb = load_workbook(xlsx_path)

    header_fill = PatternFill(start_color="0F2D52", end_color="0F2D52", fill_type="solid")
    zebra_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    summary_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")

    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")

    thin_side = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        ws.views.sheetView[0].showGridLines = True
        ws.freeze_panes = "A2"

        max_row = ws.max_row
        max_col = ws.max_column

        # Заголовки
        for col_idx in range(1, max_col + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
        ws.row_dimensions[1].height = 28

        # Данные
        for row_idx in range(2, max_row + 1):
            ws.row_dimensions[row_idx].height = 20
            is_zebra = row_idx % 2 == 1
            for col_idx in range(1, max_col + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = body_font
                cell.border = border
                if is_zebra:
                    cell.fill = zebra_fill

                header_text = str(ws.cell(row=1, column=col_idx).value or "")
                if "KZT" in header_text:
                    cell.number_format = '#,##0" ₸"'
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                elif any(k in header_text for k in ["SP", "Score", "Probability", "Impact", "Percent", "Days", "Num", "Sprint", "Value", "Pct"]):
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

        # Автоширина столбцов
        for col_idx in range(1, max_col + 1):
            col_letter = get_column_letter(col_idx)
            max_len = 0
            for row_idx in range(1, max_row + 1):
                val = str(ws.cell(row=row_idx, column=col_idx).value or "")
                max_len = max(max_len, len(val))
            ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 48)

    # Добавить сводный лист Summary_KPI первым
    if "Summary_KPI" in wb.sheetnames:
        del wb["Summary_KPI"]
    ws_sum = wb.create_sheet("Summary_KPI", 0)
    ws_sum.views.sheetView[0].showGridLines = True

    ws_sum["A1"] = "Паспорт и ключевые показатели проекта «Seifullin Campus»"
    ws_sum["A1"].font = Font(name="Calibri", size=14, bold=True, color="0F2D52")
    ws_sum.merge_cells("A1:C1")
    ws_sum.row_dimensions[1].height = 28

    headers = ["Показатель", "Значение", "Примечание"]
    for c_idx, title in enumerate(headers, 1):
        cell = ws_sum.cell(row=3, column=c_idx, value=title)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    ws_sum.row_dimensions[3].height = 24

    summary_rows = [
        ("Продукт и заказчик", "Seifullin Campus — НАО «КазАТИУ им. С. Сейфуллина» (г. Астана)", "Единый источник правды"),
        ("Период проекта", "12.01.2026 – 28.06.2026 (24 недели, 6 спринтов)", "Гибридная методология (PMBOK + Scrum)"),
        ("Количество пакетов работ WBS", "=COUNTA(WBS_Tasks!A2:A16)", "5 фаз, 15 пакетов работ, вехи M1–M6"),
        ("Количество User Stories", "=COUNTA(Sprints_Backlog!A2:A13)", "US-01..US-12"),
        ("План / Факт Story Points", "=SUM(Sprints_Backlog!G2:G13)", "Итого 110 SP (34 + 39 + 37)"),
        ("Бюджет базовый (План PV)", "=SUMIFS(Budget_Plan_Fact!H2:H73, Budget_Plan_Fact!B2:B73, \"<>Резерв на риски (10%)\")", "ФОТ 10 425 000 ₸ + Инфра 575 000 ₸"),
        ("Резерв на риски (10%)", "=SUMIFS(Budget_Plan_Fact!H2:H73, Budget_Plan_Fact!B2:B73, \"Резерв на риски (10%)\")", "10% от базового бюджета"),
        ("Итого бюджет проекта (BAC)", "=SUM(Budget_Plan_Fact!H2:H73)", "12 100 000 ₸"),
        ("Фактические затраты (AC)", "=SUM(Budget_Plan_Fact!J2:J73)", "Экономия за счёт неполного расхода резерва"),
        ("Освоенный объём (EV)", "=SUM(Budget_Plan_Fact!I2:I73)", "На основании принятых пакетов WBS"),
        ("Индекс стоимости (CPI = EV / AC)", "=B13/B12", ">= 1.00 означает экономию бюджета"),
        ("Индекс сроков (SPI = EV / PV базовый)", "=B13/B9", "Все вехи M1–M6 сданы в срок"),
        ("Количество рисков в реестре", "=COUNTA(Risks_Register!A2:A9)", "R-01..R-08 (шкала 1–5)"),
    ]

    for idx, (label, val, note) in enumerate(summary_rows, start=4):
        c1 = ws_sum.cell(row=idx, column=1, value=label)
        c2 = ws_sum.cell(row=idx, column=2, value=val)
        c3 = ws_sum.cell(row=idx, column=3, value=note)
        for c in (c1, c2, c3):
            c.font = bold_font if idx in (9, 11, 14, 15) else body_font
            c.border = border
            if idx % 2 == 0:
                c.fill = summary_fill
        c1.alignment = Alignment(horizontal="left", vertical="center")
        c2.alignment = Alignment(horizontal="right" if isinstance(val, str) and val.startswith("=") else "left", vertical="center")
        c3.alignment = Alignment(horizontal="left", vertical="center")
        if idx in (9, 10, 11, 12, 13):
            c2.number_format = '#,##0" ₸"'
        elif idx in (14, 15):
            c2.number_format = "0.00"
        ws_sum.row_dimensions[idx].height = 22

    ws_sum.column_dimensions["A"].width = 40
    ws_sum.column_dimensions["B"].width = 52
    ws_sum.column_dimensions["C"].width = 44

    wb.save(xlsx_path)


def main() -> None:
    CSV_DIR.mkdir(parents=True, exist_ok=True)

    wbs_df = build_wbs_df()
    sprints_df = build_sprints_df()
    burndown_df = build_burndown_df()
    budget_df = build_budget_df()
    risks_df = build_risks_df()
    kpi_df = build_kpi_df()

    validate_single_source_of_truth(wbs_df, sprints_df, burndown_df, budget_df, risks_df)

    datasets = {
        "WBS_Tasks": wbs_df,
        "Sprints_Backlog": sprints_df,
        "Burndown_Weekly": burndown_df,
        "Budget_Plan_Fact": budget_df,
        "Risks_Register": risks_df,
        "KPI_Metrics": kpi_df,
    }

    for name, df in datasets.items():
        csv_path = CSV_DIR / f"{name}.csv"
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"[CSV] Saved {csv_path} ({len(df)} rows)")

    with pd.ExcelWriter(XLSX_PATH, engine="openpyxl") as writer:
        for name, df in datasets.items():
            df.to_excel(writer, sheet_name=name, index=False)

    style_workbook(XLSX_PATH)
    print(f"[XLSX] Saved {XLSX_PATH}")
    print("[OK] All single-source-of-truth assertions passed (110 SP, 12 100 000 KZT, 15 WBS, 8 Risks).")


if __name__ == "__main__":
    main()
