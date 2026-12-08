"use client";

import React, { useEffect, useState } from "react";
import QRCode from "qrcode";
import { Download, Printer, ShieldCheck, X } from "lucide-react";
import { DEMO_STUDENT } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { CosRequest } from "@/lib/types";
import { useApp } from "./AppContext";

export function CertificateModal({
  request,
  onClose,
}: {
  request: CosRequest;
  onClose: () => void;
}) {
  const { lang } = useApp();
  const text = t(lang);
  const [qrDataUrl, setQrDataUrl] = useState<string>("");

  const verifyUrl = `https://campus.kazatu.edu.kz/verify/${encodeURIComponent(
    request.id
  )}?iin=${request.studentIin}`;

  useEffect(() => {
    QRCode.toDataURL(verifyUrl, {
      width: 140,
      margin: 1,
      color: { dark: "#0F2D52", light: "#FFFFFF" },
    })
      .then(setQrDataUrl)
      .catch(() => setQrDataUrl(""));
  }, [verifyUrl]);

  const issueDate = new Date(request.updatedAt).toLocaleDateString("ru-RU");

  const downloadHtmlCertificate = () => {
    const html = `<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>Справка ${request.docNumber}</title>
<style>
  body { font-family: "Times New Roman", serif; max-width: 720px; margin: 40px auto; color: #0f172a; line-height: 1.5; }
  .hdr { text-align: center; border-bottom: 2px solid #0f2d52; padding-bottom: 12px; margin-bottom: 24px; }
  .row { display: flex; justify-content: space-between; margin-top: 28px; align-items: center; }
  .stamp { border: 2px solid #0f4c3a; padding: 10px 14px; color: #0f4c3a; font-family: sans-serif; font-size: 12px; border-radius: 8px; }
</style></head>
<body>
  <div class="hdr">
    <h3>НЕКОММЕРЧЕСКОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО<br>«КАЗАХСКИЙ АГРОТЕХНИЧЕСКИЙ ИССЛЕДОВАТЕЛЬСКИЙ УНИВЕРСИТЕТ ИМЕНИ САКЕНА СЕЙФУЛЛИНА»</h3>
    <p>г. Астана, пр. Жеңіс, 62 • Центр обслуживания студентов (ЦОС)</p>
  </div>
  <h2 style="text-align:center;">СПРАВКА ${request.docNumber}</h2>
  <p>Выдана обучающемуся <strong>${request.studentName}</strong> (ИИН ${request.studentIin}), группа <strong>${request.studentGroup}</strong>, ${DEMO_STUDENT.course} курс очной формы обучения по образовательной программе «${DEMO_STUDENT.programRu}», ${DEMO_STUDENT.facultyRu}.</p>
  <p>Тип документа: <strong>${text.requestTypes[request.type]}</strong>.</p>
  <p>Основание / назначение: ${request.comment}.</p>
  <p>Дата выдачи: ${issueDate}</p>
  <div class="row">
    <div class="stamp"><strong>ЭЦП ПОДТВЕРЖДЕНА</strong><br>ЦОС КазАТИУ • Окно №3<br>ID: ${request.id}</div>
    ${qrDataUrl ? `<img src="${qrDataUrl}" width="110" height="110" alt="QR"/>` : ""}
  </div>
</body></html>`;
    const blob = new Blob([html], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Seifullin_Campus_${request.id}.html`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/65 backdrop-blur-xs flex items-center justify-center p-3 sm:p-6">
      <div className="print-certificate-only bg-white w-full max-w-xl rounded-2xl shadow-2xl border border-slate-200 overflow-hidden flex flex-col max-h-[92vh]">
        {/* Панель действий модального окна */}
        <div className="no-print px-4 py-3 bg-slate-900 text-white flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-semibold">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Превью электронной справки (QR + ЭЦП)</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => window.print()}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-xs font-semibold cursor-pointer"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Печать / PDF</span>
            </button>
            <button
              type="button"
              onClick={downloadHtmlCertificate}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-xs font-semibold cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Файл</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              className="p-1.5 rounded-lg hover:bg-slate-800 text-slate-300 cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Тело официальной справки */}
        <div className="p-6 sm:p-8 overflow-y-auto space-y-5 text-slate-900 font-serif">
          <div className="text-center border-b-2 border-[#0F2D52] pb-4 space-y-1">
            <div className="text-[11px] font-sans font-bold tracking-wider uppercase text-[#0F4C3A]">
              «С. Сейфуллин атындағы Қазақ агротехникалық зерттеу университеті» КЕАҚ
            </div>
            <div className="text-xs font-bold uppercase text-[#0F2D52]">
              НАО «Казахский агротехнический исследовательский университет им. С. Сейфуллина»
            </div>
            <div className="text-[11px] font-sans text-slate-500">
              010011, г. Астана, пр. Жеңіс, 62 • Центр обслуживания студентов (ЦОС)
            </div>
          </div>

          <div className="flex items-center justify-between text-xs font-sans text-slate-600">
            <span>Исх. {request.docNumber}</span>
            <span>Дата выдачи: {issueDate}</span>
          </div>

          <div className="text-center">
            <h2 className="text-lg font-bold tracking-wide uppercase text-[#0F2D52]">
              СПРАВКА / АНЫҚТАМА
            </h2>
            <p className="text-xs font-sans font-semibold text-emerald-800 mt-0.5">
              {text.requestTypes[request.type]}
            </p>
          </div>

          <div className="text-sm leading-relaxed space-y-3 text-justify">
            <p>
              Настоящей справкой подтверждается, что{" "}
              <strong>{request.studentName}</strong> (ИИН:{" "}
              <strong>{request.studentIin}</strong>) является обучающимся{" "}
              <strong>{DEMO_STUDENT.course} курса</strong> очной формы обучения
              НАО «КазАТИУ им. С. Сейфуллина», академическая группа{" "}
              <strong>{request.studentGroup}</strong>.
            </p>
            <p>
              Образовательная программа:{" "}
              <strong>{DEMO_STUDENT.programRu}</strong> ({DEMO_STUDENT.facultyRu}).
              Средний балл успеваемости (GPA):{" "}
              <strong>{DEMO_STUDENT.gpa}</strong>.
            </p>
            <p className="text-xs text-slate-600 font-sans">
              <strong>Назначение:</strong> {request.comment}
            </p>
          </div>

          {/* Подпись ЭЦП + Реальный QR-код верификации */}
          <div className="pt-4 border-t border-slate-200 flex items-center justify-between gap-4">
            <div className="border-2 border-[#0F4C3A] rounded-xl px-3.5 py-2.5 bg-emerald-50/40 font-sans text-[11px] text-[#0F4C3A] space-y-0.5">
              <div className="font-bold uppercase tracking-wide">
                Документ подписан ЭЦП
              </div>
              <div>ЦОС НАО «КазАТИУ им. С. Сейфуллина»</div>
              <div className="text-slate-600">
                ID: {request.id} • Статус: Действителен
              </div>
            </div>

            <div className="text-center shrink-0">
              {qrDataUrl ? (
                <img
                  src={qrDataUrl}
                  alt="QR-код проверки справки"
                  className="w-24 h-24 border border-slate-200 rounded-lg p-1 bg-white mx-auto"
                />
              ) : (
                <div className="w-24 h-24 bg-slate-100 rounded-lg" />
              )}
              <div className="text-[9px] font-sans text-slate-500 mt-1">
                Проверка подлинности
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
