"use client";

import React, { useState } from "react";
import {
  CheckCircle2,
  Clock,
  FileDown,
  FileText,
  PlusCircle,
  Send,
  Sparkles,
} from "lucide-react";
import { t } from "@/lib/i18n";
import { CosRequest, RequestStatus, RequestType } from "@/lib/types";
import { useApp } from "./AppContext";
import { CertificateModal } from "./CertificateModal";

const REQUEST_TYPES: RequestType[] = [
  "study_cert",
  "transcript",
  "retake",
  "clearance",
];

const STATUS_ORDER: RequestStatus[] = ["accepted", "in_progress", "ready"];

export function CosRequestsView() {
  const { lang, requests, createRequest } = useApp();
  const text = t(lang);

  const [reqType, setReqType] = useState<RequestType>("study_cert");
  const [comment, setComment] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [submittedOk, setSubmittedOk] = useState(false);
  const [previewReq, setPreviewReq] = useState<CosRequest | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await createRequest(reqType, comment);
      setComment("");
      setSubmittedOk(true);
      setTimeout(() => setSubmittedOk(false), 2500);
    } finally {
      setSubmitting(false);
    }
  };

  const stepIndex = (st: RequestStatus) => STATUS_ORDER.indexOf(st);

  return (
    <div className="p-3.5 space-y-3.5">
      {/* Форма подачи новой заявки */}
      <form
        onSubmit={handleSubmit}
        className="bg-white rounded-2xl border border-slate-200 p-3.5 space-y-2.5 shadow-xs"
      >
        <div className="flex items-center gap-1.5 text-xs font-bold text-slate-900">
          <PlusCircle className="w-4 h-4 text-[#0F4C3A]" />
          <span>{text.cosNewRequest}</span>
        </div>

        <div>
          <label className="block text-[11px] font-semibold text-slate-600 mb-1">
            {text.cosTypeLabel}
          </label>
          <select
            value={reqType}
            onChange={(e) => setReqType(e.target.value as RequestType)}
            className="w-full px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-medium text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-600"
          >
            {REQUEST_TYPES.map((rt) => (
              <option key={rt} value={rt}>
                {text.requestTypes[rt]}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-[11px] font-semibold text-slate-600 mb-1">
            {text.cosCommentLabel}
          </label>
          <input
            type="text"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder={text.cosCommentPlaceholder}
            className="w-full px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-600"
          />
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-2.5 px-3 rounded-xl bg-[#0F4C3A] hover:bg-[#0b3b2d] disabled:opacity-60 text-white text-xs font-semibold flex items-center justify-center gap-1.5 transition cursor-pointer"
        >
          <Send className="w-3.5 h-3.5" />
          <span>{text.cosSubmitBtn}</span>
        </button>

        {submittedOk && (
          <div className="text-[11px] text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-xl px-3 py-1.5 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Заявка отправлена оператору ЦОС!</span>
          </div>
        )}
      </form>

      {/* Список обращений и трекер статусов */}
      <div className="space-y-2.5">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
            <FileText className="w-4 h-4 text-[#0F4C3A]" />
            <span>{text.cosMyRequests}</span>
          </h3>
          <span className="text-[11px] font-semibold text-slate-500">
            {requests.length} шт.
          </span>
        </div>

        {requests.map((req) => {
          const curIdx = stepIndex(req.status);
          return (
            <div
              key={req.id}
              className="bg-white rounded-2xl border border-slate-200 p-3.5 space-y-2.5 shadow-xs"
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="text-[10px] font-bold text-slate-400">
                    {req.id} • {req.docNumber}
                  </div>
                  <h4 className="text-xs font-bold text-slate-900 mt-0.5">
                    {text.requestTypes[req.type]}
                  </h4>
                </div>
                <span
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold shrink-0 ${
                    req.status === "ready"
                      ? "bg-emerald-100 text-emerald-800"
                      : req.status === "in_progress"
                        ? "bg-amber-100 text-amber-800"
                        : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {text.statuses[req.status]}
                </span>
              </div>

              <p className="text-[11px] text-slate-600 leading-snug">
                {req.comment}
              </p>

              {/* Трекер статусов: Принято -> В работе -> Готово */}
              <div className="grid grid-cols-3 gap-1 pt-1">
                {STATUS_ORDER.map((st, idx) => {
                  const done = idx <= curIdx;
                  return (
                    <div key={st} className="space-y-1">
                      <div
                        className={`h-1.5 rounded-full transition-all ${
                          done
                            ? req.status === "ready"
                              ? "bg-emerald-600"
                              : "bg-amber-500"
                            : "bg-slate-200"
                        }`}
                      />
                      <div
                        className={`text-[10px] font-semibold flex items-center gap-0.5 ${
                          done ? "text-slate-800" : "text-slate-400"
                        }`}
                      >
                        {done ? (
                          <CheckCircle2 className="w-3 h-3 text-emerald-600 shrink-0" />
                        ) : (
                          <Clock className="w-3 h-3 text-slate-300 shrink-0" />
                        )}
                        <span className="truncate">{text.statuses[st]}</span>
                      </div>
                    </div>
                  );
                })}
              </div>

              {req.operatorNote && (
                <div className="text-[11px] text-slate-600 bg-slate-50 border border-slate-200 rounded-xl px-2.5 py-1.5">
                  {req.operatorNote}
                </div>
              )}

              {req.status === "ready" && (
                <button
                  type="button"
                  onClick={() => setPreviewReq(req)}
                  className="w-full py-2 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold flex items-center justify-center gap-1.5 shadow-xs transition cursor-pointer"
                >
                  <FileDown className="w-4 h-4" />
                  <span>{text.downloadPdfBtn}</span>
                </button>
              )}
            </div>
          );
        })}
      </div>

      {previewReq && (
        <CertificateModal
          request={previewReq}
          onClose={() => setPreviewReq(null)}
        />
      )}
    </div>
  );
}
