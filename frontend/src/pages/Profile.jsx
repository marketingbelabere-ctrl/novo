import React, { useState } from "react";
import { useAuth } from "@/contexts/AuthContext";
import { api, formatApiError } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Avatar, AvatarImage, AvatarFallback } from "@/components/ui/avatar";
import { toast } from "sonner";
import { Loader as Loader2 } from "lucide-react";

export default function Profile() {
  const { user, refreshMe } = useAuth();
  const [form, setForm] = useState({
    phone: user.phone || "", instagram: user.instagram || "",
    pix_key: user.pix_key || "", photo_url: user.photo_url || "",
  });
  const [pw, setPw] = useState({ current: "", new: "" });
  const [saving, setSaving] = useState(false);
  const [savingPw, setSavingPw] = useState(false);

  const save = async () => {
    setSaving(true);
    try {
      await api.patch("/me", form);
      await refreshMe();
      toast.success("Perfil atualizado!");
    } catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
    finally { setSaving(false); }
  };

  const changePw = async () => {
    if (!pw.current || !pw.new || pw.new.length < 6) return toast.error("Senha nova precisa ter 6+ caracteres");
    setSavingPw(true);
    try {
      await api.post("/auth/change-password", pw);
      setPw({ current: "", new: "" });
      toast.success("Senha alterada!");
    } catch (e) { toast.error(formatApiError(e.response?.data?.detail)); }
    finally { setSavingPw(false); }
  };

  const initials = (user.name || user.email).split(" ").map(s => s[0]).slice(0, 2).join("").toUpperCase();

  return (
    <div className="space-y-6 max-w-3xl" data-testid="profile-page">
      <div>
        <div className="text-xs uppercase tracking-[0.24em] font-bold text-gray-500">Perfil</div>
        <h1 className="font-display text-4xl font-bold text-gray-900 tracking-tight mt-1">Seus dados</h1>
      </div>

      <Card className="rounded-3xl border-gray-100 p-8 fade-up">
        <div className="flex items-center gap-6">
          <Avatar className="h-24 w-24 ring-4 ring-lavender-100">
            <AvatarImage src={form.photo_url} />
            <AvatarFallback className="bg-lavender-200 text-gray-900 text-xl font-bold">{initials}</AvatarFallback>
          </Avatar>
          <div>
            <div className="font-display font-bold text-2xl text-gray-900">{user.name}</div>
            <div className="text-sm text-gray-500">{user.email}</div>
            <div className="mt-2 flex gap-2 text-xs">
              <span className="bg-lavender-100 px-3 py-1 rounded-full text-gray-900 font-semibold">Cupom {user.coupon}</span>
              <span className="bg-pastelYellow-200 px-3 py-1 rounded-full text-gray-900 font-semibold">{user.commission_pct}% de comissão</span>
            </div>
          </div>
        </div>

        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-4">
          <Field label="Foto (URL)" testid="profile-photo" value={form.photo_url} onChange={v => setForm({ ...form, photo_url: v })} />
          <Field label="Instagram" testid="profile-instagram" value={form.instagram} onChange={v => setForm({ ...form, instagram: v })} />
          <Field label="Telefone" testid="profile-phone" value={form.phone} onChange={v => setForm({ ...form, phone: v })} />
          <Field label="Chave PIX" testid="profile-pix" value={form.pix_key} onChange={v => setForm({ ...form, pix_key: v })} />
        </div>
        <Button onClick={save} disabled={saving} data-testid="profile-save-btn" className="mt-6 h-11 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 press">
          {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : "Salvar alterações"}
        </Button>
      </Card>

      <Card className="rounded-3xl border-gray-100 p-8 fade-up stagger-1">
        <h3 className="font-display text-xl font-bold text-gray-900">Alterar senha</h3>
        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
          <Field label="Senha atual" type="password" testid="pw-current" value={pw.current} onChange={v => setPw({ ...pw, current: v })} />
          <Field label="Nova senha" type="password" testid="pw-new" value={pw.new} onChange={v => setPw({ ...pw, new: v })} />
        </div>
        <Button onClick={changePw} disabled={savingPw} data-testid="pw-save-btn" className="mt-6 h-11 rounded-full bg-gray-900 text-white hover:bg-gray-800 press">
          {savingPw ? <Loader2 className="h-4 w-4 animate-spin" /> : "Atualizar senha"}
        </Button>
      </Card>
    </div>
  );
}

function Field({ label, value, onChange, type = "text", testid }) {
  return (
    <div>
      <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">{label}</Label>
      <Input type={type} value={value} onChange={e => onChange(e.target.value)} data-testid={testid} className="mt-2 h-11 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300" />
    </div>
  );
}
