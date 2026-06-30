"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import { API_BASE_URL, getAuthToken } from "@/lib/api";

export default function AssistantPage() {
  const [intent, setIntent] = useState("");
  const [status, setStatus] = useState("");
  const [draft, setDraft] = useState<any>(null);
  const [isProcessing, setIsProcessing] = useState(false);

  useEffect(() => {
    const searchParams = new URLSearchParams(window.location.search);
    const intentParam = searchParams.get("intent");
    if (intentParam) {
      setIntent(intentParam);
      // Clean up the URL to look nice without refreshing
      window.history.replaceState({}, '', '/assistant');
    }
  }, []);

  const handleRun = async () => {
    setIsProcessing(true);
    setStatus("Starting workflow...");
    setDraft(null);
    
    try {
      const response = await fetch(`${API_BASE_URL}/workflow/run`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${getAuthToken()}`
        },
        body: JSON.stringify({ intent })
      });

      if (!response.body) throw new Error("No response body");
      
      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value);
        const lines = chunk.split("\n");
        
        let currentEvent = "";
        
        for (const line of lines) {
          if (line.startsWith("event: ")) {
            currentEvent = line.replace("event: ", "").trim();
          } else if (line.startsWith("data: ")) {
            const dataStr = line.replace("data: ", "").trim();
            if (dataStr) {
              const data = JSON.parse(dataStr);
              
              if (currentEvent === "update") {
                setStatus(`Agent '${data.node}' completed its task.`);
              } else if (currentEvent === "waiting_approval") {
                setStatus("Awaiting your approval...");
                setDraft(data.draft);
                setIsProcessing(false);
              } else if (currentEvent === "done") {
                setStatus("Workflow finished.");
                setIsProcessing(false);
              } else if (currentEvent === "error") {
                setStatus(`Error: ${data.detail}`);
                setIsProcessing(false);
              }
            }
          }
        }
      }
    } catch (err: any) {
      setStatus(`Error: ${err.message}`);
      setIsProcessing(false);
    }
  };

  const handleSend = async () => {
    try {
      setStatus("Sending email via Gmail MCP...");
      const res = await fetch(`${API_BASE_URL}/emails/send`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${getAuthToken()}`
        },
        body: JSON.stringify(draft)
      });
      if (!res.ok) throw new Error("Failed to send email");
      setStatus("Email sent successfully!");
      setDraft(null);
    } catch(err: any) {
      setStatus(`Send Error: ${err.message}`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800">
      <div className="max-w-4xl mx-auto px-6 py-12">
        <header className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-indigo-600 tracking-tight">
              AI Assistant
            </h1>
            <p className="text-slate-500 mt-1">Multi-Agent LangGraph Workflow</p>
          </div>
          <Link href="/dashboard" className="px-5 py-2 text-sm font-semibold text-slate-600 bg-white border border-slate-200 rounded-full hover:bg-slate-100 transition-colors shadow-sm">
            ← Dashboard
          </Link>
        </header>

        <div className="bg-white rounded-3xl shadow-xl shadow-slate-200/50 p-8 border border-slate-100 mb-8">
          <label className="block text-sm font-bold text-slate-700 uppercase tracking-wide mb-3">
            What would you like me to do?
          </label>
          <textarea 
            className="w-full p-4 bg-slate-50 border border-slate-200 rounded-2xl h-32 focus:ring-4 focus:ring-purple-500/20 focus:border-purple-500 transition-all outline-none resize-none"
            placeholder="e.g. Write an email to Rahul regarding the Q3 presentation tomorrow..."
            value={intent}
            onChange={(e) => setIntent(e.target.value)}
          />
          
          <div className="mt-6 flex items-center justify-between">
            <div className="flex items-center gap-3">
              {isProcessing && (
                <div className="w-5 h-5 border-2 border-purple-200 border-t-purple-600 rounded-full animate-spin"></div>
              )}
              {status && (
                <span className="text-sm font-medium text-purple-600">{status}</span>
              )}
            </div>
            <button 
              onClick={handleRun}
              disabled={isProcessing}
              className={`px-8 py-3 font-bold text-white rounded-full transition-all shadow-md ${
                isProcessing 
                  ? 'bg-purple-400 cursor-not-allowed' 
                  : 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:shadow-lg hover:-translate-y-0.5'
              }`}
            >
              {isProcessing ? "Processing..." : "Run Workflow"}
            </button>
          </div>
        </div>

        {/* Draft Editor Section */}
        {draft && (
          <div className="bg-white rounded-3xl shadow-xl shadow-green-100 p-8 border border-green-100 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="flex items-center justify-between mb-6 border-b border-slate-100 pb-4">
              <h3 className="text-lg font-extrabold text-green-700 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                Human Approval Required
              </h3>
            </div>
            
            <div className="space-y-5">
              <div>
                <label className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-2">To</label>
                <input 
                  type="text" 
                  value={draft.to || ""} 
                  onChange={(e) => setDraft({...draft, to: e.target.value})}
                  className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-green-500/20 focus:border-green-500 outline-none transition-all"
                />
              </div>
              <div>
                <label className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-2">Subject</label>
                <input 
                  type="text" 
                  value={draft.subject || ""} 
                  onChange={(e) => setDraft({...draft, subject: e.target.value})}
                  className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-green-500/20 focus:border-green-500 outline-none transition-all font-medium"
                />
              </div>
              <div>
                <label className="text-xs font-bold text-slate-500 uppercase tracking-wider block mb-2">Message Body</label>
                <textarea 
                  value={draft.body || ""} 
                  onChange={(e) => setDraft({...draft, body: e.target.value})}
                  className="w-full p-4 bg-slate-50 border border-slate-200 rounded-xl h-64 focus:ring-2 focus:ring-green-500/20 focus:border-green-500 outline-none transition-all resize-none leading-relaxed"
                />
              </div>
            </div>

            <div className="mt-8 flex gap-4 pt-6 border-t border-slate-100">
              <button 
                onClick={handleSend} 
                className="flex-1 py-3.5 bg-green-600 text-white font-bold rounded-xl hover:bg-green-700 shadow-lg shadow-green-200 hover:-translate-y-0.5 transition-all"
              >
                Approve & Send Email
              </button>
              <button 
                onClick={() => setDraft(null)} 
                className="px-8 py-3.5 bg-white text-rose-600 border border-rose-200 font-bold rounded-xl hover:bg-rose-50 transition-all"
              >
                Reject
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
