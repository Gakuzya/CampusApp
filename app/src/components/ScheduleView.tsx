"use client";

import React, { useMemo, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  Clock,
  Database,
  MapPin,
  Navigation,
  Search,
  User,
  WifiOff,
} from "lucide-react";
import { DEMO_STUDENT, WEEKLY_SCHEDULE } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { ScheduleItem } from "@/lib/types";
import { useApp } from "./AppContext";

const DAYS: ScheduleItem["day"][] = ["mon", "tue", "wed", "thu", "fri", "sat"];

export function ScheduleView() {
  const {
    lang,
    offlineSimulated,
    setOfflineSimulated,
    setActiveTab,
    setSelectedRoomForMap,
  } = useApp();
  const text = t(lang);

  const [selectedDay, setSelectedDay] = useState<ScheduleItem["day"]>("mon");
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return WEEKLY_SCHEDULE.filter((item) => {
      if (!q && item.day !== selectedDay) return false;
      if (!q) return true;
      return (
        item.room.toLowerCase().includes(q) ||
        item.lecturer.toLowerCase().includes(q) ||
        item.subjectRu.toLowerCase().includes(q) ||
        item.subjectKz.toLowerCase().includes(q) ||
        item.buildingRu.toLowerCase().includes(q) ||
        item.buildingKz.toLowerCase().includes(q)
      );
    });
  }, [query, selectedDay]);

  const openRouteForRoom = (room: string) => {
    setSelectedRoomForMap(room);
    setActiveTab("map");
  };

  return (
    <div className="p-3.5 space-y-3">
      {/* Индикатор группы и офлайн-кэша (US-04) */}
      <div className="flex items-center justify-between gap-2">
        <div className="text-xs font-semibold text-slate-700">
          {text.groupLabel}:{" "}
          <span className="text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded-md font-bold">
            {DEMO_STUDENT.group}
          </span>
        </div>

        <button
          type="button"
          onClick={() => setOfflineSimulated(!offlineSimulated)}
          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold border transition cursor-pointer ${
            offlineSimulated
              ? "bg-amber-50 text-amber-800 border-amber-300"
              : "bg-emerald-50 text-emerald-800 border-emerald-200"
          }`}
        >
          {offlineSimulated ? (
            <WifiOff className="w-3 h-3 text-amber-600" />
          ) : (
            <Database className="w-3 h-3 text-emerald-600" />
          )}
          <span>
            {offlineSimulated ? text.offlineSimulated : text.offlineActive}
          </span>
        </button>
      </div>

      {/* Поиск по аудитории / преподавателю */}
      <div className="relative">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={text.searchSchedulePlaceholder}
          className="w-full pl-9 pr-3 py-2 rounded-xl bg-white border border-slate-200 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-600"
        />
      </div>

      {/* Дни недели */}
      {!query && (
        <div className="grid grid-cols-6 gap-1.5 bg-slate-200/70 p-1 rounded-xl">
          {DAYS.map((day) => {
            const count = WEEKLY_SCHEDULE.filter((s) => s.day === day).length;
            const active = selectedDay === day;
            return (
              <button
                key={day}
                type="button"
                onClick={() => setSelectedDay(day)}
                className={`py-1.5 rounded-lg text-center transition cursor-pointer ${
                  active
                    ? "bg-[#0F4C3A] text-white shadow-sm"
                    : "text-slate-600 hover:bg-white/70"
                }`}
              >
                <div className="text-xs font-bold">{text.days[day]}</div>
                <div
                  className={`text-[10px] ${
                    active ? "text-emerald-200" : "text-slate-400"
                  }`}
                >
                  {count}
                </div>
              </button>
            );
          })}
        </div>
      )}

      {/* Карточки пар */}
      <div className="space-y-2.5">
        {filtered.length === 0 ? (
          <div className="bg-white rounded-2xl p-6 text-center text-xs text-slate-500 border border-slate-200">
            {text.noClassesDay}
          </div>
        ) : (
          filtered.map((item) => {
            const subject = lang === "ru" ? item.subjectRu : item.subjectKz;
            const lessonType = lang === "ru" ? item.typeRu : item.typeKz;
            const building = lang === "ru" ? item.buildingRu : item.buildingKz;
            const reschedNote =
              lang === "ru" ? item.rescheduleNoteRu : item.rescheduleNoteKz;

            return (
              <div
                key={item.id}
                className={`rounded-2xl p-3.5 border transition shadow-xs ${
                  item.rescheduled
                    ? "bg-amber-50/90 border-amber-300 ring-1 ring-amber-200"
                    : "bg-white border-slate-200"
                }`}
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-slate-900 bg-slate-100 px-2 py-0.5 rounded-md">
                      <Clock className="w-3 h-3 text-emerald-700" />
                      {item.time}
                    </span>
                    <span className="text-[11px] font-medium text-emerald-800 bg-emerald-100/80 px-2 py-0.5 rounded-md">
                      {lessonType}
                    </span>
                    {query && (
                      <span className="text-[10px] font-bold uppercase text-slate-500 bg-slate-100 px-1.5 py-0.5 rounded">
                        {text.days[item.day]}
                      </span>
                    )}
                  </div>

                  {item.rescheduled && (
                    <span className="inline-flex items-center gap-1 text-[10px] font-bold text-amber-900 bg-amber-200/80 px-2 py-0.5 rounded-full shrink-0">
                      <AlertTriangle className="w-3 h-3" />
                      {text.rescheduledBadge}
                    </span>
                  )}
                </div>

                <h3 className="text-sm font-bold text-slate-900 leading-snug flex items-start gap-1.5">
                  <BookOpen className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
                  <span>{subject}</span>
                </h3>

                {item.rescheduled && reschedNote && (
                  <div className="mt-1.5 text-[11px] font-semibold text-amber-900 bg-amber-100/90 border border-amber-200 rounded-lg px-2.5 py-1">
                    {reschedNote}
                  </div>
                )}

                <div className="mt-2.5 pt-2 border-t border-slate-100 flex items-center justify-between gap-2 text-xs text-slate-600">
                  <div className="space-y-0.5 min-w-0">
                    <div className="flex items-center gap-1.5 truncate">
                      <MapPin className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                      <span className="font-semibold text-slate-800">
                        {building}, ауд. {item.room}
                      </span>
                    </div>
                    <div className="flex items-center gap-1.5 truncate">
                      <User className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                      <span className="truncate">{item.lecturer}</span>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={() => openRouteForRoom(item.room)}
                    className="shrink-0 inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 text-[11px] font-semibold transition cursor-pointer"
                  >
                    <Navigation className="w-3 h-3" />
                    <span>{text.routeToRoom}</span>
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
