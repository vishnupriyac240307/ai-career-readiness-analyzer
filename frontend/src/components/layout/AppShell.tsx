import React, { useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart3,
  BrainCircuit,
  ClipboardCheck,
  Compass,
  History,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  ShieldCheck,
  Sparkles,
  Target,
  UserCircle,
  X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, profile, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const isAdmin = user?.role === "admin";

  const studentNav = [
    { to: "/dashboard", label: "Overview", icon: LayoutDashboard },
    { to: "/assessment", label: "Assessment", icon: ClipboardCheck },
    { to: "/skill-gap", label: "Skill Gap", icon: Target },
    { to: "/roadmap", label: "Learning Roadmap", icon: Map },
    { to: "/careers", label: "Career Explorer", icon: Compass },
    { to: "/history", label: "Analysis History", icon: History },
    { to: "/profile", label: "Profile", icon: UserCircle },
  ];

  const adminNav = [
    { to: "/admin", label: "Admin Analytics", icon: BarChart3 },
    { to: "/careers", label: "Career Catalog", icon: Compass },
    { to: "/profile", label: "Account Settings", icon: UserCircle },
  ];

  const navItems = isAdmin ? adminNav : studentNav;

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const currentPageTitle =
    navItems.find((n) => location.pathname.startsWith(n.to))?.label || "Workspace";

  const SidebarContent = () => (
    <div className="flex flex-col h-full bg-[#070D1F] text-slate-300 border-r border-slate-800/80">
      {/* Brand */}
      <Link
        to={isAdmin ? "/admin" : "/dashboard"}
        onClick={() => setMobileOpen(false)}
        className="flex items-center gap-3 px-5 py-5 border-b border-slate-800/70"
      >
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-violet-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
          <BrainCircuit className="w-5 h-5 text-white" />
        </div>
        <div>
          <span className="block text-sm font-bold text-white tracking-tight leading-tight">
            CareerReadiness
          </span>
          <span className="block text-[11px] font-medium text-blue-400">
            AI Analytics Platform
          </span>
        </div>
      </Link>

      {/* Nav Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <div className="px-3 pb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
          {isAdmin ? "Administration" : "Career Workspace"}
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? "bg-gradient-to-r from-blue-600/90 to-violet-600/80 text-white shadow-md shadow-blue-950/50"
                    : "text-slate-400 hover:text-white hover:bg-white/5"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* User Footer */}
      <div className="p-3 m-3 rounded-xl bg-slate-900/90 border border-slate-800/80">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500/20 to-violet-500/20 border border-blue-500/30 flex items-center justify-center text-xs font-bold text-blue-300">
            {user?.full_name
              ?.split(" ")
              .map((n) => n[0])
              .slice(0, 2)
              .join("")
              .toUpperCase() || "ST"}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-semibold text-white truncate">{user?.full_name}</p>
            <p className="text-[11px] text-slate-400 truncate">
              {isAdmin ? "Administrator" : profile?.department || user?.email}
            </p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="mt-3 w-full flex items-center justify-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-300 hover:text-white hover:bg-white/10 border border-slate-800 transition"
        >
          <LogOut className="w-3.5 h-3.5" />
          Sign out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[#070D1F]">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 sticky top-0 h-screen">
        <SidebarContent />
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative z-10 w-64 h-full">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute top-4 right-3 p-1.5 rounded-lg text-slate-400 hover:text-white"
              aria-label="Close navigation"
            >
              <X className="w-5 h-5" />
            </button>
            <SidebarContent />
          </div>
        </div>
      )}

      {/* Main Content Frame */}
      <div className="flex-1 flex flex-col min-w-0 bg-[#F4F7FB] lg:rounded-l-[24px] overflow-hidden shadow-2xl">
        {/* Top Bar */}
        <header className="sticky top-0 z-30 bg-white/85 backdrop-blur-md border-b border-slate-200/80 px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-xl text-slate-600 hover:bg-slate-100"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-base sm:text-lg font-bold text-slate-900 tracking-tight">
                {currentPageTitle}
              </h1>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            {isAdmin ? (
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-violet-50 text-violet-700 border border-violet-200">
                <ShieldCheck className="w-3.5 h-3.5" />
                Admin Console
              </span>
            ) : (
              <Link
                to="/assessment"
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-[#0A132C] text-white hover:bg-blue-700 transition shadow-sm"
              >
                <Sparkles className="w-3.5 h-3.5 text-blue-300" />
                <span className="hidden sm:inline">Run New Assessment</span>
                <span className="sm:hidden">Assess</span>
              </Link>
            )}
          </div>
        </header>

        {/* Page Body */}
        <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
