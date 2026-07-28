import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, currency } from "@/lib/api";
import { useAuth } from "@/contexts/AuthContext";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { Copy, Share2, TrendingUp, ShoppingBag, Wallet, Ticket, ArrowUpRight, CircleAlert as AlertCircle, Loader as Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function Dashboard() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const nav = useNavigate();

  useEffect(() => {
    api.get("/dashboard/berezete")
      .then(r => { setData(r.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar o painel."))
      .finally(() => setLoading(false));
  }, []);

  const copyCoupon = () => {
    navigator.clipboard.writeText(user.coupon);
    toast.success("Cupom copiado!");
  };

  const shareCoupon = async () => {
    const text = `Use meu cupom ${user.coupon} na Bela Berê Cosméticos!`;
    if (navigator.share) {
      try { await navigator.share({ title: "Cupom Bela Berê", text }); }
      catch (e) { if (e.name !== "AbortError") console.error("Share failed:", e.message); }
    } else {
      navigator.clipboard.writeText(text);
      toast.success("Texto copiado!");
    }
  };

  if (loading) return <DashboardSkeleton />;
  if (error) return <ErrorState message={error} onRetry={() => { setLoading(true); setError(""); window.location.reload(); }} />;

  const stats = data?.stats || { sales_month: 0, commission_month: 0, orders_month: 0 };

  return (
    <div className="space-y-8" data-testid="berezete-dashboard">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Painel</div>
        <h1 className="font-display text-4xl sm:text-5xl font-bold tracking-tight text-gray-900 mt-1">
          Seu mês em movimento
        </h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard label="Vendas do mês" value={currency(stats.sales_month)} icon={ShoppingBag} testid="stat-sales" />
        <StatCard label="Comissões do mês" value={currency(stats.commission_month)} icon={Wallet} accent testid="stat-commission" />
        <StatCard label="Pedidos" value={stats.orders_month} icon={TrendingUp} testid="stat-orders" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-1 rounded-3xl border-gray-100 p-8 fade-up" style={{ backgroundColor: "#FDF0A6" }} data-testid="coupon-card">
          <div className="flex items-center gap-2 text-gray-800">
            <Ticket className="h-5 w-5" strokeWidth={1.75} />
            <span className="text-xs uppercase tracking-[0.24em] font-bold">Seu cupom</span>
          </div>
          <div className="dashed-coupon mt-6 py-6 px-4 text-center">
            <div className="font-display text-4xl font-bold text-gray-900 tracking-widest" data-testid="coupon-code">{user.coupon}</div>
            <div className="text-sm text-gray-700 mt-2">Comissão: <b>{user.commission_pct}%</b></div>
          </div>
          <div className="flex gap-2 mt-6">
            <Button onClick={copyCoupon} data-testid="copy-coupon-btn" className="flex-1 rounded-full bg-gray-900 hover:bg-gray-800 text-white press">
              <Copy className="h-4 w-4 mr-2" /> Copiar
            </Button>
            <Button onClick={shareCoupon} data-testid="share-coupon-btn" variant="outline" className="flex-1 rounded-full bg-white border-gray-900 press">
              <Share2 className="h-4 w-4 mr-2" /> Compartilhar
            </Button>
          </div>
        </Card>

        <Card className="lg:col-span-2 rounded-3xl border-gray-100 p-6 fade-up stagger-1" data-testid="chart-card">
          <div className="flex items-center justify-between mb-4">
            <div>
              <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Últimos 30 dias</div>
              <h3 className="font-display text-2xl font-bold text-gray-900 mt-1">Evolução de vendas</h3>
            </div>
            <Button variant="ghost" size="sm" onClick={() => nav("/orders")} className="rounded-full">
              Ver pedidos <ArrowUpRight className="h-4 w-4 ml-1" />
            </Button>
          </div>
          <div className="h-64">
            {data?.daily?.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.daily}>
                  <defs>
                    <linearGradient id="salesG" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#C8B6FF" stopOpacity={0.55} />
                      <stop offset="100%" stopColor="#C8B6FF" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#F0F0F5" />
                  <XAxis dataKey="date" tick={{ fill: "#6B7280", fontSize: 12 }} tickFormatter={(v) => v.slice(5)} />
                  <YAxis tick={{ fill: "#6B7280", fontSize: 12 }} tickFormatter={(v) => `R$${v}`} />
                  <Tooltip formatter={(v) => currency(v)} labelStyle={{ color: "#1A1A1A" }} contentStyle={{ borderRadius: 12, border: "1px solid #E5E7EB" }} />
                  <Area type="monotone" dataKey="sales" stroke="#B39DDB" strokeWidth={3} fill="url(#salesG)" />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full grid place-items-center text-gray-400 text-sm">Sem vendas nos últimos 30 dias ainda.</div>
            )}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <QuickAction label="Ver pedidos" onClick={() => nav("/orders")} testid="qa-orders" />
        <QuickAction label="Materiais" onClick={() => nav("/materials")} testid="qa-materials" />
        <QuickAction label="Campanhas" onClick={() => nav("/campaigns")} testid="qa-campaigns" />
        <QuickAction label="Ranking" onClick={() => nav("/ranking")} testid="qa-ranking" />
      </div>
    </div>
  );
}

function StatCard({ label, value, icon: Icon, accent, testid }) {
  return (
    <Card className="rounded-3xl border-gray-100 p-6 card-lift fade-up" style={accent ? { backgroundColor: "#EAE0FF" } : {}} data-testid={testid}>
      <div className="flex items-center justify-between">
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-600">{label}</div>
        <div className="h-10 w-10 rounded-2xl bg-white/70 grid place-items-center">
          <Icon className="h-5 w-5 text-gray-800" strokeWidth={1.75} />
        </div>
      </div>
      <div className="font-display text-4xl font-bold text-gray-900 mt-4 tracking-tight">{value}</div>
    </Card>
  );
}

function QuickAction({ label, onClick, testid }) {
  return (
    <button onClick={onClick} data-testid={testid} className="p-5 rounded-2xl bg-white border border-gray-100 text-left hover:border-lavender-300 card-lift press">
      <div className="font-display font-semibold text-gray-900">{label}</div>
      <div className="text-xs text-gray-500 mt-1">Abrir</div>
    </button>
  );
}

function DashboardSkeleton() {
  return (
    <div className="space-y-8">
      <div>
        <Skeleton className="h-4 w-20" />
        <Skeleton className="h-12 w-64 mt-2" />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {[1, 2, 3].map(i => <Skeleton key={i} className="h-32 rounded-3xl" />)}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Skeleton className="h-72 rounded-3xl" />
        <Skeleton className="h-72 rounded-3xl lg:col-span-2" />
      </div>
    </div>
  );
}

function ErrorState({ message, onRetry }) {
  return (
    <div className="grid place-items-center py-20">
      <div className="text-center max-w-md">
        <AlertCircle className="h-12 w-12 text-red-400 mx-auto" />
        <p className="text-gray-600 mt-4">{message}</p>
        <Button onClick={onRetry} variant="outline" className="mt-6 rounded-full">Tentar novamente</Button>
      </div>
    </div>
  );
}
