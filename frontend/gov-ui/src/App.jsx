// import React, { useMemo, useState } from "react";
// import { motion } from "framer-motion";
// import { Search, Globe, ExternalLink, AlertTriangle, Loader2 } from "lucide-react";


// // --- UI-ONLY FRONTEND ---
// // This component provides a clean UI to:
// // 1) Choose a government website to search (multiple options)
// // 2) Enter a keyword (required)
// // 3) Choose pages & delay
// // 4) See results in a table
// //
// // Hook it up to your backend by implementing an endpoint like:
// //   GET /api/search?site=ftc&keyword=ceo&pages=5&delay=0.6
// // that returns JSON: { results: Array<{title:string; date?:string; url:string; where_found?:string; description?:string}> }

// const GOV_SITES = [
//   {
//     id: "ftc",
//     label: "FTC – Press Releases",
//     base: "https://www.ftc.gov/news-events/news/press-releases",
//     notes: "Supports pagination via ?page=N. Matches your current scraper.",
//   },
//   {
//     id: "doj",
//     label: "DOJ – Press Releases",
//     base: "https://www.justice.gov/news",
//   },
//   {
//     id: "fcc",
//     label: "FCC – Headlines / Releases",
//     base: "https://www.fcc.gov/news-events/headlines",
//   },
//   {
//     id: "cfpb",
//     label: "CFPB – Newsroom",
//     base: "https://www.consumerfinance.gov/about-us/newsroom/",
//   },
// ];

// function Label({ children }) {
//   return <label className="block text-sm font-medium text-gray-700 mb-1">{children}</label>;
// }

// function FieldHelp({ children }) {
//   return <p className="mt-1 text-xs text-gray-500">{children}</p>;
// }

// function Badge({ children }) {
//   return (
//     <span className="inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium bg-gray-100 text-gray-800">
//       {children}
//     </span>
//   );
// }

// function EmptyState({ keyword }) {
//   return (
//     <div className="w-full flex flex-col items-center justify-center p-10 text-center border border-dashed rounded-2xl">
//       <Globe className="w-8 h-8 mb-3" />
//       {/* <h3 className="text-base font-semibold">No results yet</h3> */}
//       {/* <p className="text-sm text-gray-600 mt-1">
//         {keyword ? (
//           <>No matches for “{keyword}”. Try a different keyword or increase pages.</>
//         ) : (
//           <>Enter a keyword and click Search to begin.</>
//         )}
//       </p> */}
//     </div>
//   );
// }

// export default function GovSiteKeywordFinder() {
//   const [siteId, setSiteId] = useState(GOV_SITES[0].id);
//   const [keyword, setKeyword] = useState("");
//   const [pages, setPages] = useState(5);
//   const [delay, setDelay] = useState(0.6);
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState(null);
//   const [results, setResults] = useState(null);

//   const selected = useMemo(() => GOV_SITES.find((s) => s.id === siteId), [siteId]);
//   const canSearch = keyword.trim().length > 0 && !loading;

//   async function handleSearch(e) {
//     e.preventDefault();
//     if (!canSearch) return;

//     setError(null);
//     setLoading(true);
//     setResults(null);

//     try {
//       // Mock data to simulate search results
//       await new Promise((r) => setTimeout(r, 900));
//       const mock = [
//         {
//           title: `Sample result including ${keyword}`,
//           date: "Oct 21, 2025",
//           url: selected.base,
//           where_found: "title",
//           description: "This is a placeholder item to demonstrate the UI layout.",
//         },
//       ];
//       setResults(mock);
//     } catch (err) {
//       setError(err?.message ?? "Unknown error");
//     } finally {
//       setLoading(false);
//     }
//   }

//   return (
//     <div className="min-h-screen bg-gray-50">
//       <header className="sticky top-0 z-10 backdrop-blur bg-white/70 border-b">
//         <div className="max-w-6xl mx-auto px-4 py-4 flex items-center gap-3">
//           <Globe className="w-6 h-6" />
//           <h1 className="text-xl font-semibold">Article Finder</h1>
//         </div>
//       </header>

