import React, { useEffect, useState, useCallback } from "react";
import { api, currency, formatDate, formatApiError } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { Plus, CircleAlert as AlertCircle, Loader as Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function AdminPayments() {
  const [rows, setRows] = useState([]);
  const [beres, setBeres] = useState([]);
  const [form, setForm] = useState({ berezete_id: "", amount: 0, reference_month: new Date().toISOString().slice(0,7), method: "PIX", notes: "" });
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = useCallback(() => {
    setLoading(true);
    Promise.all([api.get("/payments"), api.get("/berezetes")])
      .then(([p, b]) => { setRows(p.data); setBeres(b.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar pagamentos."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { load(); }, [load]);

  const save = async () => {
    setSaving(true);
    try { await api.post("/payments", { ...form, amount: parseFloat(form.amount) }); toast.success("Pagamento registrado!"); setOpen(false); load(); }
    catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
    finally { setSaving(false); }
  };

  return (
    <div className="space-y-6" data-testid="admin-payments-page">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Pagamentos</div>
          <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Registrar repasses</h1>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild><Button onClick={() => setOpen(true)} data-testid="new-payment-btn" className="rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 press h-11"><Plus className="h-4 w-4 mr-2" />Novo pagamento</Button></DialogTrigger>
          <DialogContent className="rounded-3xl">
            <DialogHeader><DialogTitle>Novo pagamento</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div>
                <Label>Berezete</Label>
                <Select value={form.berezete_id} onValueChange={v => setForm({...form, berezete_id: v})}>
                  <SelectTrigger data-testid="p-bere" className="rounded-xl bg-gray-50 border-transparent"><SelectValue placeholder="Selecione" /></SelectTrigger>
                  <SelectContent>{beres.map(b => <SelectItem key={b.id} value={b.id}>{b.name} ({b.coupon})</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div><Label>Valor (R$)</Label><Input type="number" step="0.01" value={form.amount} onChange={e => setForm({...form, amount: e.target.value})} data-testid="p-amount" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div><Label>Mês referência (YYYY-MM)</Label><Input value={form.reference_month} onChange={e => setForm({...form, reference_month: e.target.value})} data-testid="p-ref" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div><Label>Observação</Label><Input value={form.notes} onChange={e => setForm({...form, notes: e.target.value})} className="rounded-xl bg-gray-50 border-transparent" /></div>
            </div>
            <DialogFooter><Button onClick={save} disabled={saving} data-testid="p-save-btn" className="rounded-full bg-gray-900 text-white press">{saving ? <Loader2 className="h-4 w-4 animate-spin" /> : "Registrar"}</Button></DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <Card className="rounded-3xl border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-xs uppercase tracking-widest text-gray-500 font-bold text-left">
                <th className="px-6 py-4">Berezete</th><th className="px-6 py-4">Cupom</th><th className="px-6 py-4">Referência</th>
                <th className="px-6 py-4">Data</th><th className="px-6 py-4">Método</th><th className="px-6 py-4 text-right">Valor</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 4 }).map((_, i) => (
                  <tr key={i} className="border-t border-gray-100">
                    {Array.from({ length: 6 }).map((_, j) => <td key={j} className="px-6 py-4"><Skeleton className="h-6 w-full" /></td>)}
                  </tr>
                ))
              ) : error ? (
                <tr><td colSpan={6} className="text-center py-16">
                  <AlertCircle className="h-8 w-8 text-red-400 mx-auto" />
                  <p className="text-gray-500 mt-2">{error}</p>
                  <Button onClick={load} variant="outline" className="mt-4 rounded-full">Tentar novamente</Button>
                </td></tr>
              ) : (
                rows.map(p => (
                  <tr key={p.id} className="border-t border-gray-100" data-testid={`p-row-${p.id}`}>
                    <td className="px-6 py-4 font-medium text-gray-900">{p.berezete_name}</td>
                    <td className="px-6 py-4 text-gray-700">{p.berezete_coupon}</td>
                    <td className="px-6 py-4">{p.reference_month}</td>
                    <td className="px-6 py-4 text-gray-500">{formatDate(p.created_at)}</td>
                    <td className="px-6 py-4">{p.method}</td>
                    <td className="px-6 py-4 text-right font-semibold">{currency(p.amount)}</td>
                  </tr>
                ))
              )}
              {!loading && !error && rows.length === 0 && <tr><td colSpan={6} className="text-center py-16 text-gray-500">Sem pagamentos.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
