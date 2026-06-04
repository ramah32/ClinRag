import React, { useEffect, useState } from 'react';
import { Outlet, useNavigate, Link, useLocation } from 'react-router-dom';
import { Users, UserPlus, LogOut, LayoutDashboard, Shield, ChevronRight, Moon, Sun } from 'lucide-react';
import { cn } from '../utils/cn';
import logo from '../assets/logo.png';

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [role, setRole] = useState(null);
  const [username, setUsername] = useState('');
  const [isDark, setIsDark] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const storedRole = localStorage.getItem('role');
    const storedUser = localStorage.getItem('username');
    
    if (!token) {
      navigate('/login');
    } else {
      setRole(storedRole);
      setUsername(storedUser);
    }
    
    // Theme setup
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
      setIsDark(true);
      document.documentElement.classList.add('dark');
    } else {
      setIsDark(false);
      document.documentElement.classList.remove('dark');
    }
  }, [navigate]);

  const toggleTheme = () => {
    setIsDark(!isDark);
    if (!isDark) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    localStorage.removeItem('username');
    navigate('/login');
  };

  const navItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  ];

  if (role !== 'nurse') {
    navItems.push({ name: 'New Patient', path: '/patients/new', icon: UserPlus });
  }

  if (role === 'admin') {
    navItems.push({ name: 'System Users', path: '/users', icon: Shield });
  }

  return (
    <div className="flex h-screen bg-background text-foreground transition-colors duration-300">
      {/* Sidebar */}
      <aside className="w-72 border-r bg-card/80 backdrop-blur-xl flex flex-col shadow-2xl z-10 transition-all duration-300 relative print-hidden">
        <div className="p-6 border-b border-border/50">
          <Link to="/" className="flex flex-col gap-2 group">
            <div className="bg-white p-2 rounded-xl shadow-sm border border-border/40 flex items-center justify-center h-16 w-full group-hover:scale-[1.02] transition-transform">
              <img src={logo} className="h-full w-full object-contain" alt="ClinRAG Logo" />
            </div>
            <div className="px-1 flex items-center justify-between">
              <p className="text-[10px] uppercase font-bold tracking-widest text-muted-foreground/80">Medical Hub</p>
              <span className="inline-flex items-center rounded-full bg-primary/10 px-1.5 py-0.5 text-[8px] font-bold text-primary tracking-normal">RAG v1.0</span>
            </div>
          </Link>
        </div>
        
        <div className="px-6 py-4">
          <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">Main Menu</p>
          <nav className="flex-1 space-y-1.5">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path || (item.path !== '/' && location.pathname.startsWith(item.path));
              
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={cn(
                    "group flex items-center justify-between px-3 py-3 rounded-xl transition-all duration-200 text-sm font-medium",
                    isActive 
                      ? "bg-primary text-primary-foreground shadow-md shadow-primary/20 scale-[1.02]" 
                      : "text-muted-foreground hover:bg-muted hover:text-foreground hover:scale-[1.02]"
                  )}
                >
                  <div className="flex items-center gap-3">
                    <Icon className={cn("h-5 w-5 transition-colors", isActive ? "text-primary-foreground" : "text-muted-foreground group-hover:text-primary")} />
                    {item.name}
                  </div>
                  {isActive && <ChevronRight className="h-4 w-4 opacity-50" />}
                </Link>
              )
            })}
          </nav>
        </div>
        
        <div className="mt-auto p-6 border-t border-border/50 bg-muted/20">
          <div className="flex items-center justify-between mb-4 px-2">
            <div className="flex items-center gap-3">
              <div className="h-9 w-9 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">
                {username?.charAt(0).toUpperCase() || 'U'}
              </div>
              <div>
                <p className="text-sm font-bold">{username || 'User'}</p>
                <p className="text-xs text-muted-foreground capitalize">{role} Role</p>
              </div>
            </div>
            <button 
              onClick={toggleTheme} 
              className="p-2 rounded-xl bg-background border shadow-sm text-foreground/80 hover:text-foreground transition-all hover:scale-105"
              title="Toggle Theme"
            >
              {isDark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
          <button
            onClick={handleLogout}
            className="flex items-center gap-3 px-4 py-2.5 w-full rounded-xl text-sm font-medium text-destructive hover:bg-destructive shadow-sm hover:text-destructive-foreground transition-all duration-200"
          >
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto bg-muted/10 relative">
        {/* Subtle background glow */}
        <div className="absolute top-0 right-0 -mr-20 -mt-20 w-96 h-96 bg-primary/5 rounded-full blur-3xl pointer-events-none"></div>
        
        <div className="container mx-auto p-8 max-w-7xl pt-10 relative z-10 w-full lg:w-[calc(100vw-18rem)]">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
