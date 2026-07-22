import React, { useEffect, useState } from "react";
import { api, currency } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, Legend } from "recharts";

export default function AdminReports() {
  const [d, setD] = useState(null);
  useEffect(() => { api.get("/reports/summary", { params: { months: 6 } }).then(r => setD(r.data)).catch(() => {}); }, []);
  const monthly = d?.monthly || [];

  return (
    <div className="space-y-6" data-testid="admin-reports-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Relatórios</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 mt-1">Últimos 6 meses</h1>
      </div>
      <Card className="rounded-3xl border-gray-100 p-6">
        <h3 className="font-display text-2xl font-bold text-gray-900">Vendas mensais</h3>
        <div className="h-72 mt-4">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#F0F0F5" />
              <XAxis dataKey="month" tick={{ fill: "#6B7280", fontSize: 12 }} />
              <YAxis tick={{ fill: "#6B7280", fontSize: 12 }} tickFormatter={(v) => `R$${(v/1000).toFixed(1)}k`} />
              <Tooltip formatter={(v) => currency(v)} contentStyle={{ borderRadius: 12, border: "1px solid #E5E7EB" }} />
              <Bar dataKey="sales" fill="#C8B6FF" radius={[8,8,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>
      <Card className="rounded-3xl border-gray-100 p-6">
        <h3 className="font-display text-2xl font-bold text-gray-900">Pedidos e comissões</h3>
        <div className="h-72 mt-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#F0F0F5" />
              <XAxis dataKey="month" tick={{ fill: "#6B7280", fontSize: 12 }} />
              <YAxis tick={{ fill: "#6B7280", fontSize: 12 }} />
              <Tooltip contentStyle={{ borderRadius: 12, border: "1px solid #E5E7EB" }} />
              <Legend />
              <Line type="monotone" dataKey="orders" stroke="#B39DDB" strokeWidth={3} />
              <Line type="monotone" dataKey="commission" stroke="#FCE373" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}
