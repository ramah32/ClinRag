import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Loader2 } from 'lucide-react';
import { toast } from 'react-hot-toast';
import api from '../services/api';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '../components/ui/Card';
import logo from '../assets/logo.png';

export default function Login() {
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await api.post('/auth/login', { username, password });
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('role', response.data.role);
      localStorage.setItem('username', response.data.username);
      toast.success(`Welcome back, ${response.data.username}!`);
      navigate('/');
    } catch (err) {
      toast.error('Invalid credentials. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen w-full items-center justify-center bg-[url('https://images.unsplash.com/photo-1551076805-e18690c5e53b?q=80&w=2600&auto=format&fit=crop')] bg-cover bg-center">
      <div className="absolute inset-0 bg-background/80 backdrop-blur-md"></div>
      
      <Card className="w-full max-w-[420px] shadow-2xl border-white/20 glass z-10 fade-in">
        <CardHeader className="space-y-3 pb-8 text-center pt-10">
          <div className="flex justify-center mb-4">
            <div className="bg-white p-2 rounded-2xl shadow-md border border-border/20 flex items-center justify-center h-20 w-64">
              <img src={logo} className="h-full w-full object-contain" alt="ClinRAG Logo" />
            </div>
          </div>
          <CardTitle className="text-3xl font-bold tracking-tight">Secure Access</CardTitle>
          <CardDescription className="text-base text-muted-foreground/80">
            Sign in to the ClinRAG medical workspace.
          </CardDescription>
        </CardHeader>
        <CardContent className="px-8 flex-1">
          <form onSubmit={handleLogin} className="space-y-6">
            <div className="space-y-2">
              <label className="text-sm font-semibold text-foreground/80">Username</label>
              <Input
                type="text"
                placeholder="Enter username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold text-foreground/80">Password</label>
              <Input
                type="password"
                placeholder="••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
            {error && (
              <div className="p-3 mt-4 rounded-xl bg-destructive/10 border border-destructive/20 text-destructive text-sm font-semibold text-center">
                {error}
              </div>
            )}
            <Button type="submit" className="w-full h-12 text-base shadow-primary/30 mt-8" disabled={loading}>
              {loading ? <Loader2 className="mr-2 h-5 w-5 animate-spin" /> : 'Authenticate'}
            </Button>
          </form>
        </CardContent>
        <CardFooter className="justify-center border-t border-border/40 py-6 mt-6">
          <p className="text-sm font-medium text-muted-foreground/70">
            System Admin: <span className="text-primary font-bold">admin / admin</span>
          </p>
        </CardFooter>
      </Card>
    </div>
  );
}
