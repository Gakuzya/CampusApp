"use client";

import React, { useMemo, useState } from "react";
import {
  BellRing,
  CheckCircle2,
  Clock,
  FileSpreadsheet,
  RefreshCw,
  RotateCcw,
  Send,
  ShieldCheck,
  Users,
} from "lucide-react";
import { DEMO_OPERATOR } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { NotificationCategory, RequestStatus } from "@/lib/types";
import { useApp } from "./AppContext";

export function AdminPanel() {
  const {
    lang,
    requests,
    notifications,
    updateRequestStatus,
    sendPush,
    resetDemo,
    isSyncing,
  } = useApp();
  const text = t(lang);

  const [statusFilter, setStatusFilter] = useState<"all" | RequestStatus>("all");
  const [targetGroup, setTargetGroup] = useState("05-057-23-14");
  const [category, setCategory] = useState<NotificationCategory>("study");
  const [pushTitle, setPushTitle] = useState("");
  const [pushBody, setPushBody] = useState("");
  const [pushSuccess, setPushSuccess] = useState(false);

  const stats = useMemo(() => {
    const accepted = requests.filter((r) => r.status === "accepted").length;
    const inProgress = requests.filter((r) => r.status === "in_progress").length;
    const ready = requests.filter((r) => r.status === "ready").length;
    return { total: requests.length, accepted, inProgress, ready };
  }, [requests]);

  const filteredRequests = useMemo(() => {
    if (statusFilter === "all") return requests;
    return requests.filter((r) => r.status === statusFilter);
  }, [requests, statusFilter]);

  const handleSendPush = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pushTitle.trim() || !pushBody.trim()) return;
    await sendPush({
      targetGroup,
      category,
      titleRu: pushTitle.trim(),
      bodyRu: pushBody.trim(),
    });
    setPushTitle("");
    setPushBody("");
    setPushSuccess(true);
    setTimeout(() => setPushSuccess(false), 3000);
  };

  const applyTemplate = (tplTitle: string, tplBody: string, cat: NotificationCategory) => {
    setCategory(cat);
    setPushTitle(tplTitle);
    setPushBody(tplBody);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-6">
      {/* Заголовок кабинета оператора */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-12 h-12 rounded-2xl bg-amber-100 text-amber-800 flex items-center justify-center border border-amber-200">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              {text.adminTitle}
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              {text.adminSubtitle} •{" "}
              <span className="font-semibold text-slate-700">
                {lang === "ru" ? DEMO_OPERATOR.nameRu : DEMO_OPERATOR.nameKz} (
                {lang === "ru" ? DEMO_OPERATOR.roleRu : DEMO_OPERATOR.roleKz})
              </span>
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={resetDemo}
          disabled={isSyncing}
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold border border-slate-200 transition cursor-pointer"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>{text.adminResetBtn}</span>
        </button>
      </div>

      {/* KPI-карточки ЦОС */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Всего обращений</div>
          <div className="text-2xl font-bold text-slate-900 mt-1">{stats.total}</div>
          <div className="text-[11px] text-emerald-700 mt-1">
            Синхронизация в реальном времени
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Принято / В работе</div>
          <div className="text-2xl font-bold text-amber-600 mt-1">
            {stats.accepted + stats.inProgress}
          </div>
          <div className="text-[11px] text-slate-500 mt-1">
            Принято: {stats.accepted} • В работе: {stats.inProgress}
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Готово (с QR)</div>
          <div className="text-2xl font-bold text-emerald-700 mt-1">{stats.ready}</div>
          <div className="text-[11px] text-slate-500 mt-1">
            Доступны студенту для PDF
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Среднее время ЦОС</div>
          <div className="text-2xl font-bold text-[#0F2D52] mt-1">2.4 ч</div>
          <div className="text-[11px] text-emerald-700 mt-1">
            Было 72 ч до внедрения (−96.7%)
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Левая колонка (2/3): Таблица заявок студентов */}
        <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 shadow-xs overflow-hidden">
          <div className="p-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <FileSpreadsheet className="w-5 h-5 text-[#0F4C3A]" />
              <h2 className="text-sm font-bold text-slate-900">
                {text.adminRequestsTitle}
              </h2>
            </div>

            <div className="flex items-center gap-1.5">
              {(["all", "accepted", "in_progress", "ready"] as const).map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => setStatusFilter(st)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition cursor-pointer ${
                    statusFilter === st
                      ? "bg-[#0F4C3A] text-white"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  }`}
                >
                  {st === "all" ? text.filterAll : text.statuses[st]}
                </button>
              ))}
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600 border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">ID / Дата</th>
                  <th className="py-3 px-4 font-semibold">Студент / Группа</th>
                  <th className="py-3 px-4 font-semibold">Услуга ЦОС</th>
                  <th className="py-3 px-4 font-semibold">Текущий статус</th>
                  <th className="py-3 px-4 font-semibold">Сменить статус</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredRequests.map((req) => (
                  <tr key={req.id} className="hover:bg-slate-50/80">
                    <td className="py-3 px-4 align-top">
                      <div className="font-bold text-slate-900">{req.id}</div>
                      <div className="text-[11px] text-slate-500">
                        {new Date(req.createdAt).toLocaleString("ru-RU", {
                          day: "2-digit",
                          month: "2-digit",
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </div>
                    </td>
                    <td className="py-3 px-4 align-top">
                      <div className="font-semibold text-slate-900">
                        {req.studentName}
                      </div>
                      <div className="text-[11px] text-slate-500">
                        Гр. {req.studentGroup} • ИИН {req.studentIin}
                      </div>
                    </td>
                    <td className="py-3 px-4 align-top max-w-[220px]">
                      <div className="font-semibold text-slate-800">
                        {text.requestTypes[req.type]}
                      </div>
                      <div className="text-[11px] text-slate-500 line-clamp-2">
                        {req.comment}
                      </div>
                    </td>
                    <td className="py-3 px-4 align-top">
                      <span
                        className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-bold ${
                          req.status === "ready"
                            ? "bg-emerald-100 text-emerald-800"
                            : req.status === "in_progress"
                              ? "bg-amber-100 text-amber-800"
                              : "bg-slate-100 text-slate-700"
                        }`}
                      >
                        {req.status === "ready" ? (
                          <CheckCircle2 className="w-3 h-3" />
                        ) : (
                          <Clock className="w-3 h-3" />
                        )}
                        {text.statuses[req.status]}
                      </span>
                    </td>
                    <td className="py-3 px-4 align-top">
                      <div className="flex flex-wrap gap-1">
                        {(["accepted", "in_progress", "ready"] as RequestStatus[]).map(
                          (st) => (
                            <button
                              key={st}
                              type="button"
                              disabled={req.status === st || isSyncing}
                              onClick={() => updateRequestStatus(req.id, st)}
                              className={`px-2 py-1 rounded-lg text-[11px] font-semibold border transition cursor-pointer ${
                                req.status === st
                                  ? "bg-slate-900 text-white border-slate-900 cursor-default"
                                  : st === "ready"
                                    ? "bg-emerald-50 hover:bg-emerald-600 hover:text-white text-emerald-800 border-emerald-200"
                                    : "bg-white hover:bg-slate-100 text-slate-700 border-slate-200"
                              }`}
                            >
                              {text.statuses[st]}
                            </button>
                          )
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Правая колонка (1/3): Форма отправки Push-уведомлений */}
        <div className="space-y-4">
          <form
            onSubmit={handleSendPush}
            className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs space-y-3"
          >
            <div className="flex items-center gap-2">
              <BellRing className="w-5 h-5 text-amber-600" />
              <h2 className="text-sm font-bold text-slate-900">
                {text.adminPushTitle}
              </h2>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Группа получателей
                </label>
                <div className="relative">
                  <select
                    value={targetGroup}
                    onChange={(e) => setTargetGroup(e.target.value)}
                    className="w-full px-2.5 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold"
                  >
                    <option value="05-057-23-14">05-057-23-14</option>
                    <option value="05-057-23-12">05-057-23-12</option>
                    <option value="Все студенты">Все студенты</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  Категория
                </label>
                <select
                  value={category}
                  onChange={(e) =>
                    setCategory(e.target.value as NotificationCategory)
                  }
                  className="w-full px-2.5 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold"
                >
                  <option value="study">{text.filterStudy}</option>
                  <option value="cos">{text.filterCos}</option>
                  <option value="events">{text.filterEvents}</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                Заголовок уведомления
              </label>
              <input
                type="text"
                required
                value={pushTitle}
                onChange={(e) => setPushTitle(e.target.value)}
                placeholder="Напр.: Изменение аудитории / Готовность справки"
                className="w-full px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs"
              />
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                Текст сообщения
              </label>
              <textarea
                rows={3}
                required
                value={pushBody}
                onChange={(e) => setPushBody(e.target.value)}
                placeholder="Введите текст Push-уведомления для студентов..."
                className="w-full px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs"
              />
            </div>

            {/* Быстрые шаблоны для демонстрации на защите */}
            <div className="space-y-1">
              <div className="text-[10px] font-semibold text-slate-400 uppercase">
                Быстрые шаблоны:
              </div>
              <div className="flex flex-wrap gap-1.5">
                <button
                  type="button"
                  onClick={() =>
                    applyTemplate(
                      "Срочная замена аудитории (05-057-23-14)",
                      "Сегодняшняя пара в 14:00 перенесена из ауд. 1304 в Технический корпус, ауд. Т-205.",
                      "study"
                    )
                  }
                  className="text-[11px] px-2 py-1 rounded-lg bg-blue-50 text-blue-800 border border-blue-200 hover:bg-blue-100 cursor-pointer"
                >
                  Замена аудитории
                </button>
                <button
                  type="button"
                  onClick={() =>
                    applyTemplate(
                      "Выдача студенческих карт в ЦОС",
                      "Подойдите в ЦОС (окно №3) с 10:00 до 17:00 для подтверждения ЭЦП.",
                      "cos"
                    )
                  }
                  className="text-[11px] px-2 py-1 rounded-lg bg-amber-50 text-amber-800 border border-amber-200 hover:bg-amber-100 cursor-pointer"
                >
                  Объявление ЦОС
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={isSyncing}
              className="w-full py-2.5 px-4 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-semibold flex items-center justify-center gap-2 shadow-xs transition cursor-pointer"
            >
              <Send className="w-3.5 h-3.5" />
              <span>{text.adminPushBtn}</span>
            </button>

            {pushSuccess && (
              <div className="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-xl px-3 py-2 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4" />
                <span>Push-уведомление мгновенно доставлено!</span>
              </div>
            )}
          </form>

          {/* Лог последних отправленных Push */}
          <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-xs space-y-2">
            <div className="flex items-center justify-between text-xs font-bold text-slate-800">
              <span className="flex items-center gap-1.5">
                <Users className="w-4 h-4 text-slate-500" />
                Журнал Push ({notifications.length})
              </span>
              <RefreshCw className={`w-3.5 h-3.5 text-slate-400 ${isSyncing ? "animate-spin" : ""}`} />
            </div>
            <div className="space-y-1.5 max-h-52 overflow-y-auto">
              {notifications.slice(0, 5).map((n) => (
                <div
                  key={n.id}
                  className="p-2 rounded-xl bg-slate-50 border border-slate-200 text-[11px]"
                >
                  <div className="flex items-center justify-between text-[10px] text-slate-400">
                    <span>{n.targetGroup}</span>
                    <span>
                      {new Date(n.createdAt).toLocaleTimeString("ru-RU", {
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </span>
                  </div>
                  <div className="font-semibold text-slate-800 truncate">
                    {n.titleRu}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
