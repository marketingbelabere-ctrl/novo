import React, { useEffect, useState, useCallback } from "react";
import { api, formatDate } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Megaphone, Gift, CalendarDays, CircleAlert as AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function Campaigns() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    api.get("/campaigns", { params: { active_only: true } })
      .then(r => { setRows(r.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar campanhas."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { load(); }, [load]);

  return (
    <div className="space-y-6" data-testid="campaigns-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Campanhas</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Ativas para você</h1>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {[1, 2].map(i => <Skeleton key={i} className="h-72 rounded-3xl" />)}
        </div>
      ) : error ? (
        <div className="grid place-items-center py-20">
          <div className="text-center">
            <AlertCircle className="h-12 w-12 text-red-400 mx-auto" />
            <p className="text-gray-500 mt-4">{error}</p>
            <Button onClick={load} variant="outline" className="mt-6 rounded-full">Tentar novamente</Button>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {rows.map((c, i) => (
            <Card key={c.id} className={`rounded-3xl border-gray-100 overflow-hidden card-lift fade-up stagger-${(i%5)+1}`} data-testid={`campaign-${c.id}`}>
              {c.banner_url && <img src={c.banner_url} alt="" className="w-full h-40 object-cover" />}
              <div className="p-6">
                <div className="flex items-center gap-2 text-gray-500 text-xs uppercase tracking-widest font-bold">
                  <Megaphone className="h-4 w-4" /> Campanha
                </div>
                <h3 className="font-display text-2xl font-bold text-gray-900 mt-2">{c.title}</h3>
                <p className="text-sm text-gray-600 mt-2 leading-relaxed">{c.description}</p>
                <div className="mt-4 flex flex-wrap gap-2">
                  {c.reward && <Badge className="bg-pastelYellow-200 text-gray-900 rounded-full"><Gift className="h-3 w-3 mr-1" />{c.reward}</Badge>}
                  <Badge variant="outline" className="rounded-full"><CalendarDays className="h-3 w-3 mr-1" />Até {formatDate(c.ends_at)}</Badge>
                </div>
              </div>
            </Card>
          ))}
          {rows.length === 0 && <div className="text-gray-500 col-span-2 text-center py-16">Nenhuma campanha ativa no momento.</div>}
        </div>
      )}
    </div>
  );
}
