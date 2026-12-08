# Руководство по сборке дашборда в Power BI Desktop — «Seifullin Campus»

Единый аналитический набор данных для проекта **«Seifullin Campus»** (НАО «КазАТИУ им. С. Сейфуллина», г. Астана) строго согласован с паспортом проекта:
- Длительность: **24 недели** (`12.01.2026 – 28.06.2026`), 6 спринтов по 2 недели.
- Объём бэклога: **12 User Stories (`US-01..US-12`)**, **110 Story Points** (`34 + 39 + 37`).
- WBS: **5 фаз**, **15 пакетов работ**, **6 вех (`M1–M6`)**.
- Бюджет: **12 100 000 ₸** (`10 425 000 ₸` ФОТ + `575 000 ₸` инфраструктура = `11 000 000 ₸` базовый бюджет + `1 100 000 ₸` резерв 10%).
- Риски: **8 рисков (`R-01..R-08`)** по шкале `P, I ∈ [1..5]`.

---

## 1. Импорт данных в Power BI Desktop

### Вариант А — Через Excel-книгу (рекомендуется)
1. Откройте **Power BI Desktop** → **Получить данные (Get Data)** → **Книга Excel (Excel Workbook)**.
2. Выберите файл `analytics/Seifullin_Campus_PowerBI_Data.xlsx`.
3. В навигаторе отметьте 6 таблиц данных:
   - `WBS_Tasks`
   - `Sprints_Backlog`
   - `Burndown_Weekly`
   - `Budget_Plan_Fact`
   - `Risks_Register`
   - `KPI_Metrics`
4. Нажмите **Преобразовать данные (Transform Data)**, проверьте, что столбцы дат имеют тип `Date`, числовые столбцы (`SP_Plan`, `PV_Plan_KZT`, `AC_Fact_KZT`, `Score` и т.д.) — тип `Whole Number` или `Decimal Number`, затем нажмите **Закрыть и применить (Close & Apply)**.

### Вариант Б — Через папку CSV
1. **Получить данные** → **Текст или CSV (Text/CSV)** и поочерёдно загрузите все 6 файлов из `analytics/csv/`.
2. Кодировка автоматически определится как **65001: Юникод (UTF-8)** (файлы сохранены с BOM `utf-8-sig`), разделитель — запятая.

---

## 2. Настройка модели данных (Model View)

1. При необходимости создайте связь:
   - `Sprints_Backlog[Sprint]` (`*`) → `Burndown_Weekly[Sprint]` (`*`, только если используете справочник спринтов; лучше оставить `Burndown_Weekly` независимой таблицей для графика сгорания по неделям `Week_Num`).
2. Отсортируйте текстовые метки по числовым индексам:
   - В `Budget_Plan_Fact`: выделите столбец `Month_Label` → **Сортировка по столбцу (Sort by column)** → `Month_Num`.
   - В `Burndown_Weekly`: выделите `Week_Label` → **Sort by column** → `Week_Num`.

---

## 3. Готовые DAX-меры (создайте отдельную таблицу `_Measures`)

```dax
-- =========================
-- 1. БЭКЛОГ И SCRUM (SP)
-- =========================
Total SP Plan = SUM(Sprints_Backlog[SP_Plan])

Total SP Fact = SUM(Sprints_Backlog[SP_Fact])

Backlog Progress % =
DIVIDE([Total SP Fact], [Total SP Plan], 0)

Ideal Burn-down SP = SUM(Burndown_Weekly[Ideal_Remaining_SP])

Plan Remaining SP = SUM(Burndown_Weekly[Plan_Remaining_SP])

Fact Remaining SP = SUM(Burndown_Weekly[Fact_Remaining_SP])


-- =========================
-- 2. БЮДЖЕТ И EVM (TENGE)
-- =========================
Total Budget (BAC) = SUM(Budget_Plan_Fact[PV_Plan_KZT])

Baseline Budget PV =
CALCULATE(
    SUM(Budget_Plan_Fact[PV_Plan_KZT]),
    Budget_Plan_Fact[Category] <> "Резерв на риски (10%)"
)

Earned Value (EV) = SUM(Budget_Plan_Fact[EV_Earned_KZT])

Actual Cost (AC) = SUM(Budget_Plan_Fact[AC_Fact_KZT])

Budget Variance (KZT) = [Total Budget (BAC)] - [Actual Cost (AC)]

Budget Variance % =
DIVIDE([Budget Variance (KZT)], [Total Budget (BAC)], 0)

CPI =
DIVIDE([Earned Value (EV)], [Actual Cost (AC)], 0)

SPI =
DIVIDE([Earned Value (EV)], [Baseline Budget PV], 0)


-- =========================
-- 3. WBS И РИСКИ
-- =========================
WBS Completion % =
AVERAGE(WBS_Tasks[Percent_Complete]) / 100

High & Critical Risks =
CALCULATE(
    COUNTROWS(Risks_Register),
    Risks_Register[Score] >= 10
)

Avg Risk Score =
AVERAGE(Risks_Register[Score])


-- =========================
-- 4. ПРОДУКТОВЫЕ KPI
-- =========================
COS Time Reduction % =
VAR BeforeHours =
    CALCULATE(MAX(KPI_Metrics[Baseline_Before]), KPI_Metrics[KPI_ID] = "KPI-03")
VAR AfterHours =
    CALCULATE(MAX(KPI_Metrics[Actual_Value]), KPI_Metrics[KPI_ID] = "KPI-03")
RETURN
    DIVIDE(BeforeHours - AfterHours, BeforeHours, 0)
```

---

## 4. Макет 1-страничного отчёта (Executive Dashboard)

Расположите визуализации на странице формата `16:9` (1280×720) в 3 горизонтальных яруса:

1. **Верхний ярус — 5 карточек KPI (Card)**:
   - Бюджет проекта (`Total Budget (BAC)` = `12,10 млн ₸`, факт `AC` = `11,00 млн ₸`)
   - Индексы EVM (`CPI` = `1.00`, `SPI` = `1.00`)
   - Прогресс бэклога (`Backlog Progress %` = `100%`, `110 / 110 SP`)
   - Сокращение времени ЦОС (`COS Time Reduction %` = `96.7%`, с `72 ч` до `2.4 ч`)
   - Стабильность и CSAT (`Crash-Free 99.6%` / `CSAT 4.7`)

2. **Средний ярус — 2 ключевых графика**:
   - Слева: **Линейный график (Line Chart) — Sprint Burn-down** (`X`: `Burndown_Weekly[Week_Label]`, `Y`: `Ideal Burn-down SP`, `Plan Remaining SP`, `Fact Remaining SP`).
   - Справа: **Комбинированная гистограмма (Clustered Column Chart) — План/Факт бюджета по месяцам** (`X`: `Budget_Plan_Fact[Month_Label]`, `Y`: `Total Budget (BAC)`, `Actual Cost (AC)`), а также фильтр-срез (`Slicer`) по `Budget_Plan_Fact[Category]`.

3. **Нижний ярус — WBS и Риски**:
   - Слева: **Линейчатая диаграмма / Таблица WBS** (`WBS_Tasks[Short_Label]`, `Start_Plan`, `End_Plan`, `Percent_Complete`, `Milestone`).
   - Справа: **Точечная диаграмма / Матрица рисков** (`X`: `Risks_Register[Impact]`, `Y`: `Risks_Register[Probability]`, `Size`: `Score`, `Legend/Details`: `Risk_ID` + `Risk_Name`) или таблица с условным форматированием по столбцу `Score`.
