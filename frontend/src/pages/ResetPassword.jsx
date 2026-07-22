import React, { useState } from "react";
import { Link, useSearchParams, useNavigate } from "react-router-dom";
import { api, formatApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, ArrowLeft } from "lucide-react";
import { toast } from "sonner";

export default function ResetPassword() {
  const [params] = useSearchParams();
  const token = params.get("token") || "";
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [loading, setLoading] = useState(false);
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    if (password.length < 6) return toast.error("A senha precisa ter 6+ caracteres");
    if (password !== confirm) return toast.error("As senhas não coincidem");
    setLoading(true);
    try {
      await api.post("/auth/reset-password", { token, new_password: password });
      toast.success("Senha redefinida! Faça login com a nova senha.");
      nav("/login", { replace: true });
    } catch (e) {
      toast.error(formatApiError(e.response?.data?.detail));
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen grid place-items-center bg-background px-6">
      <div className="w-full max-w-md">
        <div className="flex items-center gap-2 mb-8">
          <div className="h-10 w-10 rounded-2xl bg-lavender-300 grid place-items-center">
            <Sparkles className="h-5 w-5 text-gray-900" strokeWidth={2} />
          </div>
          <div className="font-display font-bold text-gray-900">Portal Berezetes</div>
        </div>

        <h2 className="font-display text-3xl font-bold text-gray-900 tracking-tight">Nova senha</h2>
        <p className="text-gray-500 mt-2">Escolha uma senha forte e segura.</p>

        {!token && (
          <div className="mt-6 p-4 rounded-2xl bg-red-50 text-red-800 text-sm">
            Link inválido. Solicite um novo em <Link to="/forgot-password" className="underline font-semibold">Esqueci a senha</Link>.
          </div>
        )}

        {token && (
          <form onSubmit={submit} className="mt-6 space-y-4" data-testid="reset-form">
            <div>
              <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Nova senha</Label>
              <Input type="password" required value={password} onChange={(e) => setPassword(e.target.value)}
                data-testid="reset-password-input" minLength={6}
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300" />
            </div>
            <div>
              <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Confirmar senha</Label>
              <Input type="password" required value={confirm} onChange={(e) => setConfirm(e.target.value)}
                data-testid="reset-confirm-input" minLength={6}
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300" />
            </div>
            <Button type="submit" disabled={loading} data-testid="reset-submit-btn"
              className="w-full h-12 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 font-semibold press">
              {loading ? "Salvando..." : "Redefinir senha"}
            </Button>
          </form>
        )}

        <Link to="/login" className="inline-flex items-center mt-6 text-sm text-gray-600 hover:text-gray-900">
          <ArrowLeft className="h-4 w-4 mr-1" /> Voltar ao login
        </Link>
      </div>
    </div>
  );
}