//       <main className="max-w-6xl mx-auto px-4 py-6 grid gap-6">
//         <motion.section initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="bg-white rounded-2xl shadow-sm border p-4 md:p-6">
//           <form onSubmit={handleSearch} className="grid md:grid-cols-5 gap-4 items-end">
//             <div className="md:col-span-2">
//               <Label>Government Website</Label>
//               <select
//                 value={siteId}
//                 onChange={(e) => setSiteId(e.target.value)}
//                 className="w-full rounded-xl border-gray-300 focus:ring-2 focus:ring-black/20 focus:border-black/30"
//               >
//                 {GOV_SITES.map((s) => (
//                   <option key={s.id} value={s.id}>
//                     {s.label}
//                   </option>
//                 ))}
//               </select>
//               <FieldHelp>
//                 Base:{" "}
//                 <a className="underline" href={selected.base} target="_blank" rel="noreferrer">
//                   {selected.base}
//                 </a>
//               </FieldHelp>
//             </div>

//             <div className="md:col-span-2">
//               <Label>Keyword</Label>
//               <input
//                 type="text"
//                 value={keyword}
//                 onChange={(e) => setKeyword(e.target.value)}
//                 placeholder="e.g., privacy, antitrust, CEO"
//                 className="w-full rounded-xl border-gray-300 focus:ring-2 focus:ring-black/20 focus:border-black/30"
//                 required
//               />
//             </div>

//             <div className="grid grid-cols-2 gap-3 md:col-span-1">
//               <div>
//                 <Label>Pages</Label>
//                 <input
//                   type="number"
//                   min={1}
//                   max={50}
//                   value={pages}
//                   onChange={(e) => setPages(Number(e.target.value))}
//                   className="w-full rounded-xl border-gray-300 focus:ring-2 focus:ring-black/20 focus:border-black/30"
//                 />
//               </div>
              
//             </div>

//             <div className="md:col-span-5 flex gap-3">
//               <button
//                 type="submit"
//                 disabled={!canSearch}
//                 className="inline-flex items-center gap-2 rounded-xl px-4 py-2 bg-black text-white hover:bg-black/90 disabled:opacity-50"
//               >
//                 {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
//                 {loading ? "Searching…" : "Search"}
//               </button>
//               <button
//                 type="button"
//                 onClick={() => setResults(null)}
//                 className="inline-flex items-center gap-2 rounded-xl px-4 py-2 border hover:bg-gray-50"
//               >
//                 Clear
//               </button>
//             </div>
//           </form>
//         </motion.section>

//         <motion.section initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="bg-white rounded-2xl shadow-sm border p-4 md:p-6">
//           <div className="flex items-center justify-between mb-4">
//             <h2 className="text-lg font-semibold">Results</h2>
//             {results && <span className="text-sm text-gray-500">{results.length} match{results.length === 1 ? "" : "es"}</span>}
//           </div>

//           {!results || results.length === 0 ? (
//             <EmptyState keyword={results ? keyword : undefined} />
//           ) : (
//             <div className="overflow-x-auto">
//               <table className="min-w-full text-sm">
//                 <thead>
//                   <tr className="text-left text-gray-600 border-b">
//                     <th className="py-2 pr-4">Title</th>
//                     <th className="py-2 pr-4">Date</th>
//                     <th className="py-2 pr-4">Where</th>
//                     <th className="py-2 pr-4">Description</th>
//                     <th className="py-2">Link</th>
//                   </tr>
//                 </thead>
//                 <tbody>
//                   {results.map((r, idx) => (
//                     <tr key={idx} className="border-b last:border-0 align-top">
//                       <td className="py-3 pr-4 max-w-xl">
//                         <div className="font-medium leading-5">{r.title}</div>
//                       </td>
//                       <td className="py-3 pr-4 whitespace-nowrap text-gray-600">{r.date || "—"}</td>
//                       <td className="py-3 pr-4">{r.where_found ? <Badge>{r.where_found}</Badge> : <span className="text-gray-400">—</span>}</td>
//                       <td className="py-3 pr-4 max-w-xl">
//                         <div className="text-gray-700 line-clamp-3">{r.description || ""}</div>
//                       </td>
//                       <td className="py-3">
//                         <a
//                           href={r.url}
//                           target="_blank"
//                           rel="noreferrer"
//                           className="inline-flex items-center gap-1 text-blue-600 hover:underline"
//                         >
//                           Open <ExternalLink className="w-3.5 h-3.5" />
//                         </a>
//                       </td>
//                     </tr>
//                   ))}
//                 </tbody>
//               </table>
//             </div>
//           )}
//         </motion.section>
//       </main>

     
//     </div>
//   );
// }
import React, { useMemo, useState } from "react";

