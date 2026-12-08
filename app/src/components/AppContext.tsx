"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { SEED_STATE } from "@/lib/campus-data";
import {
  CosRequest,
  Language,
  MobileTab,
  NotificationCategory,
  NotificationItem,
  PersistedState,
  RequestStatus,
  RequestType,
  UserRole,
} from "@/lib/types";

const OFFLINE_CACHE_KEY = "seifullin_campus_offline_cache_v1";
const ROLE_STORAGE_KEY = "seifullin_campus_role_v1";
const LANG_STORAGE_KEY = "seifullin_campus_lang_v1";

interface AppContextValue {
  lang: Language;
  setLang: (l: Language) => void;
  role: UserRole;
  setRole: (r: UserRole) => void;
  activeTab: MobileTab;
  setActiveTab: (t: MobileTab) => void;
  selectedRoomForMap: string | null;
  setSelectedRoomForMap: (r: string | null) => void;
  offlineSimulated: boolean;
  setOfflineSimulated: (v: boolean) => void;
  requests: CosRequest[];
  notifications: NotificationItem[];
  updatedAt: string;
  isSyncing: boolean;
  refreshState: () => Promise<void>;
  createRequest: (type: RequestType, comment: string) => Promise<void>;
  updateRequestStatus: (id: string, status: RequestStatus, operatorNote?: string) => Promise<void>;
  sendPush: (payload: {
    targetGroup: string;
    category: NotificationCategory;
    titleRu: string;
    bodyRu: string;
  }) => Promise<void>;
  markNotificationRead: (id: string) => Promise<void>;
  markAllNotificationsRead: () => Promise<void>;
  resetDemo: () => Promise<void>;
}

const AppContext = createContext<AppContextValue | null>(null);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Language>("ru");
  const [role, setRoleState] = useState<UserRole>(null);
  const [activeTab, setActiveTab] = useState<MobileTab>("schedule");
  const [selectedRoomForMap, setSelectedRoomForMap] = useState<string | null>(null);
  const [offlineSimulated, setOfflineSimulated] = useState(false);
  const [state, setState] = useState<PersistedState>(SEED_STATE);
  const [isSyncing, setIsSyncing] = useState(false);

  const persistCache = useCallback((next: PersistedState) => {
    try {
      localStorage.setItem(OFFLINE_CACHE_KEY, JSON.stringify(next));
    } catch {
      // ignore quota errors
    }
  }, []);

  const broadcastSync = useCallback(() => {
    try {
      const ch = new BroadcastChannel("seifullin-campus-sync");
      ch.postMessage({ type: "refresh" });
      ch.close();
    } catch {
      // ignore unsupported
    }
  }, []);

  const refreshState = useCallback(async () => {
    if (offlineSimulated) return;
    try {
      const res = await fetch("/api/state", { cache: "no-store" });
      if (!res.ok) return;
      const data = (await res.json()) as PersistedState;
      setState(data);
      persistCache(data);
    } catch {
      // fallback to localStorage cache
      try {
        const cached = localStorage.getItem(OFFLINE_CACHE_KEY);
        if (cached) setState(JSON.parse(cached) as PersistedState);
      } catch {
        // ignore
      }
    }
  }, [offlineSimulated, persistCache]);

  useEffect(() => {
    try {
      const savedLang = localStorage.getItem(LANG_STORAGE_KEY) as Language | null;
      if (savedLang === "ru" || savedLang === "kz") setLangState(savedLang);
      const savedRole = localStorage.getItem(ROLE_STORAGE_KEY) as UserRole | null;
      if (savedRole === "student" || savedRole === "operator") setRoleState(savedRole);
      const cached = localStorage.getItem(OFFLINE_CACHE_KEY);
      if (cached) setState(JSON.parse(cached) as PersistedState);

      const params = new URLSearchParams(window.location.search);
      const demoParam = params.get("demo");
      const tabParam = params.get("tab") as MobileTab | null;
      if (demoParam === "student" || demoParam === "operator") {
        setRoleState(demoParam);
      }
      if (
        tabParam === "schedule" ||
        tabParam === "notifications" ||
        tabParam === "map" ||
        tabParam === "cos"
      ) {
        setActiveTab(tabParam);
      }
    } catch {
      // ignore
    }
    refreshState();
  }, [refreshState]);

  useEffect(() => {
    const timer = setInterval(() => {
      refreshState();
    }, 2500);

    let ch: BroadcastChannel | null = null;
    try {
      ch = new BroadcastChannel("seifullin-campus-sync");
      ch.onmessage = () => {
        refreshState();
      };
    } catch {
      // ignore
    }

    return () => {
      clearInterval(timer);
      if (ch) ch.close();
    };
  }, [refreshState]);

  const setLang = (l: Language) => {
    setLangState(l);
    try {
      localStorage.setItem(LANG_STORAGE_KEY, l);
    } catch {
      // ignore
    }
  };

  const setRole = (r: UserRole) => {
    setRoleState(r);
    try {
      if (r) localStorage.setItem(ROLE_STORAGE_KEY, r);
      else localStorage.removeItem(ROLE_STORAGE_KEY);
    } catch {
      // ignore
    }
  };

  const postAction = async (payload: Record<string, unknown>) => {
    setIsSyncing(true);
    try {
      const res = await fetch("/api/state", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const json = await res.json();
      if (json?.state) {
        setState(json.state as PersistedState);
        persistCache(json.state as PersistedState);
        broadcastSync();
      }
    } finally {
      setIsSyncing(false);
    }
  };

  const createRequest = async (type: RequestType, comment: string) => {
    await postAction({ action: "create_request", type, comment });
  };

  const updateRequestStatus = async (
    id: string,
    status: RequestStatus,
    operatorNote?: string
  ) => {
    await postAction({ action: "update_request_status", id, status, operatorNote });
  };

  const sendPush = async (payload: {
    targetGroup: string;
    category: NotificationCategory;
    titleRu: string;
    bodyRu: string;
  }) => {
    await postAction({ action: "send_push", ...payload });
  };

  const markNotificationRead = async (id: string) => {
    setState((prev) => ({
      ...prev,
      notifications: prev.notifications.map((n) => (n.id === id ? { ...n, read: true } : n)),
    }));
    await postAction({ action: "mark_notification_read", id });
  };

  const markAllNotificationsRead = async () => {
    setState((prev) => ({
      ...prev,
      notifications: prev.notifications.map((n) => ({ ...n, read: true })),
    }));
    await postAction({ action: "mark_all_read" });
  };

  const resetDemo = async () => {
    await postAction({ action: "reset_demo" });
  };

  return (
    <AppContext.Provider
      value={{
        lang,
        setLang,
        role,
        setRole,
        activeTab,
        setActiveTab,
        selectedRoomForMap,
        setSelectedRoomForMap,
        offlineSimulated,
        setOfflineSimulated,
        requests: state.requests,
        notifications: state.notifications,
        updatedAt: state.updatedAt,
        isSyncing,
        refreshState,
        createRequest,
        updateRequestStatus,
        sendPush,
        markNotificationRead,
        markAllNotificationsRead,
        resetDemo,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
