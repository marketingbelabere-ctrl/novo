import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, formatApiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, ArrowLeft, MailCheck } from "lucide-react";
import { toast } from "sonner";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post("/auth/forgot-password", { email });
      setSent(true);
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

        {sent ? (
          <div data-testid="forgot-success" className="fade-up">
            <div className="h-14 w-14 rounded-2xl bg-lavender-100 grid place-items-center mb-4">
              <MailCheck className="h-7 w-7 text-lavender-500" strokeWidth={1.75} />
            </div>
            <h2 className="font-display text-3xl font-bold text-gray-900 tracking-tight">Verifique seu email</h2>
            <p className="text-gray-600 mt-3 leading-relaxed">
              Se existir uma conta com <b>{email}</b>, enviamos um link para redefinir sua senha. O link expira em 1 hora.
            </p>
            <Link to="/login" className="inline-flex items-center mt-8 text-sm text-lavender-500 hover:text-lavender-400 font-semibold">
              <ArrowLeft className="h-4 w-4 mr-1" /> Voltar ao login
            </Link>
          </div>
        ) : (
          <>
            <h2 className="font-display text-3xl font-bold text-gray-900 tracking-tight">Esqueci a senha</h2>
            <p className="text-gray-500 mt-2">Enviaremos um link para redefinir.</p>
            <form onSubmit={submit} className="mt-6 space-y-4" data-testid="forgot-form">
              <div>
                <Label className="text-xs uppercase tracking-widest font-bold text-gray-600">Email</Label>
                <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
                  data-testid="forgot-email-input"
                  className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                  placeholder="voce@email.com" />
              </div>
              <Button type="submit" disabled={loading} data-testid="forgot-submit-btn"
                className="w-full h-12 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 font-semibold press">
                {loading ? "Enviando..." : "Enviar link"}
              </Button>
            </form>
            <Link to="/login" className="inline-flex items-center mt-6 text-sm text-gray-600 hover:text-gray-900">
              <ArrowLeft className="h-4 w-4 mr-1" /> Voltar ao login
            </Link>
          </>
        )}
      </div>
    </div>
  );
}
