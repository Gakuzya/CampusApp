import { NextRequest, NextResponse } from "next/server";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { DEMO_STUDENT, SEED_STATE } from "@/lib/campus-data";
import {
  CosRequest,
  NotificationCategory,
  NotificationItem,
  PersistedState,
  RequestStatus,
  RequestType,
} from "@/lib/types";

const DATA_DIR = path.join(os.tmpdir(), "seifullin-campus-data");
const DB_FILE = path.join(DATA_DIR, "db.json");

const STATUS_RU: Record<RequestStatus, string> = {
  accepted: "Принято",
  in_progress: "В работе",
  ready: "Готово",
};

const STATUS_KZ: Record<RequestStatus, string> = {
  accepted: "Қабылданды",
  in_progress: "Орындалуда",
  ready: "Дайын",
};

const TYPE_RU: Record<RequestType, string> = {
  study_cert: "Справка с места учёбы",
  transcript: "Транскрипт",
  retake: "Заявление на пересдачу",
  clearance: "Обходной лист",
};

const TYPE_KZ: Record<RequestType, string> = {
  study_cert: "Оқу орнынан анықтама",
  transcript: "Транскрипт",
  retake: "Қайта тапсыруға өтініш",
  clearance: "Айналып өту парағы",
};

async function readDb(): Promise<PersistedState> {
  try {
    const raw = await fs.readFile(DB_FILE, "utf-8");
    return JSON.parse(raw) as PersistedState;
  } catch {
    await fs.mkdir(DATA_DIR, { recursive: true });
    await fs.writeFile(DB_FILE, JSON.stringify(SEED_STATE, null, 2), "utf-8");
    return structuredClone(SEED_STATE);
  }
}

async function writeDb(state: PersistedState): Promise<PersistedState> {
  state.updatedAt = new Date().toISOString();
  await fs.mkdir(DATA_DIR, { recursive: true });
  await fs.writeFile(DB_FILE, JSON.stringify(state, null, 2), "utf-8");
  return state;
}

