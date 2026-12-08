import type { Metadata } from "next";
import "./globals.css";
import { AppProvider } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";

export const metadata: Metadata = {
  title: "Seifullin Campus — Цифровой кампус КазАТИУ",
  description:
    "Мобильное PWA-приложение и веб-кабинет оператора ЦОС НАО «КазАТИУ им. С. Сейфуллина»",
  manifest: "/manifest.json",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ru">
      <body className="antialiased">
        <AppProvider>
          <AppShell>{children}</AppShell>
        </AppProvider>
      </body>
    </html>
  );
}
