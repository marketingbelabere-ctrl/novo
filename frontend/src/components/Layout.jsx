import React, { useEffect, useState, useCallback } from "react";
import { NavLink, useNavigate, Outlet } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { api } from "@/lib/api";
import { Bell, LayoutDashboard, ShoppingBag, Ticket, Wallet, Megaphone, Images, Trophy, User, LogOut, Users, ChartBar as BarChart3, Menu, X, Sparkles, Loader as Loader2 } from "lucide-react";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger, DropdownMenuLabel, DropdownMenuSeparator,
} from "@/components/ui/dropdown-menu";

const berezeteLinks = [
  { to: "/dashboard", label: "Painel", icon: LayoutDashboard, testid: "nav-dashboard" },
  { to: "/orders", label: "Pedidos", icon: ShoppingBag, testid: "nav-orders" },
  { to: "/coupon", label: "Meu Cupom", icon: Ticket, testid: "nav-coupon" },
  { to: "/payments", label: "Pagamentos", icon: Wallet, testid: "nav-payments" },
  { to: "/campaigns", label: "Campanhas", icon: Megaphone, testid: "nav-campaigns" },
  { to: "/materials", label: "Materiais", icon: Images, testid: "nav-materials" },
  { to: "/ranking", label: "Ranking", icon: Trophy, testid: "nav-ranking" },
  { to: "/profile", label: "Perfil", icon: User, testid: "nav-profile" },
];

const adminLinks = [
  { to: "/admin", label: "Visão Geral", icon: LayoutDashboard, testid: "nav-admin-dashboard" },
  { to: "/admin/berezetes", label: "Berezetes", icon: Users, testid: "nav-admin-berezetes" },
  { to: "/admin/campaigns", label: "Campanhas", icon: Megaphone, testid: "nav-admin-campaigns" },
  { to: "/admin/materials", label: "Materiais", icon: Images, testid: "nav-admin-materials" },
  { to: "/admin/orders", label: "Pedidos", icon: ShoppingBag, testid: "nav-admin-orders" },
  { to: "/admin/payments", label: "Pagamentos", icon: Wallet, testid: "nav-admin-payments" },
  { to: "/admin/reports", label: "Relatórios", icon: BarChart3, testid: "nav-admin-reports" },
];

function NavItem({ to, label, icon: Icon, testid, onClick }) {
  return (
    <NavLink
      to={to}
      onClick={onClick}
      end={to === "/admin"}
      data-testid={testid}
      className={({ isActive }) =>
        `flex items-center gap-3 px-4 py-3 rounded-2xl press transition-colors duration-200 ${
          isActive
            ? "bg-lavender-100 text-gray-900 font-semibold"
            : "text-gray-600 hover:bg-lavender-50"
        }`
      }
    >
      <Icon className="h-5 w-5" strokeWidth={1.75} />
      <span className="text-sm">{label}</span>
    </NavLink>
  );
}

function SidebarInner({ user, onNavigate }) {
  const links = user.role === "admin" ? adminLinks : berezeteLinks;
  return (
    <div className="h-full flex flex-col">
      <div className="p-6">
        <div className="flex items-center gap-2">
          <div className="h-9 w-9 rounded-2xl bg-lavender-300 grid place-items-center">
            <Sparkles className="h-5 w-5 text-gray-900" strokeWidth={2} />
          </div>
          <div>
            <div className="font-display font-bold text-gray-900 leading-tight">Portal</div>
            <div className="font-display text-xs tracking-[0.24em] uppercase text-gray-500">Berezetes</div>
          </div>
        </div>
      </div>
      <nav className="px-3 flex-1 space-y-1">
        {links.map((l) => (
          <NavItem key={l.to} {...l} onClick={onNavigate} />
        ))}
      </nav>
      <div className="p-4">
        <div className="rounded-2xl bg-pastelYellow-100 p-4">
          <div className="text-xs uppercase tracking-widest text-gray-500 font-bold">Suporte</div>
          <div className="text-sm text-gray-800 mt-1">Fale com a equipe Bela Berê</div>
        </div>
      </div>
    </div>
  );
}

