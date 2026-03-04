"use client";

import React, { useEffect, useState } from "react";
import { UserPlus, Trash2, X, UserCheck, Clock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Session, User, fetchInscriptionsBySession, createInscription, deleteInscription } from "@/lib/api";
import { useToast } from "@/components/ui/toast";

interface InscriptionsModalProps {
    session: Session;
    allStudents: User[];
    onClose: () => void;
    onUpdate: () => void;
}

export function InscriptionsModal({ session, allStudents, onClose, onUpdate }: InscriptionsModalProps) {
    const { toast } = useToast();
    const [inscriptions, setInscriptions] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [selectedStudentId, setSelectedStudentId] = useState<string>("");

    const loadInscriptions = async () => {
        setLoading(true);
        try {
            const res = await fetchInscriptionsBySession(session.id);
            setInscriptions(res.items || []);
        } catch (err) {
            console.error("Failed to fetch inscriptions:", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadInscriptions();
    }, [session.id]);

    const handleAddInscription = async () => {
        if (!selectedStudentId) return;
        try {
            await createInscription({
                user_id: parseInt(selectedStudentId),
                session_id: session.id,
            });
            toast({ title: "Succès", description: "Inscription réussie.", variant: "success" });
            setSelectedStudentId("");
            loadInscriptions();
            onUpdate();
        } catch (err: any) {
            toast({ title: "Erreur", description: err.message || "Impossible d'inscrire l'étudiant.", variant: "destructive" });
        }
    };

    const handleDeleteInscription = async (id: number) => {
        try {
            await deleteInscription(id);
            toast({ title: "Succès", description: "Inscription supprimée.", variant: "success" });
            loadInscriptions();
            onUpdate();
        } catch (err: any) {
            toast({ title: "Erreur", description: err.message || "Impossible de supprimer l'inscription.", variant: "destructive" });
        }
    };

    const enrolledUserIds = new Set(inscriptions.map((i) => i.user_id));
    const availableStudents = allStudents.filter((s) => !enrolledUserIds.has(s.id));

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-300">
            <Card className="w-full max-w-2xl border-none glass-card shadow-2xl overflow-hidden relative animate-in zoom-in-95 duration-300">
                <Button
                    variant="ghost"
                    size="sm"
                    className="absolute right-4 top-4 h-8 w-8 p-0 rounded-full hover:bg-zinc-100 dark:hover:bg-white/10"
                    onClick={onClose}
                >
                    <X size={16} />
                </Button>

                <CardHeader className="p-8 pb-4">
                    <CardTitle className="text-2xl font-black tracking-tight flex items-center gap-3">
                        <UserCheck className="text-[#CE0033]" size={24} />
                        Gestion des Inscriptions
                    </CardTitle>
                    <CardDescription className="text-zinc-500 dark:text-zinc-600 mt-1">
                        {session.formation?.title} — {new Date(session.date_debut).toLocaleDateString()}
                    </CardDescription>
                </CardHeader>

                <CardContent className="p-8 pt-0">
                    {/* Add Form */}
                    <div className="flex gap-2 mb-8 mt-4">
                        <select
                            className="flex-1 h-10 px-3 rounded-xl border border-zinc-200 dark:border-white/10 bg-zinc-50 dark:bg-zinc-900 text-sm focus:outline-none focus:ring-2 focus:ring-[#CE0033]/20"
                            value={selectedStudentId}
                            onChange={(e) => setSelectedStudentId(e.target.value)}
                        >
                            <option value="">Sélectionner un étudiant...</option>
                            {availableStudents.map((s) => (
                                <option key={s.id} value={s.id}>
                                    {s.surname} {s.name} ({s.email})
                                </option>
                            ))}
                        </select>
                        <Button
                            className="bg-[#CE0033] hover:bg-[#A30029] text-white rounded-xl font-bold gap-2"
                            onClick={handleAddInscription}
                            disabled={!selectedStudentId}
                        >
                            <UserPlus size={16} />
                            Inscrire
                        </Button>
                    </div>

                    {/* Inscriptions Table */}
                    <div className="border border-zinc-100 dark:border-white/5 rounded-2xl overflow-hidden">
                        <Table>
                            <TableHeader>
                                <TableRow className="bg-zinc-50/50 dark:bg-white/[0.02] hover:bg-transparent">
                                    <TableHead className="label-xs text-zinc-400 pl-6">Étudiant</TableHead>
                                    <TableHead className="label-xs text-zinc-400 text-center">Statut</TableHead>
                                    <TableHead className="pr-6" />
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {loading ? (
                                    <TableRow>
                                        <TableCell colSpan={3} className="text-center py-8 text-zinc-400">
                                            Chargement...
                                        </TableCell>
                                    </TableRow>
                                ) : inscriptions.length === 0 ? (
                                    <TableRow>
                                        <TableCell colSpan={3} className="text-center py-8 text-zinc-400">
                                            Aucun inscrit pour le moment.
                                        </TableCell>
                                    </TableRow>
                                ) : inscriptions.map((ins) => (
                                    <TableRow key={ins.id} className="border-zinc-50 dark:border-white/[0.02]">
                                        <TableCell className="pl-6 py-4">
                                            <div className="text-sm font-bold text-zinc-900 dark:text-zinc-100">
                                                {ins.user?.surname} {ins.user?.name}
                                            </div>
                                            <div className="label-xs text-zinc-400">{ins.user?.email}</div>
                                        </TableCell>
                                        <TableCell className="text-center">
                                            <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full label-xs ${ins.statut === "confirmé"
                                                    ? "bg-emerald-500/10 text-emerald-500"
                                                    : "bg-amber-500/10 text-amber-500"
                                                }`}>
                                                {ins.statut === "confirmé" ? <UserCheck size={10} /> : <Clock size={10} />}
                                                {ins.statut === "confirmé" ? "Confirmé" : "En attente"}
                                            </span>
                                        </TableCell>
                                        <TableCell className="pr-6 text-right">
                                            <Button
                                                variant="ghost"
                                                size="sm"
                                                className="h-8 w-8 p-0 rounded-lg text-red-400 hover:bg-red-50 dark:hover:bg-[#CE0033]/10 hover:text-[#CE0033]"
                                                onClick={() => handleDeleteInscription(ins.id)}
                                            >
                                                <Trash2 size={14} />
                                            </Button>
                                        </TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}
