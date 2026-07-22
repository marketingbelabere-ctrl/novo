import React, { useEffect, useState } from "react";
import { api, currency } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Trophy, Medal, Award, Star } from "lucide-react";

const BADGES = {
  gold: { icon: Trophy, color: "#FCE373", label: "Ouro" },
  silver: { icon: Medal, color: "#E5E7EB", label: "Prata" },
  bronze: { icon: Award, color: "#F4B27E", label: "Bronze" },
  star: { icon: Star, color: "#C8B6FF", label: "Top 10" },
  none: null,
};

export default function Ranking() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.get("/ranking").then(r => setRows(r.data)).catch(() => {}); }, []);

  return (
    <div className="space-y-6" data-testid="ranking-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Ranking</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Berezetes do mês</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {rows.slice(0, 3).map((r, i) => {
          const b = BADGES[r.badge];
          const bg = i === 0 ? "#FDF0A6" : i === 1 ? "#EAE0FF" : "#FFE1CC";
          return (
            <Card key={r.berezete_id} className="rounded-3xl border-none p-6 text-center fade-up" style={{ backgroundColor: bg }} data-testid={`podium-${r.position}`}>
              {b && <b.icon className="h-8 w-8 mx-auto text-gray-800" strokeWidth={1.75} />}
              <Avatar className="h-20 w-20 mx-auto mt-4 ring-4 ring-white">
                <AvatarImage src={r.photo_url} alt={r.name} />
                <AvatarFallback>{r.name?.[0]}</AvatarFallback>
              </Avatar>
              <div className="font-display font-bold text-xl text-gray-900 mt-3">{r.name}</div>
              <div className="text-xs uppercase tracking-widest text-gray-600 font-bold mt-1">#{r.position} · {r.coupon}</div>
              <div className="font-display text-3xl font-bold text-gray-900 mt-3">{currency(r.sales)}</div>
              <div className="text-xs text-gray-600 mt-1">{r.orders} pedidos</div>
            </Card>
          );
        })}
      </div>

      <Card className="rounded-3xl border-gray-100 overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="text-xs uppercase tracking-widest text-gray-500 font-bold text-left">
              <th className="px-6 py-4">Posição</th>
              <th className="px-6 py-4">Berezete</th>
              <th className="px-6 py-4">Cupom</th>
              <th className="px-6 py-4 text-right">Pedidos</th>
              <th className="px-6 py-4 text-right">Vendas</th>
              <th className="px-6 py-4 text-right">Comissão</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(r => (
              <tr key={r.berezete_id} className="border-t border-gray-100 hover:bg-lavender-50/50">
                <td className="px-6 py-4 font-bold text-gray-900">#{r.position}</td>
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <Avatar className="h-8 w-8"><AvatarImage src={r.photo_url} /><AvatarFallback>{r.name?.[0]}</AvatarFallback></Avatar>
                    <span className="text-gray-900 font-medium">{r.name}</span>
                  </div>
                </td>
                <td className="px-6 py-4 text-gray-700">{r.coupon}</td>
                <td className="px-6 py-4 text-right text-gray-700">{r.orders}</td>
                <td className="px-6 py-4 text-right font-semibold text-gray-900">{currency(r.sales)}</td>
                <td className="px-6 py-4 text-right font-semibold text-lavender-500">{currency(r.commission)}</td>
              </tr>
            ))}
            {rows.length === 0 && <tr><td colSpan={6} className="text-center py-16 text-gray-500">Sem dados ainda.</td></tr>}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