function NotificationsBell() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);
  const unread = items.filter((i) => !i.read).length;

  const load = useCallback(async () => {
    try {
      const r = await api.get("/notifications");
      setItems(r.data);
    } catch (e) {
      console.error("Load notifications failed:", e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
    const t = setInterval(load, 60000);
    return () => clearInterval(t);
  }, [load]);

  const markRead = async (id) => {
    try {
      await api.post(`/notifications/${id}/read`);
      load();
    } catch (e) {
      console.error("Mark read failed:", e.message);
    }
  };

  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>
        <Button variant="ghost" size="icon" className="rounded-full relative" data-testid="notifications-bell">
          <Bell className="h-5 w-5 text-gray-700" strokeWidth={1.75} />
          {unread > 0 && (
            <span className="absolute top-1 right-1 h-4 w-4 rounded-full bg-lavender-400 text-[10px] font-bold text-gray-900 grid place-items-center">
              {unread}
            </span>
          )}
        </Button>
      </SheetTrigger>
      <SheetContent className="w-full sm:max-w-md glass border-l border-gray-200">
        <div className="pt-2">
          <h3 className="font-display text-2xl font-bold text-gray-900">Notificações</h3>
          <p className="text-sm text-gray-500 mt-1">Últimas atualizações da sua conta.</p>
        </div>
        <div className="mt-6 space-y-3 max-h-[80vh] overflow-y-auto pr-2">
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-6 w-6 animate-spin text-lavender-400" />
            </div>
          ) : items.length === 0 ? (
            <div className="text-sm text-gray-500 p-6 rounded-2xl bg-white border border-gray-100">
              Nenhuma notificação por enquanto.
            </div>
          ) : (
            items.map((n) => (
              <button
                key={n.id}
                onClick={() => markRead(n.id)}
                data-testid={`notif-${n.id}`}
                className={`w-full text-left p-4 rounded-2xl border transition-colors duration-200 ${
                  n.read ? "bg-white border-gray-100" : "bg-lavender-50 border-lavender-200"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="font-semibold text-gray-900">{n.title}</div>
                  {!n.read && <Badge className="bg-lavender-300 text-gray-900 hover:bg-lavender-300">nova</Badge>}
                </div>
                <div className="text-sm text-gray-600 mt-1">{n.body}</div>
                <div className="text-xs text-gray-400 mt-2">{new Date(n.created_at).toLocaleString("pt-BR")}</div>
              </button>
            ))
          )}
        </div>
      </SheetContent>
    </Sheet>
  );
}

export default function Layout() {
  const { user, logout, bootstrap } = useAuth();
  const nav = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (user === null) bootstrap();
  }, [user, bootstrap]);

  if (!user) return null;

  const initials = (user.name || user.email || "?")
    .split(" ").map((s) => s[0]).slice(0, 2).join("").toUpperCase();

  return (
    <div className="min-h-screen flex bg-background">
      <aside className="hidden lg:flex w-72 bg-white border-r border-gray-100 flex-col sticky top-0 h-screen">
        <SidebarInner user={user} />
      </aside>

      <div className="flex-1 min-w-0">
        <header className="sticky top-0 z-30 glass border-b border-gray-200/60">
          <div className="flex items-center justify-between px-4 sm:px-6 py-3">
            <div className="flex items-center gap-3">
              <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
                <SheetTrigger asChild>
                  <Button variant="ghost" size="icon" className="lg:hidden" data-testid="mobile-menu-toggle">
                    <Menu className="h-5 w-5" />
                  </Button>
                </SheetTrigger>
                <SheetContent side="left" className="p-0 w-80">
                  <SidebarInner user={user} onNavigate={() => setMobileOpen(false)} />
                </SheetContent>
              </Sheet>
              <div className="font-display font-semibold text-gray-900">
                Olá, <span className="text-lavender-500">{(user.name || user.email).split(" ")[0]}</span>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <NotificationsBell />
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" className="rounded-full p-1 pr-3 gap-2" data-testid="user-menu">
                    <Avatar className="h-8 w-8">
                      <AvatarImage src={user.photo_url || ""} alt={user.name || ""} />
                      <AvatarFallback className="bg-lavender-200 text-gray-900 text-xs font-bold">{initials}</AvatarFallback>
                    </Avatar>
                    <span className="hidden sm:inline text-sm font-medium">{(user.name || user.email).split(" ")[0]}</span>
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="rounded-2xl">
                  <DropdownMenuLabel>{user.email}</DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  {user.role === "berezete" && (
                    <DropdownMenuItem onClick={() => nav("/profile")} data-testid="menu-profile">
                      <User className="h-4 w-4 mr-2" /> Meu Perfil
                    </DropdownMenuItem>
                  )}
                  <DropdownMenuItem onClick={async () => { await logout(); nav("/login"); }} data-testid="menu-logout">
                    <LogOut className="h-4 w-4 mr-2" /> Sair
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </div>
        </header>

        <main className="px-4 sm:px-6 lg:px-10 py-6 lg:py-10 max-w-[1400px]">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