export async function GET() {
  const state = await readDb();
  return NextResponse.json(state);
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const action = String(body?.action || "");
    const state = await readDb();
    const now = new Date().toISOString();

    if (action === "create_request") {
      const reqType = (body.type || "study_cert") as RequestType;
      const comment = String(body.comment || "").trim() || "Для предъявления по месту требования";
      const seq = 162 + state.requests.length;
      const newReq: CosRequest = {
        id: `REQ-2026-0${seq}`,
        docNumber: `№ 05-14/2026-0${800 + seq}`,
        studentName: String(body.studentName || DEMO_STUDENT.fullNameRu),
        studentIin: String(body.studentIin || DEMO_STUDENT.iin),
        studentGroup: String(body.studentGroup || DEMO_STUDENT.group),
        type: reqType,
        comment,
        status: "accepted",
        createdAt: now,
        updatedAt: now,
        operatorNote: "Заявка зарегистрирована в ЦОС КазАТИУ.",
      };
      state.requests = [newReq, ...state.requests];

      const notif: NotificationItem = {
        id: `notif-${Date.now()}`,
        category: "cos",
        titleRu: `Обращение ${newReq.id} принято в ЦОС`,
        titleKz: `${newReq.id} өтінімі СҚКО-да қабылданды`,
        bodyRu: `Ваша заявка «${TYPE_RU[reqType]}» зарегистрирована со статусом «Принято».`,
        bodyKz: `Сіздің «${TYPE_KZ[reqType]}» өтініміңіз «Қабылданды» мәртебесімен тіркелді.`,
        sender: "ЦОС КазАТИУ",
        targetGroup: newReq.studentGroup,
        createdAt: now,
        read: false,
      };
      state.notifications = [notif, ...state.notifications];

      const saved = await writeDb(state);
      return NextResponse.json({ ok: true, state: saved, createdRequest: newReq });
    }

    if (action === "update_request_status") {
      const requestId = String(body.id || "");
      const status = body.status as RequestStatus;
      const operatorNote = typeof body.operatorNote === "string" ? body.operatorNote : undefined;

      const idx = state.requests.findIndex((r) => r.id === requestId);
      if (idx === -1) {
        return NextResponse.json({ ok: false, error: "Request not found" }, { status: 404 });
      }

      const prev = state.requests[idx];
      state.requests[idx] = {
        ...prev,
        status,
        updatedAt: now,
        operatorNote:
          operatorNote ??
          (status === "ready"
            ? "Подписано ЭЦП ЦОС. Справка с QR-кодом доступна для скачивания."
            : status === "in_progress"
              ? "Обрабатывается специалистом ЦОС (окно №3)."
              : "Принято в работу."),
      };

      const notif: NotificationItem = {
        id: `notif-${Date.now()}`,
        category: "cos",
        titleRu: `Статус заявки ${prev.id}: ${STATUS_RU[status]}`,
        titleKz: `${prev.id} өтінім мәртебесі: ${STATUS_KZ[status]}`,
        bodyRu:
          status === "ready"
            ? `Документ «${TYPE_RU[prev.type]}» готов! Скачайте PDF-справку с QR-кодом в разделе ЦОС.`
            : `Статус вашего обращения «${TYPE_RU[prev.type]}» обновлён оператором ЦОС на «${STATUS_RU[status]}».`,
        bodyKz:
          status === "ready"
            ? `«${TYPE_KZ[prev.type]}» құжаты дайын! СҚКО бөлімінен QR-коды бар PDF-анықтаманы жүктеңіз.`
            : `Сіздің «${TYPE_KZ[prev.type]}» өтініміңіздің мәртебесі «${STATUS_KZ[status]}» болып жаңартылды.`,
        sender: "ЦОС (Оператор, окно №3)",
        targetGroup: prev.studentGroup,
        createdAt: now,
        read: false,
      };
      state.notifications = [notif, ...state.notifications];

      const saved = await writeDb(state);
      return NextResponse.json({ ok: true, state: saved });
    }

    if (action === "send_push") {
      const targetGroup = String(body.targetGroup || "05-057-23-14");
      const category = (body.category || "study") as NotificationCategory;
      const titleRu = String(body.titleRu || "").trim();
      const bodyRu = String(body.bodyRu || "").trim();
      const titleKz = String(body.titleKz || titleRu).trim();
      const bodyKz = String(body.bodyKz || bodyRu).trim();

      if (!titleRu || !bodyRu) {
        return NextResponse.json({ ok: false, error: "Title and body are required" }, { status: 400 });
      }

      const notif: NotificationItem = {
        id: `notif-${Date.now()}`,
        category,
        titleRu,
        titleKz,
        bodyRu,
        bodyKz,
        sender: "Оператор ЦОС • Push-центр",
        targetGroup,
        createdAt: now,
        read: false,
      };
      state.notifications = [notif, ...state.notifications];

      const saved = await writeDb(state);
      return NextResponse.json({ ok: true, state: saved, notification: notif });
    }

    if (action === "mark_notification_read") {
      const notifId = String(body.id || "");
      state.notifications = state.notifications.map((n) =>
        n.id === notifId ? { ...n, read: true } : n
      );
      const saved = await writeDb(state);
      return NextResponse.json({ ok: true, state: saved });
    }

    if (action === "mark_all_read") {
      state.notifications = state.notifications.map((n) => ({ ...n, read: true }));
      const saved = await writeDb(state);
      return NextResponse.json({ ok: true, state: saved });
    }

    if (action === "reset_demo") {
      const resetState = structuredClone(SEED_STATE);
      const saved = await writeDb(resetState);
      return NextResponse.json({ ok: true, state: saved });
    }

    return NextResponse.json({ ok: false, error: "Unknown action" }, { status: 400 });
  } catch (err) {
    return NextResponse.json(
      { ok: false, error: err instanceof Error ? err.message : "Server error" },
      { status: 500 }
    );
  }
}
