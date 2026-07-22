import React, { useEffect, useState } from "react";
import { api, currency, formatDate } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Wallet } from "lucide-react";

export default function Payments() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.get("/payments").then(r => setRows(r.data)).catch(() => {}); }, []);

  const total = rows.reduce((s, r) => s + (r.amount || 0), 0);

  return (
    <div className="space-y-6" data-testid="payments-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Pagamentos</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Histórico de repasses</h1>
      </div>

      <Card className="rounded-3xl border-none p-8" style={{ backgroundColor: "#EAE0FF" }}>
        <div className="flex items-center gap-2 text-gray-700"><Wallet className="h-5 w-5" /><span className="text-xs uppercase tracking-widest font-bold">Total recebido</span></div>
        <div className="font-display text-5xl font-bold text-gray-900 mt-2">{currency(total)}</div>
      </Card>

      <Card className="rounded-3xl border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="text-xs uppercase tracking-widest text-gray-500 font-bold text-left">
              <th className="px-6 py-4">Referência</th>
              <th className="px-6 py-4">Data</th>
              <th className="px-6 py-4">Método</th>
              <th className="px-6 py-4">Status</th>
              <th className="px-6 py-4 text-right">Valor</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(p => (
              <tr key={p.id} className="border-t border-gray-100" data-testid={`payment-row-${p.id}`}>
                <td className="px-6 py-4 font-medium text-gray-900">{p.reference_month}</td>
                <td className="px-6 py-4 text-gray-500">{formatDate(p.created_at)}</td>
                <td className="px-6 py-4 text-gray-700">{p.method}</td>
                <td className="px-6 py-4"><Badge className="bg-green-100 text-green-800 rounded-full">{p.status}</Badge></td>
                <td className="px-6 py-4 text-right font-semibold text-gray-900">{currency(p.amount)}</td>
              </tr>
            ))}
            {rows.length === 0 && <tr><td colSpan={5} className="text-center py-16 text-gray-500">Nenhum pagamento registrado.</td></tr>}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
