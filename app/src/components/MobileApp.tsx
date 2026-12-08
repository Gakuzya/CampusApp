"use client";

import React, { useMemo, useState } from "react";
import {
  Bell,
  Calendar,
  FileCheck2,
  GraduationCap,
  Map as MapIcon,
  User,
  X,
} from "lucide-react";
import { DEMO_STUDENT } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { MobileTab } from "@/lib/types";
import { useApp } from "./AppContext";
import { CampusMapView } from "./CampusMapView";
import { CosRequestsView } from "./CosRequestsView";
import { LoginScreen } from "./LoginScreen";
import { NotificationsView } from "./NotificationsView";
import { ScheduleView } from "./ScheduleView";

export function MobileApp() {
  const { lang, role, activeTab, setActiveTab, notifications } = useApp();
  const text = t(lang);
  const [showProfile, setShowProfile] = useState(false);

  const unreadCount = useMemo(
    () => notifications.filter((n) => !n.read).length,
    [notifications]
  );

  const tabs: {
    id: MobileTab;
    label: string;
    icon: React.ReactNode;
    badge?: number;
  }[] = [
    {
      id: "schedule",
      label: text.tabSchedule,
      icon: <Calendar className="w-5 h-5" />,
    },
    {
      id: "notifications",
      label: text.tabNotifications,
      icon: <Bell className="w-5 h-5" />,
      badge: unreadCount,
    },
    {
      id: "map",
      label: text.tabMap,
      icon: <MapIcon className="w-5 h-5" />,
    },
    {
      id: "cos",
      label: text.tabCos,
      icon: <FileCheck2 className="w-5 h-5" />,
    },
  ];

  return (
    <div className="py-4 sm:py-6 px-2 flex items-center justify-center">
      {/* Рамка смартфона 390x844 */}
      <div className="w-full max-w-[390px] h-[844px] max-h-[calc(100vh-110px)] min-h-[640px] bg-slate-50 rounded-[40px] border-[8px] border-slate-900 shadow-2xl overflow-hidden flex flex-col relative">
        {/* Системная строка состояния */}
        <div className="bg-[#0F4C3A] text-white px-5 pt-2.5 pb-1.5 flex items-center justify-between text-[11px] font-semibold shrink-0">
          <span>09:41</span>
          <div className="w-20 h-4 bg-slate-900 rounded-full" />
          <span>5G • 98%</span>
        </div>

        {!role ? (
          <div className="flex-1 min-h-0">
            <LoginScreen />
          </div>
        ) : (
          <>
            {/* Шапка мобильного приложения */}
            <div className="bg-[#0F4C3A] text-white px-4 pb-3 pt-1 flex items-center justify-between gap-2 shrink-0 shadow-sm">
              <div className="flex items-center gap-2.5 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-white/15 flex items-center justify-center shrink-0">
                  <GraduationCap className="w-5 h-5 text-emerald-200" />
                </div>
                <div className="min-w-0">
                  <div className="text-sm font-bold truncate">
                    {tabs.find((tb) => tb.id === activeTab)?.label}
                  </div>
                  <div className="text-[10px] text-emerald-200 truncate">
                    {lang === "ru"
                      ? DEMO_STUDENT.fullNameRu
                      : DEMO_STUDENT.fullNameKz}
                  </div>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setShowProfile(true)}
                className="w-8 h-8 rounded-full bg-white/15 hover:bg-white/25 flex items-center justify-center border border-white/25 transition cursor-pointer shrink-0"
                title={text.profileTitle}
              >
                <User className="w-4 h-4 text-white" />
              </button>
            </div>

            {/* Прокручиваемый контент активного экрана */}
            <div className="flex-1 overflow-y-auto bg-slate-50">
              {activeTab === "schedule" && <ScheduleView />}
              {activeTab === "notifications" && <NotificationsView />}
              {activeTab === "map" && <CampusMapView />}
              {activeTab === "cos" && <CosRequestsView />}
            </div>

            {/* Нижняя панель навигации (4 модуля) */}
            <nav className="bg-white border-t border-slate-200 px-2 py-1.5 grid grid-cols-4 gap-1 shrink-0">
              {tabs.map((tb) => {
                const active = activeTab === tb.id;
                return (
                  <button
                    key={tb.id}
                    type="button"
                    onClick={() => setActiveTab(tb.id)}
                    className={`relative flex flex-col items-center justify-center py-1.5 rounded-xl transition cursor-pointer ${
                      active
                        ? "text-[#0F4C3A] bg-emerald-50 font-bold"
                        : "text-slate-500 hover:text-slate-800"
                    }`}
                  >
                    <div className="relative">
                      {tb.icon}
                      {typeof tb.badge === "number" && tb.badge > 0 && (
                        <span className="absolute -top-1.5 -right-2 min-w-[16px] h-4 px-1 rounded-full bg-rose-600 text-white text-[9px] font-bold flex items-center justify-center">
                          {tb.badge}
                        </span>
                      )}
                    </div>
                    <span className="text-[10px] mt-0.5">{tb.label}</span>
                  </button>
                );
              })}
            </nav>

            {/* Модальное окно цифрового профиля студента (US-02) */}
            {showProfile && (
              <div className="absolute inset-0 z-30 bg-slate-950/60 backdrop-blur-xs flex items-center justify-center p-4">
                <div className="bg-white rounded-3xl w-full p-4 space-y-3 shadow-2xl border border-slate-200">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-bold text-slate-900">
                      {text.profileTitle}
                    </h3>
                    <button
                      type="button"
                      onClick={() => setShowProfile(false)}
                      className="p-1 rounded-lg hover:bg-slate-100 cursor-pointer"
                    >
                      <X className="w-4 h-4 text-slate-500" />
                    </button>
                  </div>

                  <div className="bg-gradient-to-br from-[#0F4C3A] to-[#0F2D52] text-white rounded-2xl p-4 space-y-2">
                    <div className="flex items-center justify-between text-[10px] text-emerald-200 uppercase tracking-wider font-semibold">
                      <span>КазАТИУ • Student ID</span>
                      <span>{DEMO_STUDENT.id}</span>
                    </div>
                    <div className="text-sm font-bold">
                      {lang === "ru"
                        ? DEMO_STUDENT.fullNameRu
                        : DEMO_STUDENT.fullNameKz}
                    </div>
                    <div className="grid grid-cols-3 gap-2 pt-2 border-t border-white/15 text-xs">
                      <div>
                        <div className="text-[10px] text-emerald-200">
                          {text.groupLabel}
                        </div>
                        <div className="font-bold">{DEMO_STUDENT.group}</div>
                      </div>
                      <div>
                        <div className="text-[10px] text-emerald-200">
                          {text.courseLabel}
                        </div>
                        <div className="font-bold">{DEMO_STUDENT.course}</div>
                      </div>
                      <div>
                        <div className="text-[10px] text-emerald-200">GPA</div>
                        <div className="font-bold">{DEMO_STUDENT.gpa}</div>
                      </div>
                    </div>
                  </div>

                  <div className="text-xs text-slate-600 space-y-1.5 bg-slate-50 p-3 rounded-xl border border-slate-200">
                    <div>
                      <strong>ИИН:</strong> {DEMO_STUDENT.iin}
                    </div>
                    <div>
                      <strong>ОП:</strong>{" "}
                      {lang === "ru"
                        ? DEMO_STUDENT.programRu
                        : DEMO_STUDENT.programKz}
                    </div>
                    <div>
                      <strong>Эдвайзер:</strong> {DEMO_STUDENT.advisor}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
