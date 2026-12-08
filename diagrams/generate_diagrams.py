# -*- coding: utf-8 -*-
"""
Генератор отчётных схем и графиков (300 DPI PNG) для проекта «Seifullin Campus».
Читает данные напрямую из /analytics/csv/ для строгой согласованности цифр, дат, WBS и рисков.

Создаёт в /diagrams/output/:
  1. fig1_wbs_tree.png     — Иерархическая структура работ (5 фаз, 15 пакетов)
  2. fig2_gantt_roadmap.png — Диаграмма Ганта на 24 недели с вехами M1–M6
  3. fig3_risk_matrix.png  — Тепловая матрица рисков 5×5 (P × I) с кодами R-01..R-08
"""

from datetime import datetime
from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = ROOT_DIR / "analytics" / "csv"
OUT_DIR = Path(__file__).resolve().parent / "output"

# Единая деловая палитра (без китча, высокий контраст на белом фоне)
NAVY = "#0F2D52"
SLATE = "#334155"
MUTED = "#64748B"
GRID = "#CBD5E1"
BG_LIGHT = "#F8FAFC"

PHASE_COLORS = {
    "1.0": "#1E3A8A",  # Синий деловой
    "2.0": "#0F766E",  # Бирюзовый тёмный
    "3.0": "#166534",  # Изумрудный КазАТИУ
    "4.0": "#B45309",  # Янтарный тёмный
    "5.0": "#4338CA",  # Индиго
}

PHASE_BG = {
    "1.0": "#EFF6FF",
    "2.0": "#F0FDFA",
    "3.0": "#F0FDF4",
    "4.0": "#FFFBEB",
    "5.0": "#EEF2FF",
}

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False


def load_data():
    wbs = pd.read_csv(CSV_DIR / "WBS_Tasks.csv", encoding="utf-8-sig")
    risks = pd.read_csv(CSV_DIR / "Risks_Register.csv", encoding="utf-8-sig")
    sprints = pd.read_csv(CSV_DIR / "Sprints_Backlog.csv", encoding="utf-8-sig")
    return wbs, risks, sprints


def draw_rounded_box(ax, x, y, w, h, facecolor, edgecolor, lw=1.4, radius=0.012, zorder=3):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(box)
    return box