// ---- Config: add/remove sites here ----
const GOV_SITES = [
  {
    id: "ftc",
    label: "FTC – Press Releases",
    base: "https://www.ftc.gov/news-events/news/press-releases",
    notes: "Supports pagination via ?page=N. Matches your current scraper.",
  },
  { id: "doj", label: "DOJ – Press Releases", base: "https://www.justice.gov/news" },
  { id: "fcc", label: "FCC – Headlines / Releases", base: "https://www.fcc.gov/news-events/headlines" },
  { id: "cfpb", label: "CFPB – Newsroom", base: "https://www.consumerfinance.gov/about-us/newsroom/" },
];

// ---- Simple helpers (no icon components) ----
function Label({ children }) {
  return <label style={{ display: "block", fontSize: 14, fontWeight: 600, marginBottom: 6 }}>{children}</label>;
}

function FieldHelp({ children }) {
  return <p style={{ marginTop: 6, fontSize: 12, color: "#6b7280" }}>{children}</p>;
}

function Badge({ children }) {
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        borderRadius: 999,
        padding: "2px 8px",
        fontSize: 12,
        background: "#f3f4f6",
        color: "#1f2937",
      }}
    >
      {children}
    </span>
  );
}

function EmptyState({ keyword }) {
  return (
    <div
      style={{
        width: "100%",
        padding: 24,
        textAlign: "center",
        border: "1px dashed #e5e7eb",
        borderRadius: 16,
      }}
    >
      <h3 style={{ fontSize: 16, fontWeight: 600, margin: 0 }}>No results yet</h3>
      <p style={{ marginTop: 8, fontSize: 14, color: "#6b7280" }}>
        {keyword ? (
          <>No matches for “{keyword}”. Try a different keyword or increase pages.</>
        ) : (
          <>Enter a keyword and click Search to begin.</>
        )}
      </p>
    </div>
  );
}

