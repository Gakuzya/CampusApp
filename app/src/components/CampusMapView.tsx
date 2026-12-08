"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Building2,
  Footprints,
  Layers,
  MapPin,
  Navigation,
  Search,
} from "lucide-react";
import { CAMPUS_BUILDINGS, CAMPUS_ROOMS } from "@/lib/campus-data";
import { t } from "@/lib/i18n";
import { useApp } from "./AppContext";

const ENTRANCE = { x: 185, y: 268 };

export function CampusMapView() {
  const { lang, selectedRoomForMap, setSelectedRoomForMap } = useApp();
  const text = t(lang);

  const [query, setQuery] = useState("");
  const [selectedBuildingId, setSelectedBuildingId] = useState<string>("main");
  const [activeRoomCode, setActiveRoomCode] = useState<string | null>("1304");

  useEffect(() => {
    if (selectedRoomForMap) {
      setQuery(selectedRoomForMap);
      const found = CAMPUS_ROOMS.find(
        (r) => r.room.toLowerCase() === selectedRoomForMap.toLowerCase()
      );
      if (found) {
        setSelectedBuildingId(found.buildingId);
        setActiveRoomCode(found.room);
      }
      setSelectedRoomForMap(null);
    }
  }, [selectedRoomForMap, setSelectedRoomForMap]);

  const matchingRooms = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return [];
    return CAMPUS_ROOMS.filter(
      (r) =>
        r.room.toLowerCase().includes(q) ||
        r.purposeRu.toLowerCase().includes(q) ||
        r.purposeKz.toLowerCase().includes(q)
    );
  }, [query]);

  const selectedBuilding = useMemo(
    () =>
      CAMPUS_BUILDINGS.find((b) => b.id === selectedBuildingId) ||
      CAMPUS_BUILDINGS[0],
    [selectedBuildingId]
  );

  const selectedRoomObj = useMemo(
    () =>
      CAMPUS_ROOMS.find(
        (r) =>
          r.room === activeRoomCode && r.buildingId === selectedBuilding.id
      ) ||
      CAMPUS_ROOMS.find((r) => r.buildingId === selectedBuilding.id) ||
      null,
    [activeRoomCode, selectedBuilding.id]
  );

  const handleSelectRoom = (roomCode: string, buildingId: string) => {
    setSelectedBuildingId(buildingId);
    setActiveRoomCode(roomCode);
    setQuery("");
  };

  const targetCenter = {
    x: selectedBuilding.x + selectedBuilding.w / 2,
    y: selectedBuilding.y + selectedBuilding.h / 2,
  };

  const routeMidY = Math.min(ENTRANCE.y - 32, targetCenter.y + 42);

  return (
    <div className="p-3.5 space-y-3">
      {/* Поиск по номеру аудитории */}
      <div className="relative">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={text.mapSearchPlaceholder}
          className="w-full pl-9 pr-3 py-2 rounded-xl bg-white border border-slate-200 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-600"
        />
        {matchingRooms.length > 0 && (
          <div className="absolute left-0 right-0 mt-1 bg-white rounded-xl border border-slate-200 shadow-lg z-20 max-h-48 overflow-y-auto divide-y divide-slate-100">
            {matchingRooms.map((r) => {
              const b = CAMPUS_BUILDINGS.find((x) => x.id === r.buildingId);
              return (
                <button
                  key={r.room}
                  type="button"
                  onClick={() => handleSelectRoom(r.room, r.buildingId)}
                  className="w-full text-left px-3 py-2 hover:bg-emerald-50 flex items-center justify-between gap-2 cursor-pointer"
                >
                  <div>
                    <div className="text-xs font-bold text-slate-900">
                      Ауд. {r.room}{" "}
                      <span className="font-normal text-slate-500">
                        • {lang === "ru" ? b?.nameRu : b?.nameKz}
                      </span>
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {lang === "ru" ? r.purposeRu : r.purposeKz}
                    </div>
                  </div>
                  <span className="text-[10px] font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">
                    {r.floor} эт.
                  </span>
                </button>
              );
            })}
          </div>
        )}
      </div>

      {/* Быстрый выбор корпусов / популярных аудиторий */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-0.5">
        {[
          { label: "1304 (ГК)", room: "1304", b: "main" },
          { label: "Т-205 (ТК)", room: "Т-205", b: "tech" },
          { label: "Б-114 (Био)", room: "Б-114", b: "bio" },
          { label: "ЦОС", room: "ЦОС-3", b: "cos" },
          { label: "Библиотека", room: "НБ-201", b: "library" },
          { label: "Столовая", room: "СТ-1", b: "canteen" },
        ].map((chip) => (
          <button
            key={chip.label}
            type="button"
            onClick={() => handleSelectRoom(chip.room, chip.b)}
            className={`px-2.5 py-1 rounded-full text-[11px] font-semibold whitespace-nowrap border transition cursor-pointer ${
              selectedBuildingId === chip.b
                ? "bg-[#0F4C3A] text-white border-[#0F4C3A]"
                : "bg-white text-slate-600 border-slate-200 hover:bg-slate-100"
            }`}
          >
            {chip.label}
          </button>
        ))}
      </div>

      {/* Интерактивная SVG-схема кампуса КазАТИУ (6 корпусов) */}
      <div className="bg-white rounded-2xl border border-slate-200 p-2.5 shadow-xs">
        <div className="flex items-center justify-between px-1 pb-1.5">
          <span className="text-[11px] font-bold text-slate-700">
            Кампус КазАТИУ • пр. Жеңіс, 62
          </span>
          <span className="text-[10px] text-emerald-700 font-semibold">
            6 объектов • Tap
          </span>
        </div>

        <svg
          viewBox="0 0 380 285"
          className="w-full h-auto rounded-xl bg-emerald-50/60 border border-emerald-100"
        >
          {/* Зелёные зоны и сквер */}
          <rect x="0" y="0" width="380" height="285" fill="#F0FDF4" />
          <circle cx="190" cy="70" r="24" fill="#DCFCE7" stroke="#86EFAC" strokeWidth="1" />
          <text x="190" y="73" textAnchor="middle" fontSize="8" fill="#166534" fontWeight="bold">
            Сквер
          </text>

          {/* Пешеходные аллеи */}
          <path
            d="M 185 268 L 185 182 M 58 165 L 302 165 M 185 120 L 185 95 M 65 80 L 256 135 M 185 218 L 320 218"
            stroke="#CBD5E1"
            strokeWidth="8"
            strokeLinecap="round"
            fill="none"
          />
          <path
            d="M 185 268 L 185 182 M 58 165 L 302 165 M 185 120 L 185 95 M 65 80 L 256 135 M 185 218 L 320 218"
            stroke="#FFFFFF"
            strokeWidth="4"
            strokeLinecap="round"
            fill="none"
          />

          {/* Улица пр. Женис внизу */}
          <rect x="0" y="264" width="380" height="21" fill="#E2E8F0" />
          <text x="72" y="278" fontSize="8.5" fill="#475569" fontWeight="bold">
            пр. Жеңіс, 62 (Главный вход)
          </text>

          {/* Линия маршрута от входа к выбранному корпусу */}
          <polyline
            points={`${ENTRANCE.x},${ENTRANCE.y} ${ENTRANCE.x},${routeMidY} ${targetCenter.x},${routeMidY} ${targetCenter.x},${targetCenter.y}`}
            fill="none"
            stroke="#DC2626"
            strokeWidth="3"
            strokeDasharray="6 4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx={ENTRANCE.x} cy={ENTRANCE.y} r="5.5" fill="#0F4C3A" stroke="#FFFFFF" strokeWidth="2" />

          {/* 6 корпусов кампуса */}
          {CAMPUS_BUILDINGS.map((b) => {
            const isSelected = b.id === selectedBuilding.id;
            const lines = (lang === "ru" ? b.shortRu : b.shortKz).split("\n");
            return (
              <g
                key={b.id}
                onClick={() => {
                  setSelectedBuildingId(b.id);
                  const firstRoom = CAMPUS_ROOMS.find((r) => r.buildingId === b.id);
                  setActiveRoomCode(firstRoom ? firstRoom.room : null);
                }}
                className="cursor-pointer"
              >
                <rect
                  x={b.x}
                  y={b.y}
                  width={b.w}
                  height={b.h}
                  rx="8"
                  fill={isSelected ? b.color : "#FFFFFF"}
                  stroke={b.color}
                  strokeWidth={isSelected ? "2.8" : "1.8"}
                />
                {lines.map((line, i) => (
                  <text
                    key={i}
                    x={b.x + b.w / 2}
                    y={
                      b.y +
                      b.h / 2 +
                      (lines.length === 1 ? 3 : i === 0 ? -3 : 9)
                    }
                    textAnchor="middle"
                    fontSize="9"
                    fontWeight="bold"
                    fill={isSelected ? "#FFFFFF" : "#0F172A"}
                  >
                    {line}
                  </text>
                ))}
                {isSelected && (
                  <circle
                    cx={b.x + b.w - 6}
                    cy={b.y + 6}
                    r="5"
                    fill="#EF4444"
                    stroke="#FFFFFF"
                    strokeWidth="1.5"
                  />
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Пошаговый маршрут: Корпус -> Этаж -> Кабинет */}
      <div className="bg-white rounded-2xl border border-slate-200 p-3.5 space-y-2.5 shadow-xs">
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wide text-emerald-700 flex items-center gap-1">
              <Navigation className="w-3.5 h-3.5" />
              <span>{text.routeTitle}</span>
            </div>
            <h3 className="text-sm font-bold text-slate-900 mt-0.5">
              {lang === "ru" ? selectedBuilding.nameRu : selectedBuilding.nameKz}
            </h3>
            <p className="text-[11px] text-slate-500">
              {lang === "ru"
                ? selectedBuilding.addressNoteRu
                : selectedBuilding.addressNoteKz}
            </p>
          </div>
          <div className="shrink-0 text-right bg-emerald-50 border border-emerald-200 rounded-xl px-2.5 py-1.5">
            <div className="text-xs font-bold text-emerald-900 flex items-center gap-1 justify-end">
              <Footprints className="w-3.5 h-3.5" />
              <span>{selectedBuilding.walkMinutes} {text.min}</span>
            </div>
            <div className="text-[10px] text-emerald-700">
              {text.walkDistance}
              {selectedBuilding.walkMeters} {text.meters}
            </div>
          </div>
        </div>

        {/* Триада: Корпус -> Этаж -> Кабинет */}
        <div className="grid grid-cols-3 gap-1.5 bg-slate-50 border border-slate-200 rounded-xl p-2 text-center">
          <div>
            <div className="text-[10px] text-slate-400 flex items-center justify-center gap-1">
              <Building2 className="w-3 h-3" />
              {text.stepBuilding}
            </div>
            <div className="text-xs font-bold text-slate-900 mt-0.5">
              {selectedBuilding.code}
            </div>
          </div>
          <div className="border-x border-slate-200">
            <div className="text-[10px] text-slate-400 flex items-center justify-center gap-1">
              <Layers className="w-3 h-3" />
              {text.stepFloor}
            </div>
            <div className="text-xs font-bold text-slate-900 mt-0.5">
              {selectedRoomObj ? `${selectedRoomObj.floor} эт.` : `1–${selectedBuilding.floors}`}
            </div>
          </div>
          <div>
            <div className="text-[10px] text-slate-400 flex items-center justify-center gap-1">
              <MapPin className="w-3 h-3" />
              {text.stepRoom}
            </div>
            <div className="text-xs font-bold text-emerald-800 mt-0.5">
              {selectedRoomObj ? selectedRoomObj.room : "Холл"}
            </div>
          </div>
        </div>

        {selectedRoomObj && (
          <div className="text-[11px] bg-emerald-50/70 text-emerald-950 rounded-xl px-2.5 py-1.5 border border-emerald-200">
            <strong>{selectedRoomObj.room}:</strong>{" "}
            {lang === "ru" ? selectedRoomObj.purposeRu : selectedRoomObj.purposeKz} (
            {lang === "ru" ? selectedRoomObj.wingRu : selectedRoomObj.wingKz})
          </div>
        )}

        <ol className="space-y-1.5 pt-1">
          {(lang === "ru"
            ? selectedBuilding.routeStepsRu
            : selectedBuilding.routeStepsKz
          ).map((step, idx) => (
            <li key={idx} className="flex items-start gap-2 text-xs text-slate-700">
              <span className="w-4 h-4 rounded-full bg-[#0F4C3A] text-white text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                {idx + 1}
              </span>
              <span className="leading-snug">{step}</span>
            </li>
          ))}
        </ol>
      </div>
    </div>
  );
}
