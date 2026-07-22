import React, { useEffect, useState } from "react";
import { api, formatApiError } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "@/components/ui/dialog";
import { Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";

const CATS = ["photo", "video", "story", "logo", "banner", "caption", "pdf"];
const EMPTY = { title: "", category: "photo", description: "", url: "", caption_text: "" };

export default function AdminMaterials() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [open, setOpen] = useState(false);

  const load = () => api.get("/materials").then(r => setRows(r.data));
  useEffect(() => { load(); }, []);

  const save = async () => {
    try { await api.post("/materials", form); toast.success("Criado!"); setOpen(false); setForm(EMPTY); load(); }
    catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
  };

  const upload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    try {
      const r = await api.post("/materials/upload", fd, { headers: { "Content-Type": "multipart/form-data" } });
      const url = `${process.env.REACT_APP_BACKEND_URL}/api/files/${r.data.storage_path}`;
      setForm(f => ({ ...f, url, title: f.title || file.name }));
      toast.success("Arquivo enviado! Clique em salvar.");
    } catch (err) { toast.error("Falha no upload"); }
  };

  const remove = async (m) => { if (!window.confirm("Excluir?")) return; await api.delete(`/materials/${m.id}`); load(); };

  return (
    <div className="space-y-6" data-testid="admin-materials-page">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Materiais</div>
          <h1 className="font-display text-4xl font-bold text-gray-900 mt-1">Kit de divulgação</h1>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button data-testid="new-material-btn" className="rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 press h-11"><Plus className="h-4 w-4 mr-2" />Novo material</Button>
          </DialogTrigger>
          <DialogContent className="rounded-3xl max-w-xl">
            <DialogHeader><DialogTitle>Novo material</DialogTitle></DialogHeader>
            <div className="space-y-4">
              <div><Label>Título</Label><Input value={form.title} onChange={e => setForm({...form, title: e.target.value})} data-testid="m-title" className="rounded-xl bg-gray-50 border-transparent" /></div>
              <div>
                <Label>Categoria</Label>
                <Select value={form.category} onValueChange={v => setForm({...form, category: v})}>
                  <SelectTrigger data-testid="m-cat" className="rounded-xl bg-gray-50 border-transparent"><SelectValue /></SelectTrigger>
                  <SelectContent>{CATS.map(c => <SelectItem key={c} value={c}>{c}</SelectItem>)}</SelectContent>
                </Select>
              </div>
              <div><Label>Descrição</Label><Textarea value={form.description} onChange={e => setForm({...form, description: e.target.value})} className="rounded-xl bg-gray-50 border-transparent" /></div>
              {form.category === "caption" ? (
                <div><Label>Texto da legenda</Label><Textarea rows={5} value={form.caption_text} onChange={e => setForm({...form, caption_text: e.target.value})} data-testid="m-caption" className="rounded-xl bg-gray-50 border-transparent" /></div>
              ) : (
                <>
                  <div><Label>URL do arquivo</Label><Input value={form.url} onChange={e => setForm({...form, url: e.target.value})} data-testid="m-url" className="rounded-xl bg-gray-50 border-transparent" /></div>
                  <div><Label>Ou faça upload</Label><Input type="file" onChange={upload} data-testid="m-file" className="rounded-xl bg-gray-50 border-transparent" /></div>
                </>
              )}
            </div>
            <DialogFooter><Button onClick={save} data-testid="m-save-btn" className="rounded-full bg-gray-900 text-white">Salvar</Button></DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {rows.map(m => (
          <Card key={m.id} className="rounded-3xl border-gray-100 overflow-hidden" data-testid={`m-${m.id}`}>
            {m.url && m.category !== "caption" && (
              m.category === "video" ? <video src={m.url} className="w-full aspect-square object-cover" /> :
              <img src={m.url} alt="" className="w-full aspect-square object-cover" />
            )}
            {m.category === "caption" && <div className="p-4 bg-lavender-50 min-h-[160px] text-sm text-gray-700">{m.caption_text}</div>}
            <div className="p-4 flex items-center justify-between">
              <div>
                <div className="text-xs uppercase font-bold text-gray-500">{m.category}</div>
                <div className="font-semibold text-gray-900 text-sm">{m.title}</div>
              </div>
              <Button size="icon" variant="ghost" onClick={() => remove(m)}><Trash2 className="h-4 w-4 text-red-600" /></Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
