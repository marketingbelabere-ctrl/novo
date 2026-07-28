import React, { useEffect, useState, useCallback } from "react";
import { api, currency, formatApiError } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { Skeleton } from "@/components/ui/skeleton";
import { Plus, Pencil, Trash2, CircleAlert as AlertCircle, Loader as Loader2 } from "lucide-react";
import { toast } from "sonner";

const EMPTY = { name: "", email: "", password: "", phone: "", instagram: "", pix_key: "", coupon: "", commission_pct: 10, photo_url: "" };

export default function AdminBerezetes() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [editingId, setEditingId] = useState(null);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = useCallback(() => {
    setLoading(true);
    api.get("/berezetes")
      .then(r => { setRows(r.data); setError(""); })
      .catch(e => setError(e.response?.data?.detail || "Erro ao carregar berezetes."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { load(); }, [load]);

  const save = async () => {
    setSaving(true);
    try {
      if (editingId) {
        const { password, ...rest } = form;
        await api.patch(`/berezetes/${editingId}`, rest);
        toast.success("Berezete atualizada!");
      } else {
        await api.post("/berezetes", form);
        toast.success("Berezete criada!");
      }
      setOpen(false); setForm(EMPTY); setEditingId(null); load();
    } catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
    finally { setSaving(false); }
  };

  const edit = (r) => { setEditingId(r.id); setForm({ ...EMPTY, ...r, password: "" }); setOpen(true); };
  const remove = async (r) => { if (!window.confirm(`Desativar ${r.name}?`)) return; await api.delete(`/berezetes/${r.id}`); load(); };
  const openNew = () => { setEditingId(null); setForm(EMPTY); setOpen(true); };

  return (
    <div className="space-y-6" data-testid="admin-berezetes-page">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Berezetes</div>
          <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Gerenciar influencers</h1>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button onClick={openNew} data-testid="new-berezete-btn" className="rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 press h-11">
              <Plus className="h-4 w-4 mr-2" /> Nova Berezete
            </Button>
          </DialogTrigger>
          <DialogContent className="rounded-3xl max-w-2xl">
            <DialogHeader><DialogTitle>{editingId ? "Editar" : "Nova"} Berezete</DialogTitle></DialogHeader>
            <div className="grid grid-cols-2 gap-4">
              <F label="Nome" v={form.name} on={v => setForm({...form, name: v})} testid="f-name" />
              <F label="Email" v={form.email} on={v => setForm({...form, email: v})} testid="f-email" disabled={!!editingId} />
              {!editingId && <F label="Senha inicial" v={form.password} on={v => setForm({...form, password: v})} testid="f-pw" />}
              <F label="Telefone" v={form.phone} on={v => setForm({...form, phone: v})} testid="f-phone" />
              <F label="Instagram" v={form.instagram} on={v => setForm({...form, instagram: v})} testid="f-ig" />
              <F label="Chave PIX" v={form.pix_key} on={v => setForm({...form, pix_key: v})} testid="f-pix" />
              <F label="Cupom" v={form.coupon} on={v => setForm({...form, coupon: v.toUpperCase()})} testid="f-coupon" />
              <F label="Comissão %" v={form.commission_pct} on={v => setForm({...form, commission_pct: parseFloat(v)||0})} testid="f-pct" />
              <F label="Foto (URL)" v={form.photo_url} on={v => setForm({...form, photo_url: v})} testid="f-photo" full />
            </div>
            <DialogFooter>
              <Button onClick={save} disabled={saving} data-testid="save-berezete-btn" className="rounded-full bg-gray-900 text-white hover:bg-gray-800 press">
                {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : "Salvar"}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <Card className="rounded-3xl border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-xs uppercase tracking-widest text-gray-500 font-bold text-left">
                <th className="px-6 py-4">Berezete</th>
                <th className="px-6 py-4">Cupom</th>
                <th className="px-6 py-4">Comissão</th>
                <th className="px-6 py-4 text-right">Vendas mês</th>
                <th className="px-6 py-4 text-right">Pedidos</th>
                <th className="px-6 py-4"></th>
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
                rows.map(b => (
                  <tr key={b.id} className="border-t border-gray-100" data-testid={`bere-row-${b.id}`}>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <Avatar className="h-9 w-9"><AvatarImage src={b.photo_url} /><AvatarFallback>{b.name?.[0]}</AvatarFallback></Avatar>
                        <div><div className="font-semibold text-gray-900">{b.name}</div><div className="text-xs text-gray-500">{b.email}</div></div>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-gray-800 font-medium">{b.coupon}</td>
                    <td className="px-6 py-4 text-gray-700">{b.commission_pct}%</td>
                    <td className="px-6 py-4 text-right font-semibold">{currency(b.sales_month)}</td>
                    <td className="px-6 py-4 text-right text-gray-700">{b.orders_month}</td>
                    <td className="px-6 py-4 text-right space-x-2">
                      <Button size="icon" variant="ghost" onClick={() => edit(b)} data-testid={`edit-${b.id}`}><Pencil className="h-4 w-4" /></Button>
                      <Button size="icon" variant="ghost" onClick={() => remove(b)} data-testid={`del-${b.id}`}><Trash2 className="h-4 w-4 text-red-600" /></Button>
                    </td>
                  </tr>
                ))
              )}
              {!loading && !error && rows.length === 0 && <tr><td colSpan={6} className="text-center py-16 text-gray-500">Nenhuma Berezete ainda.</td></tr>}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}

function F({ label, v, on, testid, disabled, full }) {
  return (
    <div className={full ? "col-span-2" : ""}>
      <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">{label}</Label>
      <Input value={v} onChange={e => on(e.target.value)} disabled={disabled} data-testid={testid} className="mt-2 h-11 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300" />
    </div>
  );
}