export default function GovSiteKeywordFinder() {
  const [siteId, setSiteId] = useState(GOV_SITES[0].id);
  const [keyword, setKeyword] = useState("");
  const [pages, setPages] = useState(5);
  const [delay, setDelay] = useState(0.6);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const selected = useMemo(() => GOV_SITES.find((s) => s.id === siteId), [siteId]);
  const canSearch = keyword.trim().length > 0 && !loading;

  async function handleSearch(e) {
    e.preventDefault();
    if (!canSearch) return;

    setLoading(true);
    setResults(null);

    try {
      // Mock data to simulate search results
      await new Promise((r) => setTimeout(r, 600));
      const mock = [
        {
          title: `Sample result including ${keyword}`,
          date: "Oct 21, 2025",
          url: selected.base,
          where_found: "title",
          description: "This is a placeholder item to demonstrate the UI layout.",
        },
      ];
      setResults(mock);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ minHeight: "100vh", background: "#f9fafb" }}>
      {/* Header */}
      <header
        style={{
          position: "sticky",
          top: 0,
          zIndex: 10,
          background: "rgba(255,255,255,0.9)",
          backdropFilter: "blur(6px)",
          borderBottom: "1px solid #e5e7eb",
        }}
      >
        <div
          style={{
            maxWidth: 800,
            margin: "0 auto",
            padding: "16px 16px",
            textAlign: "center",
          }}
        >
          <h1 style={{ fontSize: 32, fontWeight: 700, margin: 0 }}>Article Finder</h1>
        </div>
      </header>

      {/* Main container (centered) */}
      <main style={{ maxWidth: 800, margin: "24px auto", padding: "0 16px" }}>
        {/* Controls card */}
        <section
          style={{
            background: "#fff",
            border: "1px solid #e5e7eb",
            borderRadius: 16,
            padding: 24,
            marginBottom: 24,
          }}
        >
          <form onSubmit={handleSearch}>
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr",
                gap: 16,
                justifyItems: "center",
                textAlign: "left",
              }}
            >
              {/* Government website */}
              <div style={{ width: "100%", maxWidth: 520 }}>
                <Label>Government Website</Label>
                <select
                  value={siteId}
                  onChange={(e) => setSiteId(e.target.value)}
                  style={{
                    width: "100%",
                    borderRadius: 12,
                    border: "1px solid #d1d5db",
                    padding: "8px 10px",
                    fontSize: 14,
                  }}
                >
                  {GOV_SITES.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.label}
                    </option>
                  ))}
                </select>
                <FieldHelp>
                  Base:{" "}
                  <a href={selected.base} target="_blank" rel="noreferrer" style={{ textDecoration: "underline" }}>
                    {selected.base}
                  </a>
                </FieldHelp>
              </div>

              {/* Keyword */}
              <div style={{ width: "100%", maxWidth: 520 }}>
                <Label>Keyword</Label>
                <input
                  type="text"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                  placeholder="e.g., privacy, antitrust, CEO"
                  required
                  style={{
                    width: "100%",
                    borderRadius: 12,
                    border: "1px solid #d1d5db",
                    padding: "8px 10px",
                    fontSize: 14,
                  }}
                />
              </div>

              {/* Pages & Delay */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 30, width: "100%", maxWidth: 520 }}>
                <div>
                  <Label>Pages</Label>
                  <input
                    type="number"
                    min={1}
                    max={50}
                    value={pages}
                    onChange={(e) => setPages(Number(e.target.value))}
                    style={{
                      width: "100%",
                      borderRadius: 12,
                      border: "1px solid #d1d5db",
                      padding: "8px 10px",
                      fontSize: 14,
                    }}
                  />
                </div>
                <div>
                  <Label>Delay (s)</Label>
                  <input
                    type="number"
                    step={0.1}
                    min={0}
                    max={5}
                    value={delay}
                    onChange={(e) => setDelay(Number(e.target.value))}
                    style={{
                      width: "100%",
                      borderRadius: 12,
                      border: "1px solid #d1d5db",
                      padding: "8px 10px",
                      fontSize: 14,
                    }}
                  />
                </div>
              </div>

              {/* Buttons */}
              <div style={{ display: "flex", gap: 10, justifyContent: "center", width: "100%" }}>
                <button
                  type="submit"
                  disabled={!canSearch}
                  style={{
                    border: "none",
                    borderRadius: 12,
                    padding: "10px 16px",
                    background: "#111827",
                    color: "#fff",
                    fontWeight: 600,
                    cursor: canSearch ? "pointer" : "not-allowed",
                    opacity: canSearch ? 1 : 0.5,
                  }}
                >
                  {loading ? "Searching…" : "Search"}
                </button>
                <button
                  type="button"
                  onClick={() => setResults(null)}
                  style={{
                    border: "1px solid #d1d5db",
                    borderRadius: 12,
                    padding: "10px 16px",
                    background: "#fff",
                    fontWeight: 600,
                    cursor: "pointer",
                  }}
                >
                  Clear
                </button>
              </div>
            </div>
          </form>
        </section>

        {/* Results */}
        <section
          style={{
            background: "#fff",
            border: "1px solid #e5e7eb",
            borderRadius: 16,
            padding: 24,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 12 }}>
            <h2 style={{ fontSize: 20, fontWeight: 700, margin: 0 }}>Results</h2>
            {results && (
              <span style={{ fontSize: 13, color: "#6b7280" }}>
                {results.length} match{results.length === 1 ? "" : "es"}
              </span>
            )}
          </div>

          {!results || results.length === 0 ? (
            <EmptyState keyword={results ? keyword : undefined} />
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table style={{ width: "100%", fontSize: 14, borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ color: "#4b5563", borderBottom: "1px solid #e5e7eb", textAlign: "left" }}>
                    <th style={{ padding: "8px 12px" }}>Title</th>
                    <th style={{ padding: "8px 12px" }}>Date</th>
                    <th style={{ padding: "8px 12px" }}>Where</th>
                    <th style={{ padding: "8px 12px" }}>Description</th>
                    <th style={{ padding: "8px 12px" }}>Link</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((r, idx) => (
                    <tr key={idx} style={{ borderBottom: "1px solid #e5e7eb", verticalAlign: "top" }}>
                      <td style={{ padding: "12px", maxWidth: 520 }}>
                        <div style={{ fontWeight: 600, lineHeight: 1.35 }}>{r.title}</div>
                      </td>
                      <td style={{ padding: "12px", whiteSpace: "nowrap", color: "#6b7280" }}>{r.date || "—"}</td>
                      <td style={{ padding: "12px" }}>{r.where_found ? <Badge>{r.where_found}</Badge> : <span style={{ color: "#9ca3af" }}>—</span>}</td>
                      <td style={{ padding: "12px", maxWidth: 520, color: "#374151" }}>{r.description || ""}</td>
                      <td style={{ padding: "12px" }}>
                        <a href={r.url} target="_blank" rel="noreferrer" style={{ color: "#2563eb", textDecoration: "underline" }}>
                          Open
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
