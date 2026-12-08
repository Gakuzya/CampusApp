"use client";

import React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Building2,
  GraduationCap,
  LogOut,
  Monitor,
  Smartphone,
  Wifi,
  WifiOff,
} from "lucide-react";
import { DEMO_OPERATOR, DEMO_STUDENT } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { useApp } from "./AppContext";

export function AppShell({ children }: { children: React.ReactNode }) {
  const {
    lang,
    setLang,
    role,
    setRole,
    offlineSimulated,
    setOfflineSimulated,
  } = useApp();
  const pathname = usePathname();
  const router = useRouter();
  const text = t(lang);
  const isAdminRoute = pathname?.startsWith("/admin");

  const switchToMobile = () => {
    if (!role) setRole("student");
    router.push("/");
  };

  const switchToAdmin = () => {
    setRole("operator");
    router.push("/admin");
  };

  const handleSignOut = () => {
    setRole(null);
    router.push("/");
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Верхняя панель управления демонстрацией (не печатается в PDF) */}
      <header className="no-print sticky top-0 z-40 bg-slate-900/95 backdrop-blur border-b border-slate-800 text-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-emerald-700 flex items-center justify-center shadow-inner border border-emerald-500/40">
              <GraduationCap className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold tracking-tight text-sm sm:text-base">
                  {text.appName}
                </span>
                <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  PWA v1.0
                </span>
              </div>
              <p className="text-[11px] text-slate-400">
                {text.universityShort} • {text.city}
              </p>
            </div>
          </div>

          {/* Переключатель режимов: Мобильный 390x844 <-> Веб-кабинет оператора ЦОС */}
          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-xl bg-slate-800 p-1 border border-slate-700">
              <button
                type="button"
                onClick={switchToMobile}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                  !isAdminRoute
                    ? "bg-emerald-600 text-white shadow"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                <Smartphone className="w-3.5 h-3.5" />
                <span>{text.modeMobile}</span>
              </button>
              <button
                type="button"
                onClick={switchToAdmin}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                  isAdminRoute
                    ? "bg-amber-600 text-white shadow"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                <Monitor className="w-3.5 h-3.5" />
                <span>{text.modeAdmin}</span>
              </button>
            </div>

            {/* Переключатель языка RU / KZ */}
            <div className="inline-flex rounded-xl bg-slate-800 p-1 border border-slate-700">
              <button
                type="button"
                onClick={() => setLang("ru")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition ${
                  lang === "ru"
                    ? "bg-white text-slate-900"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                RU
              </button>
              <button
                type="button"
                onClick={() => setLang("kz")}
                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition ${
                  lang === "kz"
                    ? "bg-white text-slate-900"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                KZ
              </button>
            </div>

            {/* Индикатор сети / Офлайн-кэша */}
            <button
              type="button"
              onClick={() => setOfflineSimulated(!offlineSimulated)}
              title="Переключить тест офлайн-режима"
              className={`hidden md:inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl text-xs font-medium border transition ${
                offlineSimulated
                  ? "bg-amber-500/20 text-amber-200 border-amber-500/40"
                  : "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
              }`}
            >
              {offlineSimulated ? (
                <WifiOff className="w-3.5 h-3.5" />
              ) : (
                <Wifi className="w-3.5 h-3.5" />
              )}
              <span>{offlineSimulated ? "Offline cache" : "Online Sync"}</span>
            </button>

            {role && (
              <div className="flex items-center gap-2 pl-2 border-l border-slate-700">
                <span className="hidden lg:inline text-xs text-slate-300">
                  {role === "student"
                    ? `${DEMO_STUDENT.group}`
                    : DEMO_OPERATOR.id}
                </span>
                <button
                  type="button"
                  onClick={handleSignOut}
                  className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">{text.signOut}</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">{children}</main>

      <footer className="no-print py-3 px-4 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
        <Building2 className="w-3.5 h-3.5" />
        <span>
          Seifullin Campus • {text.universityShort} • Прототип для защиты проекта (110 SP / 24 нед.)
        </span>
        <Link href="/admin" className="underline hover:text-slate-800 ml-2">
          /admin
        </Link>
      </footer>
    </div>
  );
}