# ==============================================================================
# 1. ИЕРАРХИЧЕСКАЯ СТРУКТУРА РАБОТ (WBS: 5 фаз, 15 пакетов)
# ==============================================================================
def generate_wbs_tree(wbs: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(18, 10.5), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Заголовок рисунка
    ax.text(
        0.5,
        0.968,
        "Иерархическая структура работ (WBS) — проект «Seifullin Campus»",
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold",
        color=NAVY,
    )
    ax.text(
        0.5,
        0.938,
        "НАО «КазАТИУ им. С. Сейфуллина»  |  5 фаз, 15 пакетов работ, 6 вех (M1–M6)  |  24 недели (12.01.2026 – 28.06.2026)",
        ha="center",
        va="center",
        fontsize=10.5,
        color=MUTED,
    )

    # Корневой узел 0.0
    root_w, root_h = 0.34, 0.068
    root_x = 0.5 - root_w / 2
    root_y = 0.835
    draw_rounded_box(ax, root_x, root_y, root_w, root_h, NAVY, NAVY, lw=1.5, radius=0.01)
    ax.text(
        0.5,
        root_y + root_h * 0.62,
        "0.0  Мобильное приложение «Seifullin Campus»",
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="white",
        zorder=4,
    )
    ax.text(
        0.5,
        root_y + root_h * 0.27,
        "Бюджет: 12 100 000 ₸   •   Бэклог: 110 SP (12 US)   •   PMBOK + Scrum",
        ha="center",
        va="center",
        fontsize=9,
        color="#DBEAFE",
        zorder=4,
    )

    phases_order = [
        ("1.0", "1.0 Инициация\nи проектирование", "12.01–08.02 • Веха M1"),
        ("2.0", "2.0 Инфраструктура\nи интеграция", "02.02–22.02 • Веха M2"),
        ("3.0", "3.0 Итеративная\nразработка (S1–S6)", "23.02–17.05 • Вехи M3, M4"),
        ("4.0", "4.0 Тестирование\nи пилот (300 студ.)", "18.05–14.06 • Веха M5"),
        ("5.0", "5.0 Публикация\nи закрытие", "15.06–28.06 • Веха M6"),
    ]

    n_phases = len(phases_order)
    col_centers = [0.105 + i * 0.1975 for i in range(n_phases)]
    phase_w = 0.178
    phase_h = 0.088
    phase_y = 0.695

    # Соединительные линии от корня к фазам
    bus_y = 0.808
    ax.plot([0.5, 0.5], [root_y, bus_y], color=SLATE, lw=1.6, zorder=1)
    ax.plot([col_centers[0], col_centers[-1]], [bus_y, bus_y], color=SLATE, lw=1.6, zorder=1)

    for idx, (pid, p_title, p_meta) in enumerate(phases_order):
        cx = col_centers[idx]
        px = cx - phase_w / 2
        p_color = PHASE_COLORS[pid]
        p_bg = PHASE_BG[pid]

        # Вертикальный спуск к фазе
        ax.plot([cx, cx], [bus_y, phase_y + phase_h], color=SLATE, lw=1.5, zorder=1)

        # Коробка фазы
        draw_rounded_box(ax, px, phase_y, phase_w, phase_h, p_color, p_color, lw=1.4, radius=0.008)
        ax.text(
            cx,
            phase_y + phase_h * 0.64,
            p_title,
            ha="center",
            va="center",
            fontsize=9.8,
            fontweight="bold",
            color="white",
            zorder=4,
        )
        ax.text(
            cx,
            phase_y + phase_h * 0.20,
            p_meta,
            ha="center",
            va="center",
            fontsize=8.2,
            color="#F1F5F9",
            zorder=4,
        )

        # Пакеты работ внутри фазы
        sub_df = wbs[wbs["Phase_ID"].astype(str) == pid].reset_index(drop=True)
        n_tasks = len(sub_df)

        task_w = 0.168
        task_h = 0.076
        gap_y = 0.017
        first_top_y = phase_y - 0.030

        # Вертикальная шина слева от карточек пакетов
        spine_x = px + 0.006
        last_center_y = first_top_y - (n_tasks - 1) * (task_h + gap_y) - task_h / 2
        ax.plot([cx, cx], [phase_y, phase_y - 0.015], color=p_color, lw=1.4, zorder=1)
        ax.plot([spine_x, cx], [phase_y - 0.015, phase_y - 0.015], color=p_color, lw=1.4, zorder=1)
        ax.plot([spine_x, spine_x], [phase_y - 0.015, last_center_y], color=p_color, lw=1.4, zorder=1)

        for t_idx, row in sub_df.iterrows():
            ty = first_top_y - t_idx * (task_h + gap_y) - task_h
            tx = px + 0.014
            cy = ty + task_h / 2

            # Горизонтальный отвод к пакету
            ax.plot([spine_x, tx], [cy, cy], color=p_color, lw=1.3, zorder=1)

            draw_rounded_box(ax, tx, ty, task_w, task_h, p_bg, p_color, lw=1.1, radius=0.006)

            label_wrapped = "\n".join(textwrap.wrap(str(row["Short_Label"]), width=24))
            d_start = datetime.strptime(str(row["Start_Plan"]), "%Y-%m-%d").strftime("%d.%m")
            d_end = datetime.strptime(str(row["End_Plan"]), "%Y-%m-%d").strftime("%d.%m")
            ms = str(row["Milestone"]) if pd.notna(row["Milestone"]) and str(row["Milestone"]).strip() else ""
            meta_line = f"{d_start}–{d_end}" + (f"  ★ {ms}" if ms else "")

            ax.text(
                tx + task_w / 2,
                ty + task_h * 0.64,
                label_wrapped,
                ha="center",
                va="center",
                fontsize=8.2,
                fontweight="bold",
                color=NAVY,
                linespacing=1.18,
                zorder=4,
            )
            ax.text(
                tx + task_w / 2,
                ty + task_h * 0.19,
                meta_line,
                ha="center",
                va="center",
                fontsize=7.6,
                color=p_color if ms else MUTED,
                fontweight="bold" if ms else "normal",
                zorder=4,
            )

    # Нижняя сводка
    ax.text(
        0.5,
        0.025,
        "Примечание: ★ M1–M6 — ключевые контрольные вехи проекта. Источник данных: /analytics/csv/WBS_Tasks.csv",
        ha="center",
        va="center",
        fontsize=8.8,
        color=MUTED,
    )

    out_path = OUT_DIR / "fig1_wbs_tree.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)
    return out_path


# ==============================================================================
# 2. ДИАГРАММА ГАНТА (24 недели + вехи M1–M6)
# ==============================================================================
def generate_gantt_roadmap(wbs: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(16.5, 9.5), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    proj_start = datetime(2026, 1, 12)
    proj_end = datetime(2026, 6, 29)

    # Полосы фона для спринтов (Недели 7..18: 23.02 – 17.05)
    sprint_starts = [
        ("Спринт 1", datetime(2026, 2, 23), datetime(2026, 3, 9)),
        ("Спринт 2", datetime(2026, 3, 9), datetime(2026, 3, 23)),
        ("Спринт 3", datetime(2026, 3, 23), datetime(2026, 4, 6)),
        ("Спринт 4", datetime(2026, 4, 6), datetime(2026, 4, 20)),
        ("Спринт 5", datetime(2026, 4, 20), datetime(2026, 5, 4)),
        ("Спринт 6", datetime(2026, 5, 4), datetime(2026, 5, 18)),
    ]
    for i, (s_name, s0, s1) in enumerate(sprint_starts):
        if i % 2 == 0:
            ax.axvspan(s0, s1, color="#F0FDF4", alpha=0.7, zorder=0)
        else:
            ax.axvspan(s0, s1, color="#ECFDF5", alpha=0.4, zorder=0)
        mid = s0 + (s1 - s0) / 2
        ax.text(
            mid,
            -0.75,
            s_name,
            ha="center",
            va="center",
            fontsize=8.2,
            fontweight="bold",
            color="#166534",
        )

    # Задачи сверху вниз
    df = wbs.copy().reset_index(drop=True)
    n_rows = len(df)
    y_positions = list(range(n_rows - 1, -1, -1))

    for idx, row in df.iterrows():
        y = y_positions[idx]
        pid = f"{float(row['Phase_ID']):.1f}"
        color = PHASE_COLORS.get(pid, NAVY)

        s_plan = datetime.strptime(str(row["Start_Plan"]), "%Y-%m-%d")
        e_plan = datetime.strptime(str(row["End_Plan"]), "%Y-%m-%d")
        dur_days = (e_plan - s_plan).days + 1

        # Горизонтальная полоса
        ax.barh(
            y,
            dur_days,
            left=mdates.date2num(s_plan),
            height=0.58,
            color=color,
            edgecolor="white",
            linewidth=0.8,
            alpha=0.92,
            zorder=3,
        )

        # Веха (ромб на конце задачи)
        ms = str(row["Milestone"]) if pd.notna(row["Milestone"]) and str(row["Milestone"]).strip() else ""
        if ms:
            ms_x = mdates.date2num(e_plan) + 1.0
            ax.scatter(
                [ms_x],
                [y],
                marker="D",
                s=85,
                color="#DC2626",
                edgecolor="white",
                linewidth=1.1,
                zorder=5,
            )

        # Подпись периода справа от полосы (с отступом за ромбом вехи) или слева для последних задач
        d_txt = f"{s_plan.strftime('%d.%m')}–{e_plan.strftime('%d.%m')}"
        if idx >= n_rows - 2:
            ax.text(
                mdates.date2num(s_plan) - 1.8,
                y,
                d_txt,
                ha="right",
                va="center",
                fontsize=8.0,
                color=SLATE,
                fontweight="bold",
            )
        else:
            offset_days = 3.2 if ms else 1.6
            ax.text(
                mdates.date2num(e_plan) + offset_days,
                y,
                d_txt,
                ha="left",
                va="center",
                fontsize=8.0,
                color=SLATE,
            )

    # Вертикальные линии вех M1-M6 и выноски сверху
    milestones_cfg = [
        ("M1 (08.02)\nУтв. ТЗ/UI", datetime(2026, 2, 8), 14.95),
        ("M2 (22.02)\nГотовн. API", datetime(2026, 2, 22), 15.65),
        ("M3 (19.04)\nBeta-версия", datetime(2026, 4, 19), 15.30),
        ("M4 (17.05)\nCode Freeze", datetime(2026, 5, 17), 15.65),
        ("M5 (14.06)\nАкт UAT", datetime(2026, 6, 14), 14.95),
        ("M6 (28.06)\nРелиз 1.0", datetime(2026, 6, 28), 15.65),
    ]
    for m_label, m_date, m_y in milestones_cfg:
        m_num = mdates.date2num(m_date)
        ax.axvline(m_num, color="#DC2626", linestyle="--", linewidth=0.9, alpha=0.55, zorder=2)
        ax.text(
            m_num,
            m_y,
            m_label,
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color="#991B1B",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.8),
            zorder=6,
        )

    # Ось Y (названия пакетов работ)
    ax.set_yticks(y_positions)
    ax.set_yticklabels(df["Short_Label"].tolist(), fontsize=9.2, color=NAVY, fontweight="medium")
    ax.set_ylim(-1.25, n_rows + 1.35)

    # Ось X (24 недели)
    ax.set_xlim(mdates.date2num(proj_start) - 1, mdates.date2num(proj_end) + 2)
    week_ticks = [mdates.date2num(proj_start + pd.Timedelta(days=7 * w)) for w in range(0, 25)]
    week_labels = [f"W{w+1}\n{(proj_start + pd.Timedelta(days=7*w)).strftime('%d.%m')}" for w in range(24)] + ["Конец\n28.06"]
    ax.set_xticks(week_ticks)
    ax.set_xticklabels(week_labels, fontsize=7.6, color=SLATE)

    ax.grid(axis="x", linestyle=":", color=GRID, linewidth=0.8, zorder=1)
    ax.grid(axis="y", linestyle="-", color="#F1F5F9", linewidth=0.7, zorder=1)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)

    # Заголовок
    fig.suptitle(
        "Дорожная карта и диаграмма Ганта (24 недели) — проект «Seifullin Campus»",
        fontsize=15,
        fontweight="bold",
        color=NAVY,
        y=0.985,
    )
    ax.set_title(
        "12.01.2026 – 28.06.2026  |  Гибридная модель (PMBOK + Scrum, 6 спринтов, 110 SP)  |  Вехи M1–M6",
        fontsize=10.2,
        color=MUTED,
        pad=18,
    )

    # Легенда фаз снизу
    legend_handles = [
        patches.Patch(color=PHASE_COLORS["1.0"], label="1.0 Инициация и проектирование"),
        patches.Patch(color=PHASE_COLORS["2.0"], label="2.0 Инфраструктура и интеграция"),
        patches.Patch(color=PHASE_COLORS["3.0"], label="3.0 Разработка (Спринты 1–6)"),
        patches.Patch(color=PHASE_COLORS["4.0"], label="4.0 Тестирование и пилот 300 студ."),
        patches.Patch(color=PHASE_COLORS["5.0"], label="5.0 Публикация и закрытие"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor="#DC2626", markersize=8, label="Контрольная веха (M1–M6)"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.09),
        ncol=3,
        frameon=True,
        facecolor=BG_LIGHT,
        edgecolor=GRID,
        fontsize=8.8,
    )

    out_path = OUT_DIR / "fig2_gantt_roadmap.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)
    return out_path


