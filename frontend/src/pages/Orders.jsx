import React, { useCallback, useEffect, useState } from "react";
import { api, currency, formatDate } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Search, CircleAlert as AlertCircle, Loader as Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

const STATUS_COLORS = {
  confirmado: "bg-lavender-100 text-gray-900",
  processando: "bg-pastelYellow-100 text-gray-900",
  entregue: "bg-green-100 text-green-800",
  cancelado: "bg-red-100 text-red-800",
};

export default function Orders() {
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    const params = {};
    if (q) params.q = q;
    if (status !== "all") params.status = status;
    setLoading(true);
    api.get("/orders", { params })
      .then(r => { setRows(r.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar pedidos."))
      .finally(() => setLoading(false));
  }, [q, status]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    const t = setTimeout(load, 300);
    return () => clearTimeout(t);
  }, [load]);

  return (
    <div className="space-y-6" data-testid="orders-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Pedidos</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Todas as suas vendas</h1>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
          <Input
            value={q} onChange={(e) => setQ(e.target.value)}
            placeholder="Buscar por pedido, cliente ou cupom..."
            data-testid="orders-search"
            className="h-12 pl-11 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
          />
        </div>
        <Select value={status} onValueChange={setStatus}>
          <SelectTrigger className="h-12 w-full sm:w-56 rounded-xl bg-gray-50 border-transparent" data-testid="orders-status-filter">
            <SelectValue placeholder="Status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Todos os status</SelectItem>
            <SelectItem value="confirmado">Confirmado</SelectItem>
            <SelectItem value="processando">Processando</SelectItem>
            <SelectItem value="entregue">Entregue</SelectItem>
            <SelectItem value="cancelado">Cancelado</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <Card className="rounded-3xl border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-xs uppercase tracking-widest text-gray-500 font-bold text-left">
                <th className="px-6 py-4">Pedido</th>
                <th className="px-6 py-4">Cliente</th>
                <th className="px-6 py-4">Cupom</th>
                <th className="px-6 py-4">Data</th>
                <th className="px-6 py-4">Status</th>
                <th className="px-6 py-4 text-right">Total</th>
                <th className="px-6 py-4 text-right">Comissão</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i} className="border-t border-gray-100">
                    {Array.from({ length: 7 }).map((_, j) => (
                      <td key={j} className="px-6 py-4"><Skeleton className="h-6 w-full" /></td>
                    ))}
                  </tr>
                ))
              ) : error ? (
                <tr>
                  <td colSpan={7} className="text-center py-16">
                    <AlertCircle className="h-8 w-8 text-red-400 mx-auto" />
                    <p className="text-gray-500 mt-2">{error}</p>
                    <Button onClick={load} variant="outline" className="mt-4 rounded-full">Tentar novamente</Button>
                  </td>
                </tr>
              ) : (
                rows.map((o) => (
                  <tr key={o.id} className="border-t border-gray-100 hover:bg-lavender-50/50 transition-colors" data-testid={`order-row-${o.id}`}>
                    <td className="px-6 py-4 font-medium text-gray-900">#{o.order_number}</td>
                    <td className="px-6 py-4 text-gray-700">{o.customer_name}</td>
                    <td className="px-6 py-4 text-gray-700">{o.coupon}</td>
                    <td className="px-6 py-4 text-gray-500">{formatDate(o.created_at)}</td>
                    <td className="px-6 py-4">
                      <Badge className={`${STATUS_COLORS[o.status] || "bg-gray-100"} rounded-full px-3`}>{o.status}</Badge>
                    </td>
                    <td className="px-6 py-4 text-right font-semibold text-gray-900">{currency(o.total)}</td>
                    <td className="px-6 py-4 text-right font-semibold text-lavender-500">{currency(o.commission)}</td>
                  </tr>
                ))
              )}
              {!loading && !error && rows.length === 0 && (
                <tr><td colSpan={7} className="text-center py-16 text-gray-500">Nenhum pedido encontrado.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
