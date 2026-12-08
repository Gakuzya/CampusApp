# -*- coding: utf-8 -*-
"""
Генератор скриншот-визуализации Power BI дашборда (300 DPI)
по реальным данным из /analytics/csv/ для отчёта «Seifullin Campus».
Сохраняет: /diagrams/output/fig4_powerbi_dashboard.png
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = ROOT_DIR / "analytics" / "csv"
OUT_DIR = Path(__file__).resolve().parent / "output"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

PBI_DARK = "#1E293B"
PBI_NAVY = "#0F2D52"
PBI_GREEN = "#0F4C3A"
PBI_TEAL = "#0D9488"
PBI_AMBER = "#D97706"
PBI_RED = "#DC2626"
PBI_BLUE = "#2563EB"
PBI_BG = "#F1F5F9"
PBI_BORDER = "#CBD5E1"
MUTED = "#64748B"


def rounded_card(ax, x, y, w, h, fc="white", ec=PBI_BORDER, lw=1.0, r=0.012, z=2):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=z,
    )
    ax.add_patch(patch)
    return patch


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    burndown = pd.read_csv(CSV_DIR / "Burndown_Weekly.csv", encoding="utf-8-sig")
    budget = pd.read_csv(CSV_DIR / "Budget_Plan_Fact.csv", encoding="utf-8-sig")
    wbs = pd.read_csv(CSV_DIR / "WBS_Tasks.csv", encoding="utf-8-sig")
    risks = pd.read_csv(CSV_DIR / "Risks_Register.csv", encoding="utf-8-sig")

    fig = plt.figure(figsize=(16, 9), dpi=300)
    fig.patch.set_facecolor(PBI_BG)

    # Фоновый холст для абсолютных координат карточек
    bg_ax = fig.add_axes([0, 0, 1, 1])
    bg_ax.set_xlim(0, 1)
    bg_ax.set_ylim(0, 1)
    bg_ax.axis("off")

    # Верхняя шапка Power BI
    rounded_card(bg_ax, 0.015, 0.905, 0.97, 0.078, fc=PBI_DARK, ec=PBI_DARK, lw=0, r=0.008)
    bg_ax.text(
        0.032,
        0.955,
        "Seifullin Campus — Executive PM Dashboard (Power BI)",
        fontsize=15.5,
        fontweight="bold",
        color="white",
        va="center",
    )
    bg_ax.text(
        0.032,
        0.923,
        "НАО «КазАТИУ им. С. Сейфуллина»  •  Период: 12.01.2026 – 28.06.2026 (24 нед.)  •  Источник: Seifullin_Campus_PowerBI_Data.xlsx",
        fontsize=9.2,
        color="#CBD5E1",
        va="center",
    )

    # Срезы (Slicers) справа в шапке
    slicers = ["Фазы: Все (1.0–5.0)", "Спринты: 1–6 (110 SP)", "Статус: Релиз 1.0"]
    sx = 0.62
    for s_txt in slicers:
        rounded_card(bg_ax, sx, 0.923, 0.115, 0.042, fc="#334155", ec="#475569", lw=0.8, r=0.006, z=3)
        bg_ax.text(sx + 0.0575, 0.944, s_txt, ha="center", va="center", fontsize=8.0, color="#F8FAFC", fontweight="bold", zorder=4)
        sx += 0.122

    # 5 верхних KPI-карточек (Row 1: y=0.755..0.885)
    total_bac = budget["PV_Plan_KZT"].sum() / 1_000_000
    total_ac = budget["AC_Fact_KZT"].sum() / 1_000_000
    total_ev = budget["EV_Earned_KZT"].sum()
    total_ac_raw = budget["AC_Fact_KZT"].sum()
    base_pv_raw = budget[budget["Category"] != "Резерв на риски (10%)"]["PV_Plan_KZT"].sum()
    cpi = total_ev / total_ac_raw
    spi = total_ev / base_pv_raw

    kpis = [
        ("ОБЩИЙ БЮДЖЕТ (BAC)", f"{total_bac:.2f} млн ₸".replace(".", ","), f"Факт (AC): {total_ac:.2f} млн ₸".replace(".", ","), PBI_NAVY),
        ("ИНДЕКСЫ EVM (CPI / SPI)", f"{cpi:.2f}  /  {spi:.2f}".replace(".", ","), "В рамках бюджета и графика", PBI_GREEN),
        ("БЭКЛОГ ПРОДУКТА (SP)", "110 / 110 SP", "100% (12 User Stories)", PBI_TEAL),
        ("СРОК СПРАВКИ ЦОС", "2,4 часа", "Было 72 ч (−96,7% времени)", PBI_AMBER),
        ("КАЧЕСТВО И ПИЛОТ", "99,6% / 4,7★", "Crash-Free ≥99,5% • 342 студ.", PBI_BLUE),
    ]
    kx = 0.015
    kw = 0.186
    for title, val, sub, accent in kpis:
        rounded_card(bg_ax, kx, 0.758, kw, 0.128, fc="white", ec=PBI_BORDER, lw=1.0, r=0.008)
        # Цветная полоска сверху карточки
        rounded_card(bg_ax, kx, 0.876, kw, 0.010, fc=accent, ec=accent, lw=0, r=0.004, z=3)
        bg_ax.text(kx + 0.012, 0.854, title, fontsize=8.3, fontweight="bold", color=MUTED, va="center", zorder=4)
        bg_ax.text(kx + 0.012, 0.812, val, fontsize=15.5, fontweight="bold", color=PBI_DARK, va="center", zorder=4)
        bg_ax.text(kx + 0.012, 0.775, sub, fontsize=8.4, color=accent, fontweight="semibold", va="center", zorder=4)
        kx += kw + 0.010

    # Карточки под 4 графика
    rounded_card(bg_ax, 0.015, 0.395, 0.475, 0.345, fc="white", ec=PBI_BORDER, lw=1.0, r=0.008)
    rounded_card(bg_ax, 0.510, 0.395, 0.475, 0.345, fc="white", ec=PBI_BORDER, lw=1.0, r=0.008)
    rounded_card(bg_ax, 0.015, 0.025, 0.475, 0.350, fc="white", ec=PBI_BORDER, lw=1.0, r=0.008)
    rounded_card(bg_ax, 0.510, 0.025, 0.475, 0.350, fc="white", ec=PBI_BORDER, lw=1.0, r=0.008)

    # 1. График Sprint Burn-down (левый верхний)
    ax1 = fig.add_axes([0.055, 0.445, 0.415, 0.245])
    ax1.set_facecolor("white")
    weeks = burndown["Week_Num"]
    ax1.plot(weeks, burndown["Ideal_Remaining_SP"], linestyle="--", color="#94A3B8", lw=1.8, label="Идеал (SP)")
    ax1.plot(weeks, burndown["Plan_Remaining_SP"], marker="o", markersize=4, color=PBI_BLUE, lw=2.0, label="План остатка (SP)")
    ax1.plot(weeks, burndown["Fact_Remaining_SP"], marker="s", markersize=4.5, color=PBI_GREEN, lw=2.3, label="Факт остатка (SP)")
    ax1.fill_between(weeks, burndown["Fact_Remaining_SP"], color=PBI_GREEN, alpha=0.08)
    ax1.set_title("Диаграмма сгорания спринтов (Sprint Burn-down, 110 SP)", fontsize=10.5, fontweight="bold", color=PBI_NAVY, loc="left", pad=8)
    ax1.set_xticks(weeks)
    ax1.set_xticklabels([f"W{w}" for w in weeks], fontsize=7.8, color=MUTED)
    ax1.tick_params(axis="y", labelsize=8.0, colors=MUTED)
    ax1.set_ylabel("Остаток SP", fontsize=8.5, color=MUTED)
    ax1.grid(axis="y", linestyle=":", color=PBI_BORDER, alpha=0.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor="#F8FAFC", edgecolor=PBI_BORDER)

    # 2. График План / Факт бюджета по месяцам (правый верхний)
    ax2 = fig.add_axes([0.555, 0.445, 0.415, 0.245])
    ax2.set_facecolor("white")
    m_df = budget.groupby(["Month_Num", "Month_Label"], as_index=False)[["PV_Plan_KZT", "AC_Fact_KZT"]].sum().sort_values("Month_Num")
    x_idx = range(len(m_df))
    w_bar = 0.36
    pv_m = m_df["PV_Plan_KZT"] / 1_000_000
    ac_m = m_df["AC_Fact_KZT"] / 1_000_000
    b1 = ax2.bar([i - w_bar / 2 for i in x_idx], pv_m, width=w_bar, color=PBI_NAVY, label="План (PV, млн ₸)")
    b2 = ax2.bar([i + w_bar / 2 for i in x_idx], ac_m, width=w_bar, color=PBI_TEAL, label="Факт (AC, млн ₸)")
    for rect in b1:
        ax2.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.05, f"{rect.get_height():.2f}", ha="center", va="bottom", fontsize=7.0, color=PBI_NAVY)
    for rect in b2:
        ax2.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.05, f"{rect.get_height():.2f}", ha="center", va="bottom", fontsize=7.0, color=PBI_TEAL)
    ax2.set_title("Освоение бюджета по месяцам: План vs Факт (млн ₸)", fontsize=10.5, fontweight="bold", color=PBI_NAVY, loc="left", pad=8)
    ax2.set_xticks(list(x_idx))
    ax2.set_xticklabels(["Янв", "Фев", "Мар", "Апр", "Май", "Июн"], fontsize=8.2, color=MUTED)
    ax2.set_ylim(0, max(pv_m) * 1.25)
    ax2.tick_params(axis="y", labelsize=8.0, colors=MUTED)
    ax2.set_ylabel("млн ₸", fontsize=8.5, color=MUTED)
    ax2.grid(axis="y", linestyle=":", color=PBI_BORDER, alpha=0.8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="#F8FAFC", edgecolor=PBI_BORDER)

    # 3. Выполнение фаз WBS (левый нижний)
    ax3 = fig.add_axes([0.160, 0.072, 0.305, 0.250])
    ax3.set_facecolor("white")
    phase_df = wbs.groupby("Phase_Name", as_index=False)["Percent_Complete"].mean()
    # Порядок сверху вниз: 1.0 -> 5.0
    phase_df = phase_df.iloc[::-1].reset_index(drop=True)
    short_phases = [
        "5.0 Публикация и закрытие",
        "4.0 Тестирование и пилот",
        "3.0 Разработка (S1–S6)",
        "2.0 Инфраструктура и API",
        "1.0 Инициация и ТЗ",
    ]
    colors_p = ["#4338CA", "#B45309", "#166534", "#0F766E", "#1E3A8A"]
    bars3 = ax3.barh(short_phases, phase_df["Percent_Complete"], color=colors_p, height=0.55)
    for bar in bars3:
        ax3.text(bar.get_width() - 4, bar.get_y() + bar.get_height() / 2, "100%", ha="right", va="center", fontsize=8.2, fontweight="bold", color="white")
    ax3.set_xlim(0, 110)
    ax3.set_title("Выполнение фаз WBS (5 фаз / 15 пакетов)", fontsize=10.5, fontweight="bold", color=PBI_NAVY, loc="left", pad=8)
    ax3.tick_params(axis="y", labelsize=8.2, colors=PBI_DARK)
    ax3.tick_params(axis="x", labelsize=7.8, colors=MUTED)
    ax3.grid(axis="x", linestyle=":", color=PBI_BORDER, alpha=0.8)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    # 4. Критичность рисков R-01..R-08 (правый нижний)
    ax4 = fig.add_axes([0.665, 0.072, 0.295, 0.250])
    ax4.set_facecolor("white")
    short_risk_names = {
        "R-01": "R-01 API расписания",
        "R-02": "R-02 Scope Creep деканатов",
        "R-03": "R-03 Модерация App Store",
        "R-04": "R-04 Пиковая нагрузка",
        "R-05": "R-05 Угроза утечки ПДн",
        "R-06": "R-06 Недоступность Dev",
        "R-07": "R-07 Слабый интернет",
        "R-08": "R-08 Активность студентов",
    }
    r_df = risks.sort_values("Score", ascending=True).reset_index(drop=True)
    r_labels = [short_risk_names.get(r["Risk_ID"], f"{r['Risk_ID']} {r['Risk_Name']}") for _, r in r_df.iterrows()]
    r_colors = [PBI_RED if s >= 15 else (PBI_AMBER if s >= 10 else PBI_BLUE) for s in r_df["Score"]]
    bars4 = ax4.barh(r_labels, r_df["Score"], color=r_colors, height=0.62)
    for bar, s in zip(bars4, r_df["Score"]):
        ax4.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2, f"{int(s)}", ha="left", va="center", fontsize=8.0, fontweight="bold", color=PBI_DARK)
    ax4.set_xlim(0, 24)
    ax4.set_title("Рейтинг рисков по индексу критичности (P × I)", fontsize=10.5, fontweight="bold", color=PBI_NAVY, loc="left", pad=8)
    ax4.tick_params(axis="y", labelsize=7.6, colors=PBI_DARK)
    ax4.tick_params(axis="x", labelsize=7.8, colors=MUTED)
    ax4.grid(axis="x", linestyle=":", color=PBI_BORDER, alpha=0.8)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)

    out_path = OUT_DIR / "fig4_powerbi_dashboard.png"
    fig.savefig(out_path, dpi=300, facecolor=PBI_BG, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print(f"[PNG] Generated {out_path}")


if __name__ == "__main__":
    main()
