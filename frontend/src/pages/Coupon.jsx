import React from "react";
import { useAuth } from "@/contexts/AuthContext";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Copy, Share2, Ticket, TrendingUp } from "lucide-react";
import { toast } from "sonner";

export default function CouponPage() {
  const { user } = useAuth();
  const link = `https://belabere.com.br/?cupom=${user.coupon}`;

  const copyCode = () => { navigator.clipboard.writeText(user.coupon); toast.success("Cupom copiado!"); };
  const copyLink = () => { navigator.clipboard.writeText(link); toast.success("Link copiado!"); };
  const share = async () => {
    const text = `Use meu cupom ${user.coupon} na Bela Berê Cosméticos e ganhe desconto! 💛 ${link}`;
    if (navigator.share) {
      try { await navigator.share({ title: "Cupom Bela Berê", text, url: link }); }
      catch (e) {
        if (e.name !== "AbortError") console.error("Share failed:", e.message);
      }
    } else { navigator.clipboard.writeText(text); toast.success("Texto copiado!"); }
  };

  return (
    <div className="space-y-8" data-testid="coupon-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Meu Cupom</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Compartilhe e ganhe</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="rounded-3xl border-none p-10 fade-up" style={{ backgroundColor: "#FDF0A6" }}>
          <div className="flex items-center gap-2 text-gray-800">
            <Ticket className="h-5 w-5" strokeWidth={1.75} />
            <span className="text-xs uppercase tracking-[0.24em] font-bold">Código exclusivo</span>
          </div>
          <div className="dashed-coupon mt-8 py-10 text-center">
            <div className="font-display text-6xl font-bold text-gray-900 tracking-widest" data-testid="coupon-big-code">{user.coupon}</div>
          </div>
          <div className="flex gap-3 mt-8">
            <Button onClick={copyCode} data-testid="copy-code-btn" className="flex-1 h-12 rounded-full bg-gray-900 hover:bg-gray-800 text-white press">
              <Copy className="h-4 w-4 mr-2" /> Copiar cupom
            </Button>
            <Button onClick={share} data-testid="share-btn" className="flex-1 h-12 rounded-full bg-white text-gray-900 hover:bg-white/80 press">
              <Share2 className="h-4 w-4 mr-2" /> Compartilhar
            </Button>
          </div>
        </Card>

        <div className="space-y-6">
          <Card className="rounded-3xl border-gray-100 p-6 fade-up stagger-1">
            <div className="flex items-center gap-2 text-gray-600">
              <TrendingUp className="h-5 w-5" strokeWidth={1.75} />
              <span className="text-xs uppercase tracking-[0.24em] font-bold">Comissão</span>
            </div>
            <div className="font-display text-5xl font-bold text-gray-900 mt-3">{user.commission_pct}%</div>
            <p className="text-sm text-gray-500 mt-2">Percentual que você ganha sobre cada venda com seu cupom.</p>
          </Card>

          <Card className="rounded-3xl border-gray-100 p-6 fade-up stagger-2">
            <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Link direto</div>
            <div className="mt-3 flex items-center gap-2 p-3 bg-gray-50 rounded-xl">
              <div className="text-sm text-gray-700 truncate flex-1" data-testid="coupon-link">{link}</div>
              <Button size="sm" variant="ghost" onClick={copyLink} className="rounded-full">
                <Copy className="h-4 w-4" />
              </Button>
            </div>
            <p className="text-xs text-gray-500 mt-3">Poste o link nos seus stories e feed para converter mais vendas.</p>
          </Card>
        </div>
      </div>
    </div>
  );
}
