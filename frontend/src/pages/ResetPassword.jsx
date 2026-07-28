import React, { useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { api, formatApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, Loader as Loader2, CircleAlert as AlertCircle } from "lucide-react";
import { toast } from "sonner";

export default function ResetPassword() {
  const [params] = useSearchParams();
  const token = params.get("token") || "";
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    if (!token) { setError("Link inválido."); return; }
    if (password.length < 6) { setError("A senha precisa ter no mínimo 6 caracteres."); return; }
    if (password !== confirm) { setError("As senhas não coincidem."); return; }
    setLoading(true);
    setError("");
    try {
      await api.post("/auth/reset-password", { token, new_password: password });
      toast.success("Senha redefinida! Faça login.");
      nav("/login");
    } catch (e) {
      setError(formatApiError(e.response?.data?.detail) || "Erro ao redefinir senha.");
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen grid place-items-center bg-background p-6">
      <div className="w-full max-w-md">
        <div className="flex items-center gap-2 mb-8">
          <div className="h-10 w-10 rounded-2xl bg-lavender-300 grid place-items-center">
            <Sparkles className="h-5 w-5 text-gray-900" strokeWidth={2} />
          </div>
          <div className="font-display font-bold text-gray-900">Portal Berezetes</div>
        </div>
        <div className="p-8 rounded-3xl bg-white border border-gray-100">
          <h2 className="font-display text-2xl font-bold text-gray-900">Redefinir senha</h2>
          {error && (
            <div className="mt-4 p-3 rounded-xl bg-red-50 border border-red-100 flex items-center gap-2 text-sm text-red-700">
              <AlertCircle className="h-4 w-4 shrink-0" /> {error}
            </div>
          )}
          <form onSubmit={submit} className="mt-6 space-y-4">
            <div>
              <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Nova senha</Label>
              <Input type="password" required value={password} onChange={(e) => setPassword(e.target.value)}
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                placeholder="••••••••" data-testid="reset-password-input" />
            </div>
            <div>
              <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Confirmar senha</Label>
              <Input type="password" required value={confirm} onChange={(e) => setConfirm(e.target.value)}
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                placeholder="••••••••" data-testid="reset-confirm-input" />
            </div>
            <Button type="submit" disabled={loading} className="w-full h-12 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 font-semibold press">
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : "Redefinir senha"}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
