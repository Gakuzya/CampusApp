export type Language = "ru" | "kz";
export type UserRole = "student" | "operator" | null;
export type MobileTab = "schedule" | "notifications" | "map" | "cos";
export type NotificationCategory = "study" | "cos" | "events";
export type RequestStatus = "accepted" | "in_progress" | "ready";
export type RequestType =
  | "study_cert"
  | "transcript"
  | "retake"
  | "clearance";

export interface StudentProfile {
  id: string;
  iin: string;
  fullNameRu: string;
  fullNameKz: string;
  group: string;
  facultyRu: string;
  facultyKz: string;
  programRu: string;
  programKz: string;
  course: number;
  gpa: number;
  advisor: string;
}

export interface ScheduleItem {
  id: string;
  day: "mon" | "tue" | "wed" | "thu" | "fri" | "sat";
  time: string;
  oldTime?: string;
  subjectRu: string;
  subjectKz: string;
  typeRu: "Лекция" | "Практика" | "Лабораторная";
  typeKz: "Дәріс" | "Тәжірибе" | "Зертханалық";
  buildingId: string;
  buildingRu: string;
  buildingKz: string;
  room: string;
  oldRoom?: string;
  lecturer: string;
  rescheduled?: boolean;
  rescheduleNoteRu?: string;
  rescheduleNoteKz?: string;
}

export interface NotificationItem {
  id: string;
  category: NotificationCategory;
  titleRu: string;
  titleKz: string;
  bodyRu: string;
  bodyKz: string;
  sender: string;
  targetGroup: string;
  createdAt: string;
  read: boolean;
}

export interface CampusBuilding {
  id: string;
  code: string;
  nameRu: string;
  nameKz: string;
  shortRu: string;
  shortKz: string;
  floors: number;
  addressNoteRu: string;
  addressNoteKz: string;
  x: number;
  y: number;
  w: number;
  h: number;
  color: string;
  routeStepsRu: string[];
  routeStepsKz: string[];
  walkMeters: number;
  walkMinutes: number;
}

export interface CampusRoom {
  room: string;
  buildingId: string;
  floor: number;
  purposeRu: string;
  purposeKz: string;
  wingRu: string;
  wingKz: string;
}

export interface CosRequest {
  id: string;
  docNumber: string;
  studentName: string;
  studentIin: string;
  studentGroup: string;
  type: RequestType;
  comment: string;
  status: RequestStatus;
  createdAt: string;
  updatedAt: string;
  operatorNote?: string;
}

export interface PersistedState {
  requests: CosRequest[];
  notifications: NotificationItem[];
  updatedAt: string;
}