# ==============================================================================
# 3. ТЕПЛОВАЯ МАТРИЦА РИСКОВ 5×5 (Вероятность × Влияние, R-01..R-08)
# ==============================================================================
def generate_risk_matrix(risks: pd.DataFrame) -> Path:
    fig = plt.figure(figsize=(16.5, 8.6), dpi=300)
    fig.patch.set_facecolor("white")

    gs = fig.add_gridspec(1, 2, width_ratios=[1.08, 1.05], wspace=0.14)
    ax = fig.add_subplot(gs[0, 0])
    ax_tbl = fig.add_subplot(gs[0, 1])

    ax.set_facecolor("white")
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.set_aspect("equal")

    # Заливка ячеек 5x5 по матрице Score = P * I
    for p in range(1, 6):
        for i in range(1, 6):
            score = p * i
            if score >= 15:
                bg = "#FECACA"   # Критический (красный мягкий)
                txt_c = "#991B1B"
            elif score >= 10:
                bg = "#FED7AA"   # Высокий (оранжевый)
                txt_c = "#9A3412"
            elif score >= 5:
                bg = "#FEF08A"   # Средний (жёлтый)
                txt_c = "#854D0E"
            else:
                bg = "#BBF7D0"   # Низкий (зелёный)
                txt_c = "#166534"

            rect = patches.Rectangle(
                (i - 0.5, p - 0.5),
                1,
                1,
                facecolor=bg,
                edgecolor="white",
                linewidth=2.4,
                zorder=1,
            )
            ax.add_patch(rect)
            ax.text(
                i + 0.42,
                p - 0.40,
                str(score),
                ha="right",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color=txt_c,
                alpha=0.55,
                zorder=2,
            )

    # Размещение бейджей рисков без наложения (учёт пар в одной ячейке, напр. R-03 и R-04 в (I=4, P=3))
    grouped = risks.groupby(["Impact", "Probability"])
    for (imp, prob), grp in grouped:
        grp = grp.sort_values("Risk_ID").reset_index(drop=True)
        n = len(grp)
        offsets = [0.0] if n == 1 else [0.19 - k * 0.38 for k in range(n)]
        for k, row in grp.iterrows():
            dy = offsets[k]
            score = int(row["Score"])
            badge_color = "#991B1B" if score >= 15 else ("#C2410C" if score >= 10 else "#1E3A8A")
            ax.text(
                imp,
                prob + dy,
                f"{row['Risk_ID']} ({score})",
                ha="center",
                va="center",
                fontsize=9.2,
                fontweight="bold",
                color="white",
                bbox=dict(
                    boxstyle="round,pad=0.30",
                    facecolor=badge_color,
                    edgecolor="white",
                    linewidth=1.3,
                ),
                zorder=5,
            )

    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_xticklabels(
        ["1\nНезнач.", "2\nНизкое", "3\nСреднее", "4\nВысокое", "5\nКритич."],
        fontsize=9.2,
        color=NAVY,
    )
    ax.set_yticklabels(
        ["1 — Очень\nнизкая", "2 — Низкая", "3 — Средняя", "4 — Высокая", "5 — Очень\nвысокая"],
        fontsize=9.2,
        color=NAVY,
    )
    ax.set_xlabel("Влияние на проект (Impact, I)", fontsize=11, fontweight="bold", color=NAVY, labelpad=10)
    ax.set_ylabel("Вероятность (Probability, P)", fontsize=11, fontweight="bold", color=NAVY, labelpad=10)
    ax.set_title("Матрица рисков 5×5 (P × I)", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)

    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
        spine.set_linewidth(1.2)

    # Легенда зон под матрицей
    zone_patches = [
        patches.Patch(facecolor="#FECACA", edgecolor=GRID, label="Критический (15–25)"),
        patches.Patch(facecolor="#FED7AA", edgecolor=GRID, label="Высокий (10–14)"),
        patches.Patch(facecolor="#FEF08A", edgecolor=GRID, label="Средний (5–9)"),
        patches.Patch(facecolor="#BBF7D0", edgecolor=GRID, label="Низкий (1–4)"),
    ]
    ax.legend(
        handles=zone_patches,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=2,
        frameon=True,
        facecolor=BG_LIGHT,
        edgecolor=GRID,
        fontsize=8.6,
    )

    # Правая панель: таблица реестра R-01..R-08
    ax_tbl.axis("off")
    ax_tbl.set_xlim(0, 1)
    ax_tbl.set_ylim(0, 1)
    ax_tbl.text(
        0.0,
        0.965,
        "Реестр ключевых рисков (R-01..R-08)",
        ha="left",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color=NAVY,
    )

    # Заголовок таблицы
    col_x = [0.00, 0.10, 0.50, 0.58, 0.66, 0.76]
    headers = ["Код", "Риск", "P", "I", "Score", "Стратегия"]
    hdr_y = 0.90
    draw_rounded_box(ax_tbl, 0.0, hdr_y - 0.032, 1.0, 0.064, NAVY, NAVY, lw=0.8, radius=0.006)
    for cx, h_txt in zip(col_x, headers):
        ax_tbl.text(cx + 0.012, hdr_y, h_txt, ha="left", va="center", fontsize=9.2, fontweight="bold", color="white", zorder=4)

    row_h = 0.095
    start_y = 0.815
    for idx, row in risks.iterrows():
        ry = start_y - idx * (row_h + 0.010)
        score = int(row["Score"])
        bg = "#FFF1F2" if score >= 15 else ("#FFF7ED" if score >= 10 else ("#F8FAFC" if idx % 2 == 0 else "white"))
        draw_rounded_box(ax_tbl, 0.0, ry - row_h / 2, 1.0, row_h, bg, GRID, lw=0.8, radius=0.006)

        badge_c = "#991B1B" if score >= 15 else ("#C2410C" if score >= 10 else "#1E3A8A")
        risk_name_wrapped = "\n".join(textwrap.wrap(str(row["Risk_Name"]), width=24))
        strategy_short = "\n".join(textwrap.wrap(str(row["Strategy"]).split("(")[0].strip(), width=15))

        ax_tbl.text(col_x[0] + 0.015, ry, str(row["Risk_ID"]), ha="left", va="center", fontsize=9.2, fontweight="bold", color=badge_c, zorder=4)
        ax_tbl.text(col_x[1] + 0.010, ry, risk_name_wrapped, ha="left", va="center", fontsize=8.6, fontweight="medium", color=NAVY, linespacing=1.15, zorder=4)
        ax_tbl.text(col_x[2] + 0.020, ry, str(row["Probability"]), ha="center", va="center", fontsize=9.2, color=SLATE, zorder=4)
        ax_tbl.text(col_x[3] + 0.020, ry, str(row["Impact"]), ha="center", va="center", fontsize=9.2, color=SLATE, zorder=4)
        ax_tbl.text(col_x[4] + 0.032, ry, str(score), ha="center", va="center", fontsize=9.5, fontweight="bold", color=badge_c, zorder=4)
        ax_tbl.text(col_x[5] + 0.010, ry, strategy_short, ha="left", va="center", fontsize=8.2, color=SLATE, linespacing=1.15, zorder=4)

    fig.suptitle(
        "Оценка и тепловая матрица рисков проекта «Seifullin Campus»",
        fontsize=15.5,
        fontweight="bold",
        color=NAVY,
        y=0.985,
    )

    out_path = OUT_DIR / "fig3_risk_matrix.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.22)
    plt.close(fig)
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wbs, risks, _ = load_data()

    p1 = generate_wbs_tree(wbs)
    print(f"[PNG] Generated {p1}")
    p2 = generate_gantt_roadmap(wbs)
    print(f"[PNG] Generated {p2}")
    p3 = generate_risk_matrix(risks)
    print(f"[PNG] Generated {p3}")


if __name__ == "__main__":
    main()
