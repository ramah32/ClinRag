import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Loader2, Plus, Sparkles, Activity, Pill, User, Trash2, Printer, History, Edit2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { toast } from 'react-hot-toast';
import api from '../services/api';
import { Button } from '../components/ui/Button';
import { Input, Textarea } from '../components/ui/Input';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export default function PatientProfile() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patient, setPatient] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const userRole = localStorage.getItem('role');

  // Edit Patient State
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({ first_name: '', last_name: '', date_of_birth: '', gender: '' });

  // Forms states
  const [addingCondition, setAddingCondition] = useState(false);
  const [condData, setCondData] = useState({ name: '', diagnosed_at: '', notes: '' });
  
  const [addingMed, setAddingMed] = useState(false);
  const [medData, setMedData] = useState({ name: '', dosage: '', frequency: '', start_date: '', end_date: '', notes: '' });

  // AI states
  const [aiForm, setAiForm] = useState({ symptoms: '', diagnosis: '', proposed_medications: '' });
  const [aiLoading, setAiLoading] = useState(false);
  const [aiReport, setAiReport] = useState(null);
  const [showHistory, setShowHistory] = useState(false);

  const fetchPatient = async () => {
    try {
      const response = await api.get(`/patients/${id}`);
      setPatient(response.data);
      setEditForm({
        first_name: response.data.first_name,
        last_name: response.data.last_name,
        date_of_birth: response.data.date_of_birth,
        gender: response.data.gender
      });
    } catch (err) {
      setError('Patient not found or error loading data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPatient();
  }, [id]);

  const handlePrint = () => {
    window.print();
  };

  const handleEditPatient = async (e) => {
    e.preventDefault();
    try {
      await api.put(`/patients/${id}`, editForm);
      setIsEditing(false);
      toast.success("Patient details updated successfully");
      fetchPatient();
    } catch (err) {
      toast.error("Failed to update patient details");
    }
  };

  const handleAddCondition = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/patients/${id}/conditions`, condData);
      setAddingCondition(false);
      setCondData({ name: '', diagnosed_at: '', notes: '' });
      toast.success("Condition added");
      fetchPatient();
    } catch (err) {
      toast.error("Failed to add condition");
    }
  };

  const handleDeleteCondition = async (condId) => {
    try {
      await api.delete(`/patients/${id}/conditions/${condId}`);
      toast.success("Condition removed");
      fetchPatient();
    } catch (err) {
      toast.error("Failed to delete condition");
    }
  };

  const handleAddMed = async (e) => {
    e.preventDefault();
    try {
      await api.post(`/patients/${id}/medications`, medData);
      setAddingMed(false);
      setMedData({ name: '', dosage: '', frequency: '', start_date: '', end_date: '', notes: '' });
      toast.success("Medication added");
      fetchPatient();
    } catch (err) {
      toast.error("Failed to add medication");
    }
  };

  const handleDeleteMed = async (medId) => {
    try {
      await api.delete(`/patients/${id}/medications/${medId}`);
      toast.success("Medication removed");
      fetchPatient();
    } catch (err) {
      toast.error("Failed to delete medication");
    }
  };

  const handleAnalyze = async () => {
    setAiLoading(true);
    setAiReport(null);
    setShowHistory(false);
    
    const payload = {
      patient_id: parseInt(id),
      symptoms: aiForm.symptoms.split(',').map(s => s.trim()).filter(Boolean),
      diagnosis: aiForm.diagnosis,
      proposed_medications: aiForm.proposed_medications.split(',').map(s => s.trim()).filter(Boolean)
    };

    try {
      const resp = await api.post('/ai/analyze', payload);
      setAiReport(resp.data.result);
      toast.success("Clinical Consultation Generated!");
      // Automatically refetch to capture the new log
      fetchPatient();
    } catch (err) {
      toast.error("Failed to run AI analysis.");
    } finally {
      setAiLoading(false);
    }
  };

  if (loading) return <div className="flex h-[60vh] items-center justify-center"><Loader2 className="h-8 w-8 animate-spin" /></div>;
  if (error) return <div className="p-8 text-center text-destructive">{error}</div>;

  return (
    <div className="space-y-6 fade-in pb-12 relative">
      {/* Edit Patient Modal Inline */}
      {isEditing && (
        <div className="absolute inset-x-0 -top-4 z-50 p-6 bg-card border rounded-2xl shadow-2xl animate-in slide-in-from-top-4">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-xl font-bold">Edit Patient Demographics</h3>
            <Button variant="ghost" onClick={() => setIsEditing(false)}>Close</Button>
          </div>
          <form onSubmit={handleEditPatient} className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-bold text-foreground/80 uppercase">First Name</label>
              <Input required value={editForm.first_name} onChange={e => setEditForm({...editForm, first_name: e.target.value})} />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-bold text-foreground/80 uppercase">Last Name</label>
              <Input required value={editForm.last_name} onChange={e => setEditForm({...editForm, last_name: e.target.value})} />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-bold text-foreground/80 uppercase">Date of Birth</label>
              <Input type="date" required value={editForm.date_of_birth} onChange={e => setEditForm({...editForm, date_of_birth: e.target.value})} />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-bold text-foreground/80 uppercase">Gender</label>
              <Input required value={editForm.gender} onChange={e => setEditForm({...editForm, gender: e.target.value})} />
            </div>
            <div className="col-span-2 pt-2">
              <Button type="submit" className="w-full">Save Changes</Button>
            </div>
          </form>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b pb-6">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" onClick={() => navigate(-1)} className="rounded-full shadow-none border hover:bg-muted print-hidden bg-background">
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div>
            <h1 className="text-3xl font-extrabold tracking-tight">{patient.first_name} {patient.last_name}</h1>
            <div className="flex items-center gap-3 mt-1.5 text-sm font-medium text-muted-foreground">
              <span className="flex items-center gap-1"><User className="h-4 w-4" /> ID: {patient.id}</span>
              <span>•</span>
              <span>DOB: {patient.date_of_birth} ({patient.age} y/o)</span>
              <span>•</span>
              <span>{patient.gender}</span>
              <span className="opacity-0 print:opacity-100 print:inline-block"> • Date: {new Date().toLocaleDateString()}</span>
            </div>
          </div>
        </div>
        <div className="flex gap-2 shrink-0">
          {userRole !== 'nurse' && (
            <Button onClick={() => setIsEditing(true)} variant="secondary" className="print-hidden">
              <Edit2 className="h-4 w-4 mr-2" />
              Edit
            </Button>
          )}
          <Button onClick={handlePrint} variant="outline" className="print-hidden">
            <Printer className="h-4 w-4 mr-2" />
            Export Record
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Conditions Card */}
        <Card className="glass shadow-lg">
          <CardHeader className="flex flex-row items-center justify-between pb-4 border-b">
            <CardTitle className="text-lg flex items-center gap-2 font-bold"><Activity className="h-5 w-5 text-destructive" /> Conditions</CardTitle>
            {userRole !== 'nurse' && (
              <Button size="sm" variant="secondary" onClick={() => setAddingCondition(!addingCondition)} className="h-8 rounded-lg print-hidden">
                <Plus className="h-4 w-4 mr-1" /> Add
              </Button>
            )}
          </CardHeader>
          <CardContent className="pt-6">
            {addingCondition && (
              <form onSubmit={handleAddCondition} className="mb-6 bg-muted/40 p-4 rounded-xl space-y-3 border text-sm print-hidden shadow-inner">
                <Input required placeholder="Condition Name" value={condData.name} onChange={e => setCondData({...condData, name: e.target.value})} />
                <Input required type="date" value={condData.diagnosed_at} onChange={e => setCondData({...condData, diagnosed_at: e.target.value})} />
                <Input placeholder="Notes" value={condData.notes} onChange={e => setCondData({...condData, notes: e.target.value})} />
                <div className="flex gap-2 pt-2">
                  <Button type="submit" size="sm" className="rounded-lg">Save</Button>
                  <Button type="button" variant="ghost" size="sm" onClick={() => setAddingCondition(false)} className="rounded-lg">Cancel</Button>
                </div>
              </form>
            )}
            
            {patient.conditions?.length === 0 ? (
              <p className="text-sm font-medium text-muted-foreground/60 text-center py-6">No conditions recorded.</p>
            ) : (
              <ul className="space-y-3">
                {patient.conditions?.map(c => (
                  <li key={c.id} className="flex justify-between items-start border rounded-xl bg-card p-4 hover:shadow-sm transition-shadow">
                    <div>
                      <p className="font-bold text-[15px]">{c.name}</p>
                      <div className="flex items-center gap-2 mt-0.5">
                        <p className="text-xs font-semibold text-muted-foreground">Diagnosed: {c.diagnosed_at}</p>
                        {c.created_by_name && (
                          <Badge variant="outline" className="text-[10px] py-0">{c.created_by_name}</Badge>
                        )}
                      </div>
                      {c.notes && <p className="text-sm mt-2 text-foreground/80">{c.notes}</p>}
                    </div>
                    {userRole !== 'nurse' && (
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-destructive rounded-lg print-hidden shrink-0" onClick={() => handleDeleteCondition(c.id)}>
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        {/* Medications Card */}
        <Card className="glass shadow-lg">
          <CardHeader className="flex flex-row items-center justify-between pb-4 border-b">
            <CardTitle className="text-lg flex items-center gap-2 font-bold"><Pill className="h-5 w-5 text-indigo-500" /> Medications</CardTitle>
            {userRole !== 'nurse' && (
              <Button size="sm" variant="secondary" onClick={() => setAddingMed(!addingMed)} className="h-8 rounded-lg print-hidden">
                <Plus className="h-4 w-4 mr-1" /> Add
              </Button>
            )}
          </CardHeader>
          <CardContent className="pt-6">
             {addingMed && (
              <form onSubmit={handleAddMed} className="mb-6 bg-muted/40 p-4 rounded-xl space-y-3 border text-sm print-hidden shadow-inner">
                <Input required placeholder="Medication Name" value={medData.name} onChange={e => setMedData({...medData, name: e.target.value})} />
                <div className="grid grid-cols-2 gap-3">
                  <Input required placeholder="Dosage (e.g. 10mg)" value={medData.dosage} onChange={e => setMedData({...medData, dosage: e.target.value})} />
                  <Input required placeholder="Frequency" value={medData.frequency} onChange={e => setMedData({...medData, frequency: e.target.value})} />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <Input required type="date" title="Start Date" value={medData.start_date} onChange={e => setMedData({...medData, start_date: e.target.value})} />
                  <Input required type="date" title="End Date" value={medData.end_date} onChange={e => setMedData({...medData, end_date: e.target.value})} />
                </div>
                <Input placeholder="Notes" value={medData.notes} onChange={e => setMedData({...medData, notes: e.target.value})} />
                <div className="flex gap-2 pt-2">
                  <Button type="submit" size="sm" className="rounded-lg">Save</Button>
                  <Button type="button" variant="ghost" size="sm" onClick={() => setAddingMed(false)} className="rounded-lg">Cancel</Button>
                </div>
              </form>
            )}

            {patient.medications?.length === 0 ? (
              <p className="text-sm font-medium text-muted-foreground/60 text-center py-6">No medications recorded.</p>
            ) : (
              <ul className="space-y-3">
                {patient.medications?.map(m => (
                  <li key={m.id} className="flex justify-between items-start border rounded-xl bg-card p-4 hover:shadow-sm transition-shadow">
                    <div>
                      <div className="flex items-center gap-2">
                        <p className="font-bold text-[15px]">{m.name}</p>
                        <Badge variant="outline" className="px-2">{m.dosage}</Badge>
                      </div>
                      <div className="flex items-center gap-2 mt-1">
                        <p className="text-xs font-semibold text-muted-foreground">Freq: {m.frequency}</p>
                        {m.created_by_name && (
                          <Badge className="bg-indigo-500/10 text-indigo-500 hover:bg-indigo-500/20 text-[10px] py-0 border-none">Rx: {m.created_by_name}</Badge>
                        )}
                      </div>
                      <p className="text-xs font-semibold text-muted-foreground mt-0.5">Duration: {m.start_date} to {m.end_date}</p>
                      {m.notes && <p className="text-sm mt-2 text-foreground/80">{m.notes}</p>}
                    </div>
                    {userRole !== 'nurse' && (
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-destructive rounded-lg print-hidden shrink-0" onClick={() => handleDeleteMed(m.id)}>
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>

      {/* AI Analysis Panel */}
      <Card className="border border-indigo-200/60 shadow-xl overflow-hidden mt-10 print:mt-12 bg-white/50 backdrop-blur-3xl print-hidden">
        <div className="bg-gradient-to-r from-indigo-50 to-blue-50/50 dark:from-indigo-950/40 dark:to-blue-900/20 border-b p-6 md:p-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold flex items-center gap-2 text-indigo-900 dark:text-indigo-300">
              <Sparkles className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
              AI Clinical Consultation
            </h2>
            <p className="text-sm font-medium text-indigo-700/80 dark:text-indigo-400/80 mt-1">
              Leverage RAG intelligence to generate robust diagnostic strategies.
            </p>
          </div>
          <Button 
            variant="outline" 
            className="rounded-xl border-indigo-200 text-indigo-700 hover:bg-indigo-50"
            onClick={() => setShowHistory(!showHistory)}
          >
            <History className="h-4 w-4 mr-2" />
            {showHistory ? "New Analysis" : "View History"}
          </Button>
        </div>
        
        <CardContent className="p-6 md:p-8">
          {showHistory ? (
            <div className="space-y-6">
              <h3 className="font-bold text-lg border-b pb-2">Past Consultation Logs</h3>
              {!patient.ai_reports || patient.ai_reports.length === 0 ? (
                <div className="text-center p-12 text-muted-foreground font-medium bg-muted/20 border rounded-2xl">
                  No previous AI logs found for this patient.
                </div>
              ) : (
                <div className="flex flex-col gap-6">
                  {patient.ai_reports.slice().reverse().map(report => (
                    <div key={report.id} className="border rounded-2xl p-6 bg-card shadow-sm">
                      <div className="text-xs font-bold text-muted-foreground mb-4 uppercase tracking-wider">
                        Log #{report.id} • {new Date(report.created_at).toLocaleString()}
                      </div>
                      <div className="grid grid-cols-3 gap-4 mb-6 p-4 bg-muted/40 rounded-xl text-sm border">
                        <div><strong className="block mb-1 text-muted-foreground">Symptoms</strong> {report.symptoms || "None"}</div>
                        <div><strong className="block mb-1 text-muted-foreground">Proposed Diagnosis</strong> {report.diagnosis || "None"}</div>
                        <div><strong className="block mb-1 text-muted-foreground">Medications</strong> {report.proposed_medications || "None"}</div>
                      </div>
                      <div className="prose prose-sm max-w-none prose-indigo dark:prose-invert">
                        <ReactMarkdown>{report.report_text}</ReactMarkdown>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-5 gap-8 lg:gap-10">
              <div className="lg:col-span-2 space-y-5">
                <div>
                  <label className="text-sm font-bold text-foreground/80 mb-1.5 block">Symptoms (Comma Separated)</label>
                  <Textarea 
                    placeholder="e.g. fever, headaches, muscle pain..."
                    value={aiForm.symptoms}
                    onChange={e => setAiForm({...aiForm, symptoms: e.target.value})}
                  />
                </div>
                <div>
                  <label className="text-sm font-bold text-foreground/80 mb-1.5 block">Proposed Diagnosis</label>
                  <Input 
                    placeholder="e.g. Viral Infection"
                    value={aiForm.diagnosis}
                    onChange={e => setAiForm({...aiForm, diagnosis: e.target.value})}
                  />
                </div>
                <div>
                  <label className="text-sm font-bold text-foreground/80 mb-1.5 block">Proposed Medications (Comma Separated)</label>
                  <Textarea 
                    className="min-h-[80px]"
                    placeholder="e.g. Paracetamol, Ibuprofen"
                    value={aiForm.proposed_medications}
                    onChange={e => setAiForm({...aiForm, proposed_medications: e.target.value})}
                  />
                </div>
                <Button 
                  onClick={handleAnalyze} 
                  disabled={aiLoading} 
                  className="w-full h-12 bg-indigo-600 hover:bg-indigo-700 hover:scale-[1.01] text-white shadow-indigo-600/30 mt-4 rounded-xl"
                >
                  {aiLoading ? <Loader2 className="h-5 w-5 animate-spin mr-2" /> : <Sparkles className="h-5 w-5 mr-2" />}
                  Generate Analysis
                </Button>
              </div>

              <div className="lg:col-span-3 bg-muted/20 rounded-2xl border p-6 lg:p-8 min-h-[400px]">
                {aiLoading ? (
                  <div className="flex flex-col items-center justify-center h-full space-y-6 text-indigo-600">
                    <Loader2 className="h-10 w-10 animate-spin" />
                    <p className="font-bold text-lg animate-pulse tracking-wide">Compiling semantic knowledge...</p>
                  </div>
                ) : aiReport ? (
                  <div className="prose prose-sm md:prose-base max-w-none prose-indigo dark:prose-invert">
                    <div className="mb-6 p-4 bg-indigo-50 dark:bg-indigo-900/30 rounded-xl border border-indigo-100 dark:border-indigo-800 text-xs text-indigo-800 dark:text-indigo-300 font-bold tracking-wider uppercase flex items-center justify-between">
                      <span>Live Session • Not Saved to Logs Yet</span>
                    </div>
                    <ReactMarkdown>{aiReport}</ReactMarkdown>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-full text-muted-foreground/60 space-y-4">
                    <Sparkles className="h-12 w-12 opacity-20" />
                    <p className="text-center font-medium max-w-sm">Provide context parameters and generate an analysis session to view the results here.</p>
                  </div>
                )}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Print-Only AI Log View Generator */}
      {/* When printed, we inject the most severe/recent AI analysis strictly into the document so it reads like an EHR */}
      {patient.ai_reports && patient.ai_reports.length > 0 && (
        <div className="hidden print:block mt-8 border-t-2 border-black pt-6">
          <h2 className="text-2xl font-bold mb-4">Latest Consultation Summary</h2>
          <div className="text-xs mb-4">Log #{patient.ai_reports[patient.ai_reports.length - 1].id} • Generated {new Date(patient.ai_reports[patient.ai_reports.length - 1].created_at).toLocaleString()}</div>
          <div className="text-sm leading-relaxed whitespace-pre-wrap">
            {patient.ai_reports[patient.ai_reports.length - 1].report_text}
          </div>
        </div>
      )}
      
    </div>
  );
}
