// Path: frontend/app/layout.tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { AuthProvider } from '../context/AuthContext';
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Career Consultant Bot",
  description: "Your AI-powered career advisor",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode; // Corrected from React.React-Node
}>) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gray-900`}>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}