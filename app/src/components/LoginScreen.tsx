"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Fingerprint,
  GraduationCap,
  KeyRound,
  ShieldCheck,
  Sparkles,
  UserCheck,
} from "lucide-react";
import { DEMO_STUDENT } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { useApp } from "./AppContext";

export function LoginScreen() {
  const { lang, setLang, setRole } = useApp();
  const router = useRouter();
  const text = t(lang);

  const [iin, setIin] = useState(DEMO_STUDENT.iin);
  const [password, setPassword] = useState("••••••••••");
  const [otpToast, setOtpToast] = useState(false);

  const loginAsStudent = () => {
    setRole("student");
    router.push("/");
  };

  const loginAsOperator = () => {
    setRole("operator");
    router.push("/admin");
  };

  const handleBiometricDemo = () => {
    setOtpToast(true);
    setTimeout(() => {
      setOtpToast(false);
      setRole("student");
    }, 650);
  };

  return (
    <div className="h-full flex flex-col justify-between bg-gradient-to-b from-[#0F4C3A] via-[#115E48] to-slate-50 text-slate-900 overflow-y-auto">
      {/* Верхний фирменный блок КазАТИУ */}
      <div className="px-5 pt-6 pb-5 text-white">
        <div className="flex items-center justify-between mb-5">
          <div className="inline-flex items-center gap-2 bg-white/15 backdrop-blur px-2.5 py-1 rounded-full text-[11px] font-medium border border-white/20">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-200" />
            <span>SSO КазАТИУ</span>
          </div>
          <div className="inline-flex rounded-lg bg-black/20 p-0.5 border border-white/15">
            <button
              type="button"
              onClick={() => setLang("ru")}
              className={`px-2 py-0.5 rounded-md text-[11px] font-bold transition ${
                lang === "ru" ? "bg-white text-emerald-900" : "text-white/80"
              }`}
            >
              RU
            </button>
            <button
              type="button"
              onClick={() => setLang("kz")}
              className={`px-2 py-0.5 rounded-md text-[11px] font-bold transition ${
                lang === "kz" ? "bg-white text-emerald-900" : "text-white/80"
              }`}
            >
              KZ
            </button>
          </div>
        </div>

        <div className="flex items-center gap-3.5">
          <div className="w-14 h-14 rounded-2xl bg-white text-[#0F4C3A] flex items-center justify-center shadow-lg">
            <GraduationCap className="w-8 h-8" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">{text.appName}</h1>
            <p className="text-xs text-emerald-100 leading-snug">
              {text.universityShort}
            </p>
            <p className="text-[11px] text-emerald-200/80">{text.city}</p>
          </div>
        </div>
      </div>

      {/* Карточка формы входа */}
      <div className="flex-1 bg-slate-50 rounded-t-[28px] px-5 pt-6 pb-6 shadow-2xl flex flex-col gap-4">
        <div>
          <h2 className="text-lg font-bold text-slate-900">{text.loginTitle}</h2>
          <p className="text-xs text-slate-500 mt-0.5">{text.loginSubtitle}</p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            loginAsStudent();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              {text.iinLabel}
            </label>
            <input
              type="text"
              value={iin}
              onChange={(e) => setIin(e.target.value)}
              placeholder={text.iinPlaceholder}
              className="w-full px-3.5 py-2.5 rounded-xl bg-white border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-600"
            />
          </div>

          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              {text.passwordLabel}
            </label>
            <div className="relative">
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl bg-white border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-600 pr-9"
              />
              <KeyRound className="w-4 h-4 text-slate-400 absolute right-3 top-3" />
            </div>
          </div>

          <div className="grid grid-cols-5 gap-2 pt-1">
            <button
              type="submit"
              className="col-span-4 py-2.5 px-4 rounded-xl bg-[#0F4C3A] hover:bg-[#0b3b2d] text-white text-sm font-semibold shadow-sm transition cursor-pointer"
            >
              {text.signInBtn}
            </button>
            <button
              type="button"
              onClick={handleBiometricDemo}
              title={text.biometricBtn}
              className="col-span-1 py-2.5 rounded-xl bg-emerald-100 hover:bg-emerald-200 text-emerald-900 flex items-center justify-center transition cursor-pointer"
            >
              <Fingerprint className="w-5 h-5" />
            </button>
          </div>
        </form>

        {otpToast && (
          <div className="text-xs text-emerald-800 bg-emerald-100 border border-emerald-200 rounded-xl px-3 py-2 flex items-center gap-2">
            <Sparkles className="w-4 h-4 animate-pulse" />
            <span>Face ID / OTP подтверждён…</span>
          </div>
        )}

        {/* Демо-кнопки для защиты */}
        <div className="mt-auto pt-3 border-t border-slate-200 space-y-2.5">
          <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <Sparkles className="w-3.5 h-3.5 text-amber-600" />
            <span>{text.demoSection}</span>
          </div>

          <button
            type="button"
            onClick={loginAsStudent}
            className="w-full py-2.5 px-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-sm flex items-center justify-center gap-2 transition cursor-pointer"
          >
            <UserCheck className="w-4 h-4 shrink-0" />
            <span>{text.demoStudentBtn}</span>
          </button>

          <button
            type="button"
            onClick={loginAsOperator}
            className="w-full py-2.5 px-3.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold shadow-sm flex items-center justify-center gap-2 transition cursor-pointer"
          >
            <ShieldCheck className="w-4 h-4 shrink-0 text-amber-400" />
            <span>{text.demoOperatorBtn}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
