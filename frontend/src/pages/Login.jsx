import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function Login() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const nav = useNavigate();

  useEffect(() => {
    if (user && user !== false) {
      nav(user.role === "admin" ? "/admin" : "/dashboard", { replace: true });
    }
  }, [user, nav]);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const u = await login(email, password);
      toast.success("Bem-vinda!");
      nav(u.role === "admin" ? "/admin" : "/dashboard", { replace: true });
    } catch (e) {
      toast.error(e.message);
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      {/* Left panel */}
      <div className="hidden lg:flex flex-col justify-between p-12 relative overflow-hidden" style={{ backgroundColor: "#EAE0FF" }}>
        <div className="flex items-center gap-3">
          <div className="h-11 w-11 rounded-2xl bg-white/70 grid place-items-center">
            <Sparkles className="h-6 w-6 text-gray-900" strokeWidth={2} />
          </div>
          <div>
            <div className="font-display font-bold text-gray-900 text-lg leading-tight">Portal Berezetes</div>
            <div className="text-xs uppercase tracking-[0.28em] text-gray-700 font-bold">Bela Berê</div>
          </div>
        </div>
        <div className="max-w-md">
          <h1 className="font-display text-5xl font-bold text-gray-900 leading-tight tracking-tight">
            Sua rotina, seus resultados <span className="text-lavender-500">brilhando</span> juntos.
          </h1>
          <p className="mt-6 text-gray-700 text-base leading-relaxed">
            Acompanhe pedidos, comissões, materiais exclusivos e o ranking mensal — tudo num só lugar.
          </p>
        </div>
        <div className="text-xs text-gray-600">© {new Date().getFullYear()} Bela Berê Cosméticos</div>
        <div className="absolute -bottom-24 -right-24 h-96 w-96 rounded-full bg-pastelYellow-200 opacity-70"></div>
        <div className="absolute top-1/3 -right-16 h-56 w-56 rounded-full bg-white/60"></div>
      </div>

      {/* Right form */}
      <div className="flex items-center justify-center p-6 sm:p-12 bg-white">
        <div className="w-full max-w-md">
          <div className="lg:hidden mb-8 flex items-center gap-2">
            <div className="h-10 w-10 rounded-2xl bg-lavender-300 grid place-items-center">
              <Sparkles className="h-5 w-5 text-gray-900" strokeWidth={2} />
            </div>
            <div className="font-display font-bold text-gray-900">Portal Berezetes</div>
          </div>
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-gray-900 tracking-tight">Bem-vinda de volta</h2>
          <p className="text-gray-500 mt-2">Entre para acessar seu painel.</p>

          <form onSubmit={submit} className="mt-8 space-y-4" data-testid="login-form">
            <div>
              <Label htmlFor="email" className="text-xs uppercase tracking-widest font-bold text-gray-600">Email</Label>
              <Input
                id="email" type="email" autoComplete="email" required
                value={email} onChange={(e) => setEmail(e.target.value)}
                data-testid="login-email-input"
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                placeholder="voce@email.com"
              />
            </div>
            <div>
              <Label htmlFor="password" className="text-xs uppercase tracking-widest font-bold text-gray-600">Senha</Label>
              <Input
                id="password" type="password" autoComplete="current-password" required
                value={password} onChange={(e) => setPassword(e.target.value)}
                data-testid="login-password-input"
                className="mt-2 h-12 rounded-xl bg-gray-50 border-transparent focus-visible:ring-2 focus-visible:ring-lavender-300"
                placeholder="••••••••"
              />
            </div>
            <Button
              type="submit" disabled={loading}
              data-testid="login-submit-btn"
              className="w-full h-12 rounded-full bg-lavender-300 hover:bg-lavender-400 text-gray-900 font-semibold press"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : "Entrar"}
            </Button>
            <div className="text-right">
              <a href="/forgot-password" data-testid="forgot-password-link" className="text-sm text-lavender-500 hover:text-lavender-400 font-semibold">
                Esqueci minha senha
              </a>
            </div>
          </form>

          <div className="mt-8 p-4 rounded-2xl bg-lavender-50 text-xs text-gray-600">
            <div className="font-bold text-gray-800 mb-1">Contas de teste</div>
            <div>Admin: marketingbelabere@gmail.com / BelaBere@2026</div>
            <div>Berezete: ana@berezetes.com / Berezete@2026</div>
          </div>
        </div>
      </div>
    </div>
  );
}
