"use client";

import React, { useMemo, useState } from "react";
import {
  Bell,
  BookOpen,
  CalendarDays,
  CheckCheck,
  FileCheck2,
} from "lucide-react";
import { t } from "@/lib/i18n";
import { NotificationCategory } from "@/lib/types";
import { useApp } from "./AppContext";

type FilterType = "all" | NotificationCategory;

export function NotificationsView() {
  const { lang, notifications, markNotificationRead, markAllNotificationsRead } =
    useApp();
  const text = t(lang);
  const [filter, setFilter] = useState<FilterType>("all");

  const unreadCount = useMemo(
    () => notifications.filter((n) => !n.read).length,
    [notifications]
  );

  const filtered = useMemo(() => {
    if (filter === "all") return notifications;
    return notifications.filter((n) => n.category === filter);
  }, [filter, notifications]);

  const categoryBadge = (cat: NotificationCategory) => {
    if (cat === "study") {
      return {
        label: text.filterStudy,
        cls: "bg-blue-100 text-blue-800",
        icon: <BookOpen className="w-3.5 h-3.5" />,
      };
    }
    if (cat === "cos") {
      return {
        label: text.filterCos,
        cls: "bg-amber-100 text-amber-800",
        icon: <FileCheck2 className="w-3.5 h-3.5" />,
      };
    }
    return {
      label: text.filterEvents,
      cls: "bg-purple-100 text-purple-800",
      icon: <CalendarDays className="w-3.5 h-3.5" />,
    };
  };

  return (
    <div className="p-3.5 space-y-3">
      {/* Заголовок и счётчик непрочитанных */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Bell className="w-4 h-4 text-[#0F4C3A]" />
          <span className="text-xs font-bold text-slate-800">
            {text.unreadCount}:{" "}
            <span className="inline-flex items-center justify-center min-w-[20px] px-1.5 py-0.5 rounded-full bg-rose-600 text-white text-[11px]">
              {unreadCount}
            </span>
          </span>
        </div>

        {unreadCount > 0 && (
          <button
            type="button"
            onClick={markAllNotificationsRead}
            className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-800 hover:text-emerald-950 bg-emerald-50 px-2.5 py-1 rounded-lg border border-emerald-200 cursor-pointer"
          >
            <CheckCheck className="w-3.5 h-3.5" />
            <span>{text.markAllRead}</span>
          </button>
        )}
      </div>

      {/* Фильтры: Все / Учёба / ЦОС / Мероприятия */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
        {(
          [
            ["all", text.filterAll],
            ["study", text.filterStudy],
            ["cos", text.filterCos],
            ["events", text.filterEvents],
          ] as [FilterType, string][]
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setFilter(key)}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition cursor-pointer ${
              filter === key
                ? "bg-[#0F4C3A] text-white shadow-xs"
                : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Лента Push-уведомлений */}
      <div className="space-y-2.5">
        {filtered.map((n) => {
          const badge = categoryBadge(n.category);
          const title = lang === "ru" ? n.titleRu : n.titleKz;
          const body = lang === "ru" ? n.bodyRu : n.bodyKz;
          const timeFormatted = new Date(n.createdAt).toLocaleString("ru-RU", {
            day: "2-digit",
            month: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
          });

          return (
            <button
              key={n.id}
              type="button"
              onClick={() => {
                if (!n.read) markNotificationRead(n.id);
              }}
              className={`w-full text-left rounded-2xl p-3.5 border transition cursor-pointer ${
                n.read
                  ? "bg-white border-slate-200 opacity-85"
                  : "bg-emerald-50/60 border-emerald-300 shadow-xs"
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1.5">
                <span
                  className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold ${badge.cls}`}
                >
                  {badge.icon}
                  {badge.label}
                </span>

                <div className="flex items-center gap-1.5">
                  {!n.read && (
                    <span
                      className="w-2 h-2 rounded-full bg-rose-600"
                      title="Непрочитано"
                    />
                  )}
                  <span className="text-[10px] text-slate-400">
                    {timeFormatted}
                  </span>
                </div>
              </div>

              <h4 className="text-xs font-bold text-slate-900 leading-snug">
                {title}
              </h4>
              <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                {body}
              </p>

              <div className="mt-2 pt-1.5 border-t border-slate-100 flex items-center justify-between text-[10px] text-slate-400">
                <span>{n.sender}</span>
                <span>{n.targetGroup}</span>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
