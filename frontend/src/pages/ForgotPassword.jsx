import React, { useState } from "react";
import { api, formatApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, Loader as Loader2, CircleAlert as AlertCircle, CircleCheck as CheckCircle } from "lucide-react";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    if (!email.trim()) { setError("Digite seu email."); return; }
    setLoading(true);
    setError("");
    try {
      await api.post("/auth/forgot-password", { email: email.trim() });
      setSent(true);
    } catch (e) {
      setError(formatApiError(e.response?.data?.detail) || "Erro ao solicitar reset.");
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

        {sent ? (
          <div className="p-8 rounded-3xl bg-white border border-gray-100 text-center">
            <CheckCircle className="h-12 w-12 text-green-500 mx-auto" />
            <h2 className="font-display text-2xl font-bold text-gray-900 mt-4">Verifique seu email</h2>
            <p className="text-sm text-gray-500 mt-2">Se o email estiver cadastrado, você receberá um link para redefinir sua senha.</p>
            <a href="/login" className="inline-block mt-6 text-sm text-lavender-500 font-semibold">Voltar ao login</a>
          </div>
        ) : (
          <div className="p-8 rounded-3xl bg-white border border-gray-100">
            <h2 className="font-display text-2xl font-bold text-gray-900">Esqueci minha senha</h2>
            <p className="text-sm text-gray-500 mt-2">Digite seu email e enviaremos um link para redefinir sua senha.</p>

            {error && (
              <div className="mt-4 p-3 rounded-xl bg-red-50 border border-red-100 flex items-center gap-2 text-sm text-red-700">
                <AlertCircle className="h-4 w-4 shrink-0" /> {error}
              </div>
            )}

            <form onSubmit={submit} className="mt-6 space-y-4">
              <div>
                <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Email</Label>
                <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
                  className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                  placeholder="voce@email.com" data-testid="forgot-email-input" />
              </div>
              <Button type="submit" disabled={loading} className="w-full h-12 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 font-semibold press">
                {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : "Enviar link"}
              </Button>
              <div className="text-center">
                <a href="/login" className="text-sm text-lavender-500 font-semibold">Voltar ao login</a>
              </div>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}
