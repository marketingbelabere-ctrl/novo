import React, { useEffect, useState, useCallback } from "react";
import { api, currency } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import { Users, ShoppingBag, Wallet, TrendingUp, CircleAlert as AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function AdminHome() {
  const [d, setD] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    api.get("/dashboard/admin")
      .then(r => { setD(r.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar dashboard."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { load(); }, [load]);

  if (loading) return (
    <div className="space-y-8">
      <Skeleton className="h-12 w-64" />
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {[1,2,3,4].map(i => <Skeleton key={i} className="h-32 rounded-3xl" />)}
      </div>
      <Skeleton className="h-96 rounded-3xl" />
    </div>
  );

  if (error) return (
    <div className="grid place-items-center py-20">
      <div className="text-center">
        <AlertCircle className="h-12 w-12 text-red-400 mx-auto" />
        <p className="text-gray-500 mt-4">{error}</p>
        <Button onClick={load} variant="outline" className="mt-6 rounded-full">Tentar novamente</Button>
      </div>
    </div>
  );

  return (
    <div className="space-y-8" data-testid="admin-dashboard">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Administração</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Visão geral do mês</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Stat label="Berezetes ativas" value={d?.total_berezetes ?? 0} icon={Users} testid="admin-stat-berezetes" />
        <Stat label="Pedidos" value={d?.total_orders_month ?? 0} icon={ShoppingBag} testid="admin-stat-orders" />
        <Stat label="Vendas" value={currency(d?.total_sales_month || 0)} icon={TrendingUp} accent testid="admin-stat-sales" />
        <Stat label="Comissões" value={currency(d?.total_commission_month || 0)} icon={Wallet} testid="admin-stat-commissions" />
      </div>

      <Card className="rounded-3xl border-gray-100 p-6">
        <h3 className="font-display text-2xl font-bold text-gray-900">Top Berezetes do mês</h3>
        <div className="mt-6 space-y-3">
          {(d?.top_berezetes || []).map((t, i) => (
            <div key={t.berezete_id} className="flex items-center gap-4 p-4 rounded-2xl bg-lavender-50/60" data-testid={`top-berezete-${i}`}>
              <div className="font-display font-bold text-lg text-gray-500 w-8">#{i+1}</div>
              <Avatar className="h-10 w-10"><AvatarImage src={t.photo_url} /><AvatarFallback>{t.name?.[0]}</AvatarFallback></Avatar>
              <div className="flex-1">
                <div className="font-semibold text-gray-900">{t.name}</div>
                <div className="text-xs text-gray-500">{t.coupon} · {t.orders} pedidos</div>
              </div>
              <div className="font-display font-bold text-gray-900">{currency(t.sales)}</div>
            </div>
          ))}
          {(!d?.top_berezetes || d.top_berezetes.length === 0) && <div className="text-gray-500 text-center py-8">Sem dados ainda</div>}
        </div>
      </Card>
    </div>
  );
}

function Stat({ label, value, icon: Icon, accent, testid }) {
  return (
    <Card className="rounded-3xl border-gray-100 p-6 card-lift" style={accent ? { backgroundColor: "#FDF0A6" } : {}} data-testid={testid}>
      <div className="flex items-center justify-between">
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-600">{label}</div>
        <Icon className="h-5 w-5 text-gray-700" strokeWidth={1.75} />
      </div>
      <div className="font-display text-3xl font-bold text-gray-900 mt-3">{value}</div>
    </Card>
  );
}
