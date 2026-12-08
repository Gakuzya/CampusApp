# Проект «Seifullin Campus» — Цифровой кампус НАО «КазАТИУ им. С. Сейфуллина»

Полный, готовый к защите проект по теме **«Создание мобильного приложения цифрового кампуса "Seifullin Campus"»** (г. Астана, 24 недели: `12.01.2026 – 28.06.2026`, методология PMBOK + Scrum, 110 SP, бюджет `12 100 000 ₸`).

## Структура репозитория

```text
seifullin-campus/
├── requirements.txt                         # Зависимости Python (pandas, openpyxl, matplotlib, pillow)
├── analytics/                               # ЧАСТЬ 2. Набор данных для Power BI и Excel
│   ├── project_source_of_truth.py           # Единый источник правды (WBS, 110 SP, бюджет 12.1 млн ₸, R-01..R-08)
│   ├── generate_project_data.py             # Генератор Excel + CSV + проверки целостности
│   ├── Seifullin_Campus_PowerBI_Data.xlsx   # Сводная книга Excel (7 листов)
│   ├── POWER_BI_GUIDE.md                    # Формулы DAX (SPI, CPI, Burn-down) и инструкция по сборке дашборда
│   └── csv/                                 # CSV-таблицы в UTF-8-SIG для Power BI Desktop
│       ├── WBS_Tasks.csv
│       ├── Sprints_Backlog.csv
│       ├── Burndown_Weekly.csv
│       ├── Budget_Plan_Fact.csv
│       ├── Risks_Register.csv
│       └── KPI_Metrics.csv
├── diagrams/                                # ЧАСТЬ 3. Автоматическая генерация схем (300 DPI PNG)
│   ├── generate_diagrams.py                 # Скрипт построения диаграмм из /analytics/csv/
│   ├── generate_dashboard_fig.py            # Визуализация дашборда Power BI
│   ├── compose_app_figures.py               # Компоновка скриншотов PWA и /admin
│   └── output/
│       ├── fig1_wbs_tree.png                # Иерархическая структура работ (5 фаз, 15 пакетов)
│       ├── fig2_gantt_roadmap.png           # Диаграмма Ганта на 24 недели с вехами M1–M6
│       ├── fig3_risk_matrix.png             # Тепловая матрица рисков 5×5 (R-01..R-08)
│       ├── fig4_powerbi_dashboard.png       # Аналитический дашборд мониторинга в Power BI
│       ├── fig5_app_screens.png             # Экранные формы мобильного PWA (390×844)
│       └── fig6_admin_panel.png             # Веб-кабинет оператора ЦОС (/admin)
├── report/                                  # Итоговый отчёт по проектному экзамену (ГОСТ 7.32)
│   ├── generate_report_docx.py              # Генератор документа Word с таблицами и рисунками
│   └── Проектный_экзамен_Seifullin_Campus_2026.docx
└── app/                                     # ЧАСТЬ 1. Рабочий прототип Next.js PWA + Веб-кабинет ЦОС
    ├── public/manifest.json                 # Манифест PWA
    └── src/
        ├── app/page.tsx                     # Мобильный режим 390×844
        ├── app/admin/page.tsx               # Веб-кабинет оператора ЦОС (/admin)
        ├── app/api/state/route.ts           # API синхронизации заявок и Push-уведомлений
        ├── lib/                             # Типы, seed-данные КазАТИУ и словарь RU/KZ
        └── components/                      # Экраны входа, расписания, push, карты кампуса, ЦОС и QR-справки
```

## Быстрый запуск

### 1. Генерация аналитики и диаграмм (Python 3.12+)
```powershell
cd seifullin-campus
pip install -r requirements.txt
python analytics/generate_project_data.py
python diagrams/generate_diagrams.py
```

### 2. Запуск рабочего прототипа приложения (Node.js 20+)
```powershell
cd seifullin-campus/app
npm install
npm run dev
```
Откройте в браузере:
- `http://localhost:3000` — Мобильный вид студента (`390×844`, переключатель RU/KZ, демо-вход группы `05-057-23-14`)
- `http://localhost:3000/admin` — Веб-кабинет оператора ЦОС (смена статусов заявок и рассылка Push)

## Чек-лист: 5 скриншотов для отчёта и защиты
1. **Экран входа и расписание с офлайн-кэшем и переносом пары** (`/` → вкладка «Расписание», видны кнопка демо-входа/группа `05-057-23-14`, индикатор «Офлайн-кэш активен» и оранжевая карточка перенесённой пары).
2. **Интерактивная карта кампуса КазАТИУ и маршрут** (`/` → вкладка «Карта», выбрана аудитория `Т-205` или `1304`, видна схема 6 корпусов, пунктирный маршрут и пошаговый блок «Корпус → Этаж → Кабинет»).
3. **Электронное обращение в ЦОС и превью PDF-справки с QR-кодом** (`/` → вкладка «ЦОС» → кнопка «Скачать PDF-справку с QR-кодом» на заявке со статусом «Готово»).
4. **Веб-кабинет оператора ЦОС + Push-центр** (`/admin`, таблица обращений со сменой статуса в реальном времени и форма отправки Push группе `05-057-23-14`).
5. **1-страничный аналитический дашборд в Power BI Desktop** (собран по `POWER_BI_GUIDE.md` на основе `Seifullin_Campus_PowerBI_Data.xlsx` с графиками Burn-down, План/Факт бюджета `12 100 000 ₸`, CPI/SPI и матрицей рисков).
