"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { API_BASE_URL, getAuthToken } from "@/lib/api";

export default function InboxPage() {
  const [emails, setEmails] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchEmails = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/emails/inbox`, {
          headers: {
            "Authorization": `Bearer ${getAuthToken()}`
          }
        });
        if (!response.ok) throw new Error("Failed to load inbox");
        const data = await response.json();
        setEmails(data.emails || []);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchEmails();
  }, []);

  // Helper to extract name or email from the "From" header
  const getSenderName = (fromHeader: string) => {
    if (!fromHeader) return "Unknown Sender";
    const match = fromHeader.match(/^([^<]+)/);
    return match ? match[1].trim().replace(/"/g, "") : fromHeader;
  };

  const getInitials = (name: string) => {
    return name.substring(0, 2).toUpperCase();
  };

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-slate-200 selection:bg-indigo-500/30">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-16">
        
        {/* Header */}
        <header className="flex flex-col sm:flex-row sm:items-center justify-between mb-12 border-b border-white/10 pb-8 gap-4">
          <div>
            <h1 className="text-4xl font-black text-transparent bg-clip-text bg-gradient-to-br from-indigo-400 via-purple-400 to-pink-400 tracking-tight">
              Live Inbox
            </h1>
            <p className="text-slate-400 mt-2 font-medium">Synced securely via Gmail MCP</p>
          </div>
          <Link href="/dashboard" className="inline-flex items-center justify-center px-6 py-2.5 text-sm font-semibold text-white bg-white/5 border border-white/10 rounded-full hover:bg-white/10 hover:border-white/20 transition-all duration-300 shadow-xl backdrop-blur-md">
            <span className="mr-2">←</span> Dashboard
          </Link>
        </header>
        
        {/* State Management */}
        {isLoading ? (
          <div className="flex flex-col items-center justify-center py-32">
            <div className="relative w-16 h-16 flex items-center justify-center mb-6">
              <div className="absolute inset-0 rounded-full border-t-2 border-indigo-500 animate-spin"></div>
              <div className="absolute inset-2 rounded-full border-r-2 border-purple-500 animate-[spin_1.5s_linear_infinite_reverse]"></div>
              <div className="absolute inset-4 rounded-full border-b-2 border-pink-500 animate-spin"></div>
            </div>
            <p className="text-indigo-400 font-medium tracking-wide animate-pulse">Decrypting your inbox...</p>
          </div>
        ) : error ? (
          <div className="p-8 bg-red-500/10 backdrop-blur-xl border border-red-500/20 rounded-3xl flex items-start gap-4">
            <div className="w-12 h-12 rounded-full bg-red-500/20 flex items-center justify-center shrink-0">
              <span className="text-red-500 text-xl">!</span>
            </div>
            <div>
              <h3 className="text-red-400 font-bold text-lg mb-1">Connection Interrupted</h3>
              <p className="text-red-400/80 leading-relaxed">{error}</p>
            </div>
          </div>
        ) : emails.length === 0 ? (
          <div className="text-center py-32 bg-white/5 backdrop-blur-3xl rounded-[2.5rem] border border-white/10 shadow-2xl">
            <div className="w-20 h-20 mx-auto bg-white/5 rounded-full flex items-center justify-center mb-6">
              <span className="text-3xl">📭</span>
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Inbox Zero</h3>
            <p className="text-slate-400 font-medium max-w-sm mx-auto">You're all caught up! No recent emails found in your synchronized account.</p>
          </div>
        ) : (
          <div className="flex flex-col gap-5">
            {emails.map((email: any, index: number) => {
              const sender = getSenderName(email.from);
              const initials = getInitials(sender);
              
              return (
                <div 
                  key={email.id} 
                  className="group relative bg-[#111111] hover:bg-[#161616] backdrop-blur-xl p-6 sm:p-8 rounded-3xl shadow-lg hover:shadow-2xl hover:shadow-indigo-500/10 border border-white/5 hover:border-indigo-500/30 transition-all duration-500 flex flex-col sm:flex-row gap-6 cursor-pointer"
                  style={{
                    animation: `fadeInUp 0.5s ease-out ${index * 0.05}s both`
                  }}
                >
                  {/* Glowing edge effect */}
                  <div className="absolute inset-y-0 left-0 w-1 bg-gradient-to-b from-indigo-500 to-purple-500 rounded-l-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                  
                  {/* Avatar */}
                  <div className="shrink-0 flex items-start">
                    <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500/20 to-purple-500/20 border border-white/10 flex items-center justify-center text-indigo-300 font-black text-lg group-hover:scale-110 group-hover:from-indigo-500/40 group-hover:to-purple-500/40 transition-all duration-500 shadow-inner">
                      {initials}
                    </div>
                  </div>
                  
                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between gap-4 mb-2">
                      <h3 className="font-bold text-white truncate text-lg">{sender}</h3>
                    </div>
                    
                    <h2 className="text-base font-semibold text-slate-300 mb-3 truncate group-hover:text-indigo-400 transition-colors duration-300">
                      {email.subject || "No Subject"}
                    </h2>
                    
                    <p className="text-sm text-slate-500 leading-relaxed line-clamp-2 font-medium">
                      {email.snippet || "No preview available..."}
                    </p>
                  </div>
                  
                  {/* Actions / Status */}
                  <div className="shrink-0 flex sm:flex-col justify-end sm:justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                    <Link 
                      href={`/assistant?intent=${encodeURIComponent(`Reply to the email regarding "${email.subject || 'No Subject'}" from ${sender}`)}`}
                      className="px-5 py-2.5 rounded-full bg-white/5 hover:bg-indigo-500/20 text-white text-sm font-semibold border border-white/10 hover:border-indigo-500/50 transition-colors text-center"
                    >
                      Reply with AI
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <style dangerouslySetInnerHTML={{__html: `
        @keyframes fadeInUp {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}} />
    </div>
  );
}
