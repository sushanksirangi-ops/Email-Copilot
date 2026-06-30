"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { API_BASE_URL, getAuthToken } from "@/lib/api";

export default function DashboardPage() {
  const [stats, setStats] = useState({ emailsGenerated: 0, repliesSent: 0, draftsCreated: 0 });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/conversations/stats`, {
          headers: {
            "Authorization": `Bearer ${getAuthToken()}`
          }
        });
        if (response.ok) {
          const data = await response.json();
          setStats(data);
        }
      } catch (err) {
        console.error("Failed to fetch stats", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchStats();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 text-gray-800 font-sans">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <header className="flex items-center justify-between mb-12">
          <div>
            <h1 className="text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-purple-600 tracking-tight">
              AI Email Copilot
            </h1>
            <p className="text-gray-500 mt-2 font-medium">Your intelligent inbox assistant</p>
          </div>
          <div className="flex gap-4">
            <Link href="/inbox" className="px-6 py-2.5 text-sm font-semibold text-indigo-700 bg-white border border-indigo-100 rounded-full shadow-sm hover:shadow-md hover:bg-indigo-50 transition-all">
              View Inbox
            </Link>
            <Link href="/assistant" className="px-6 py-2.5 text-sm font-semibold text-white bg-gradient-to-r from-indigo-600 to-purple-600 rounded-full shadow-md shadow-indigo-200 hover:shadow-lg hover:-translate-y-0.5 transition-all">
              Open AI Assistant
            </Link>
          </div>
        </header>

        <main>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Stat Card 1 */}
            <div className="relative group bg-white/60 backdrop-blur-xl border border-white/40 p-8 rounded-3xl shadow-xl shadow-indigo-100/50 hover:-translate-y-1 transition-all duration-300">
              <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-purple-500/5 rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <h2 className="text-sm font-bold text-gray-400 uppercase tracking-wider mb-2">Total Drafts Generated</h2>
              <div className="flex items-baseline gap-2">
                <span className="text-6xl font-black text-gray-800 tracking-tighter">
                  {isLoading ? "-" : stats.emailsGenerated}
                </span>
                <span className="text-indigo-500 font-medium text-sm">emails</span>
              </div>
            </div>

            {/* Stat Card 2 */}
            <div className="relative group bg-white/60 backdrop-blur-xl border border-white/40 p-8 rounded-3xl shadow-xl shadow-purple-100/50 hover:-translate-y-1 transition-all duration-300">
              <div className="absolute inset-0 bg-gradient-to-br from-purple-500/5 to-pink-500/5 rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <h2 className="text-sm font-bold text-gray-400 uppercase tracking-wider mb-2">Replies Successfully Sent</h2>
              <div className="flex items-baseline gap-2">
                <span className="text-6xl font-black text-gray-800 tracking-tighter">
                  {isLoading ? "-" : stats.repliesSent}
                </span>
                <span className="text-purple-500 font-medium text-sm">sent</span>
              </div>
            </div>

            {/* Stat Card 3 */}
            <div className="relative group bg-white/60 backdrop-blur-xl border border-white/40 p-8 rounded-3xl shadow-xl shadow-pink-100/50 hover:-translate-y-1 transition-all duration-300">
               <div className="absolute inset-0 bg-gradient-to-br from-pink-500/5 to-rose-500/5 rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <h2 className="text-sm font-bold text-gray-400 uppercase tracking-wider mb-2">Pending Drafts</h2>
              <div className="flex items-baseline gap-2">
                <span className="text-6xl font-black text-gray-800 tracking-tighter">
                  {isLoading ? "-" : stats.draftsCreated}
                </span>
                <span className="text-pink-500 font-medium text-sm">awaiting</span>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
