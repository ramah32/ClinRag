import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Plus, Loader2, User } from 'lucide-react';
import api from '../services/api';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

const formatDate = (dateString) => {
  if (!dateString) return '-';
  const parts = dateString.split('-');
  if (parts.length !== 3) return dateString;
  const [year, month, day] = parts;
  return `${day}/${month}/${year}`;
};

export default function PatientList() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchPatients = async () => {
      try {
        const response = await api.get('/patients');
        setPatients(response.data);
      } catch (err) {
        setError('Failed to load patients.');
      } finally {
        setLoading(false);
      }
    };
    fetchPatients();
  }, []);

  const filteredPatients = patients.filter(patient => {
    const full = `${patient.first_name} ${patient.last_name}`.toLowerCase();
    const term = searchTerm.toLowerCase();
    return full.includes(term) || patient.id.toString().includes(term);
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-4xl font-extrabold tracking-tight gradient-text">ClinRAG Patient Roster</h1>
          <p className="text-muted-foreground mt-1 text-lg font-medium">Manage all clinical records across the ClinRAG network.</p>
        </div>
        {localStorage.getItem('role') !== 'nurse' && (
          <Button onClick={() => navigate('/patients/new')} className="flex items-center gap-2">
            <Plus className="h-4 w-4" />
            Add Patient
          </Button>
        )}
      </div>

      <Card>
        <CardHeader className="pb-3 border-b border-border/50">
          <div className="flex items-center">
            <div className="relative w-full max-w-sm">
              <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search by name or ID..."
                className="pl-9"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          {loading ? (
            <div className="flex justify-center p-12">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
            </div>
          ) : error ? (
            <div className="p-8 text-center text-destructive">{error}</div>
          ) : filteredPatients.length === 0 ? (
            <div className="p-12 text-center text-muted-foreground">
              <User className="mx-auto h-12 w-12 text-muted-foreground/30 mb-3" />
              <p>No patients found.</p>
            </div>
          ) : (
            <div className="relative w-full overflow-auto">
              <table className="w-full caption-bottom text-sm">
                <thead className="[&_tr]:border-b bg-muted/30">
                  <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                    <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground w-[100px]">ID</th>
                    <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Name</th>
                    <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Date of Birth</th>
                    <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Age/Gender</th>
                    <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">Conditions</th>
                    <th className="h-12 px-4 text-right align-middle font-medium text-muted-foreground">Action</th>
                  </tr>
                </thead>
                <tbody className="[&_tr:last-child]:border-0 text-left">
                  {filteredPatients.map(patient => (
                    <tr 
                      key={patient.id} 
                      className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted cursor-pointer"
                      onClick={() => navigate(`/patients/${patient.id}`)}
                    >
                      <td className="p-4 align-middle font-mono font-medium">{patient.id}</td>
                      <td className="p-4 align-middle font-semibold">
                        {patient.first_name} {patient.last_name}
                      </td>
                      <td className="p-4 align-middle text-muted-foreground font-mono">
                        {formatDate(patient.date_of_birth)}
                      </td>
                      <td className="p-4 align-middle text-muted-foreground">
                        {patient.age} y/o • {patient.gender}
                      </td>
                      <td className="p-4 align-middle">
                        <Badge variant="secondary" className="px-2 py-0.5 font-normal">
                          {patient.conditions?.length || 0} active
                        </Badge>
                      </td>
                      <td className="p-4 align-middle text-right">
                        <Button variant="ghost" size="sm" className="h-8 shadow-none hover:bg-primary/10">View details</Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
