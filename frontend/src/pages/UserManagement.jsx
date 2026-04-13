import React, { useState, useEffect } from 'react';
import { Shield, ShieldAlert, Loader2, UserPlus, Pencil, Trash2, HeartPulse } from 'lucide-react';
import { toast } from 'react-hot-toast';
import api from '../services/api';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export default function UserManagement() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Modal states
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingUserId, setEditingUserId] = useState(null);
  const [formData, setFormData] = useState({ username: '', password: '', role: 'doctor', first_name: '', last_name: '' });
  const [formLoading, setFormLoading] = useState(false);

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const resp = await api.get('/users');
      setUsers(resp.data);
    } catch (err) {
      setError('Failed to fetch system users.');
    } finally {
      setLoading(false);
    }
  };

  const openCreate = () => {
    setEditingUserId(null);
    setFormData({ username: '', password: '', role: 'doctor', first_name: '', last_name: '' });
    setIsModalOpen(true);
  };

  const openEdit = (user) => {
    setEditingUserId(user.id);
    setFormData({ 
      username: user.username, 
      password: '', 
      role: user.role,
      first_name: user.first_name || '',
      last_name: user.last_name || ''
    });
    setIsModalOpen(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormLoading(true);
    try {
      // Backend expects null for admins if empty, or just strings
      const payload = { ...formData };
      if (payload.role === 'admin') {
         payload.first_name = null;
         payload.last_name = null;
      }
      if (editingUserId) {
        await api.put(`/users/${editingUserId}`, payload);
        toast.success('User updated successfully');
      } else {
        await api.post('/users', payload);
        toast.success('User created successfully');
      }
      setIsModalOpen(false);
      fetchUsers();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'An error occurred during submission.');
    } finally {
      setFormLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if(!window.confirm("Are you sure you want to permanently delete this user?")) return;
    try {
      await api.delete(`/users/${id}`);
      toast.success('User deleted permanently');
      fetchUsers();
    } catch (err) {
      toast.error('Failed to delete user.');
    }
  };

  return (
    <div className="space-y-8 fade-in">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-4xl font-extrabold tracking-tight gradient-text">ClinRAG Authorized Users</h1>
          <p className="text-muted-foreground mt-2 font-medium">Manage access control across the ClinRAG platform.</p>
        </div>
        <Button onClick={openCreate} className="flex items-center gap-2 rounded-xl">
          <UserPlus className="h-5 w-5" />
          Add Professional
        </Button>
      </div>

      <Card className="glass shadow-xl shadow-primary/5 border-white/40">
        <CardContent className="p-0">
          {loading ? (
            <div className="flex justify-center p-16">
              <Loader2 className="h-10 w-10 animate-spin text-primary" />
            </div>
          ) : error ? (
            <div className="p-12 text-center text-destructive font-semibold text-lg">{error}</div>
          ) : (
            <div className="relative w-full overflow-auto">
              <table className="w-full caption-bottom text-sm">
                <thead className="[&_tr]:border-b border-border/60 bg-muted/30">
                  <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                    <th className="h-14 px-6 text-left align-middle font-semibold text-muted-foreground w-[100px]">ID</th>
                    <th className="h-14 px-6 text-left align-middle font-semibold text-muted-foreground">Username</th>
                    <th className="h-14 px-6 text-left align-middle font-semibold text-muted-foreground">Professional Name</th>
                    <th className="h-14 px-6 text-left align-middle font-semibold text-muted-foreground">Role</th>
                    <th className="h-14 px-6 text-right align-middle font-semibold text-muted-foreground">Actions</th>
                  </tr>
                </thead>
                <tbody className="[&_tr:last-child]:border-0 text-left font-medium">
                  {users.map(user => (
                    <tr key={user.id} className="border-b border-border/40 transition-colors hover:bg-muted/40">
                      <td className="p-6 align-middle font-mono font-bold text-muted-foreground/70">{user.id}</td>
                      <td className="p-6 align-middle text-base font-bold">
                        {user.username}
                      </td>
                      <td className="p-6 align-middle text-muted-foreground">
                        {user.first_name || user.last_name ? (
                           <span className="font-medium text-foreground">{user.first_name} {user.last_name}</span>
                        ) : (
                           <span className="opacity-50">—</span>
                        )}
                      </td>
                      <td className="p-6 align-middle">
                        <Badge 
                          variant={user.role === 'admin' ? 'destructive' : user.role === 'nurse' ? 'secondary' : 'default'}
                          className={`px-3 py-1 font-bold text-xs uppercase tracking-wider ${user.role === 'nurse' ? 'bg-indigo-100 text-indigo-700 hover:bg-indigo-200' : ''}`}
                        >
                          {user.role === 'admin' && <ShieldAlert className="h-3 w-3 mr-1.5" />}
                          {user.role === 'doctor' && <Shield className="h-3 w-3 mr-1.5" />}
                          {user.role === 'nurse' && <HeartPulse className="h-3 w-3 mr-1.5" />}
                          {user.role}
                        </Badge>
                      </td>
                      <td className="p-6 align-middle text-right">
                        <div className="flex justify-end gap-2">
                          <Button variant="outline" size="icon" onClick={() => openEdit(user)} className="rounded-xl h-9 w-9">
                            <Pencil className="h-4 w-4" />
                          </Button>
                          <Button variant="destructive" size="icon" onClick={() => handleDelete(user.id)} className="rounded-xl h-9 w-9 shadow-destructive/20">
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Modal - built inline for simplicity instead of a separate complex portal component */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm animate-in fade-in duration-200">
          <Card className="w-full max-w-md shadow-2xl scale-in-center">
            <CardHeader className="bg-muted/30 border-b">
              <CardTitle>{editingUserId ? 'Edit User' : 'Create New User'}</CardTitle>
            </CardHeader>
            <CardContent className="pt-6">
              <form onSubmit={handleSubmit} className="space-y-5">
                <div className="space-y-2">
                  <label className="text-sm font-semibold">Username</label>
                  <Input 
                    value={formData.username} 
                    onChange={e => setFormData({...formData, username: e.target.value})} 
                    required 
                  />
                </div>
                
                {formData.role !== 'admin' && (
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-semibold">First Name</label>
                      <Input 
                        value={formData.first_name} 
                        onChange={e => setFormData({...formData, first_name: e.target.value})} 
                        required={formData.role !== 'admin'}
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-semibold">Last Name</label>
                      <Input 
                        value={formData.last_name} 
                        onChange={e => setFormData({...formData, last_name: e.target.value})} 
                        required={formData.role !== 'admin'}
                      />
                    </div>
                  </div>
                )}

                <div className="space-y-2">
                  <label className="text-sm font-semibold">
                    Password {editingUserId && <span className="font-normal text-muted-foreground">(leave blank to keep current)</span>}
                  </label>
                  <Input 
                    type="password"
                    value={formData.password} 
                    onChange={e => setFormData({...formData, password: e.target.value})} 
                    required={!editingUserId}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-semibold">Role</label>
                  <select
                    value={formData.role}
                    onChange={e => {
                      const newRole = e.target.value;
                      if (newRole === 'admin') {
                        setFormData({...formData, role: newRole, first_name: '', last_name: ''});
                      } else {
                        setFormData({...formData, role: newRole});
                      }
                    }}
                    className="flex h-11 w-full rounded-xl border border-input bg-card px-4 py-2 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:border-primary"
                  >
                    <option value="doctor">Doctor</option>
                    <option value="nurse">Nurse</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>
                <div className="flex justify-end gap-3 pt-6 border-t mt-6">
                  <Button type="button" variant="ghost" onClick={() => setIsModalOpen(false)}>
                    Cancel
                  </Button>
                  <Button type="submit" disabled={formLoading}>
                    {formLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                    {editingUserId ? 'Save Changes' : 'Create User'}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
