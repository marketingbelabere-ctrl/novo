import React, { useEffect, useState } from "react";
import { api, formatDate, formatApiError } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog";
import { Plus, Trash2, Pencil } from "lucide-react";
import { toast } from "sonner";

const EMPTY = { title: "", description: "", starts_at: "", ends_at: "", reward: "", banner_url: "", active: true };

export default function AdminCampaigns() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [id, setId] = useState(null);
  const [open, setOpen] = useState(false);

  const load = () => api.get("/campaigns").then(r => setRows(r.data));
  useEffect(() => { load(); }, []);

  const save = async () => {
    try {
      if (id) { await api.patch(`/campaigns/${id}`, form); toast.success("Atualizada!"); }
      else { await api.post("/campaigns", form); toast.success("Criada!"); }
      setOpen(false); setForm(EMPTY); setId(null); load();
    } catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
  };

  const edit = (c) => { setId(c.id); setForm({ ...EMPTY, ...c }); setOpen(true); };
  const remove = async (c) => { if (!window.confirm("Excluir?")) return; await api.delete(`/campaigns/${c.id}`); load(); };

  return (
    <div className="space-y-6" data-testid="admin-campaigns-page">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Campanhas</div>
          <h1 className="font-display text-4xl font-bold text-gray-900 mt-1">Gerenciar campanhas</h1>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button onClick={() => { setId(null); setForm(EMPTY); setOpen(true); }} data-testid="new-campaign-btn" className="rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 press h-11"><Plus className="h-4 w-4 mr-2" />Nova campanha</Button>
          </DialogTrigger>
          <DialogContent className="rounded-3xl max-w-xl">
            <DialogHeader><DialogTitle>{id ? "Editar" : "Nova"} campanha</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div><Label>Título</Label><Input value={form.title} onChange={e => setForm({...form, title: e.target.value})} data-testid="c-title" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div><Label>Descrição</Label><Textarea value={form.description} onChange={e => setForm({...form, description: e.target.value})} data-testid="c-desc" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div className="grid grid-cols-2 gap-3">
                <div><Label>Início</Label><Input type="date" value={form.starts_at?.slice(0,10)} onChange={e => setForm({...form, starts_at: new Date(e.target.value).toISOString()})} data-testid="c-start" className="rounded-xl bg-gray-50 border-transparent" /></div>
                <div><Label>Fim</Label><Input type="date" value={form.ends_at?.slice(0,10)} onChange={e => setForm({...form, ends_at: new Date(e.target.value).toISOString()})} data-testid="c-end" className="rounded-xl bg-gray-50 border-transparent" /></div>
              </div>
              <div><Label>Prêmio</Label><Input value={form.reward} onChange={e => setForm({...form, reward: e.target.value})} data-testid="c-reward" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div><Label>Banner URL</Label><Input value={form.banner_url} onChange={e => setForm({...form, banner_url: e.target.value})} data-testid="c-banner" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div className="flex items-center gap-3"><Switch checked={form.active} onCheckedChange={v => setForm({...form, active: v})} data-testid="c-active" /><Label>Ativa</Label></div>
            </div>
            <DialogFooter><Button onClick={save} data-testid="c-save-btn" className="rounded-full bg-gray-900 text-white">Salvar</Button></DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {rows.map(c => (
          <Card key={c.id} className="rounded-3xl border-gray-100 p-6 card-lift" data-testid={`c-${c.id}`}>
            {c.banner_url && <img src={c.banner_url} alt="" className="w-full h-32 object-cover rounded-2xl" />}
            <div className="mt-4 flex items-start justify-between">
              <div>
                <div className="font-display text-xl font-bold text-gray-900">{c.title}</div>
                <div className="text-xs text-gray-500 mt-1">{formatDate(c.starts_at)} → {formatDate(c.ends_at)}</div>
              </div>
              <div className="flex gap-1">
                <Button size="icon" variant="ghost" onClick={() => edit(c)}><Pencil className="h-4 w-4" /></Button>
                <Button size="icon" variant="ghost" onClick={() => remove(c)}><Trash2 className="h-4 w-4 text-red-600" /></Button>
              </div>
            </div>
            <p className="text-sm text-gray-600 mt-2">{c.description}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}
