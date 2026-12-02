import React, { useEffect, useState } from 'react';
import { CalendarClock, CheckCircle2, MessageCircle, RefreshCw, Send, Sparkles, XCircle } from 'lucide-react';
import {
  decideDesignAdjustment,
  fetchAvailability,
  fetchClientAppointments,
  fetchClientScheduleRequests,
  postClientMessage,
  postClientScheduleMessage,
  rescheduleAppointment,
} from '../api';
import { useAppStore } from '../store';
import type { AppointmentRecord, AvailabilitySlot, ScheduleRequestItem } from '../types';

interface Props {
  onGoStudio: () => void;
  onToast: (msg: string) => void;
}

const STATUS_BADGES: Record<string, { label: string; cls: string }> = {
  PENDING_TECH_VALIDATION: { label: '⏳ Revisando tu diseño', cls: 'bg-amber-50 text-amber-800 border-amber-200' },
  PENDING_CLIENT_APPROVAL: { label: '⚡ Ajuste propuesto por tu estilista', cls: 'bg-purple-50 text-purple-800 border-purple-200' },
  CONFIRMED: { label: '✓ Confirmada', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200' },
  CHECKED_IN: { label: '📍 En el estudio', cls: 'bg-blue-50 text-blue-800 border-blue-200' },
  IN_PROGRESS: { label: '✨ En atención', cls: 'bg-indigo-50 text-indigo-800 border-indigo-200' },
  COMPLETED: { label: '★ Completada', cls: 'bg-emerald-100 text-emerald-900 border-emerald-300' },
  CANCELLED: { label: 'Cancelada', cls: 'bg-stone-100 text-stone-600 border-stone-200' },
};

export function AppointmentsTab({ onGoStudio, onToast }: Props) {
  const { slug, bootstrap, clientToken, appointments, setAppointments } = useAppStore();
  const [refreshing, setRefreshing] = useState(false);
  const [draftMessages, setDraftMessages] = useState<Record<string, string>>({});
  const [rescheduleApt, setRescheduleApt] = useState<AppointmentRecord | null>(null);
  const [rescheduleDate, setRescheduleDate] = useState('');
  const [rescheduleSlots, setRescheduleSlots] = useState<AvailabilitySlot[]>([]);
  const [scheduleRequests, setScheduleRequests] = useState<ScheduleRequestItem[]>([]);
  const [reqDrafts, setReqDrafts] = useState<Record<string, string>>({});

  async function refreshList() {
    if (!clientToken) return;
    setRefreshing(true);
    try {
      const [aptRes, reqRes] = await Promise.all([
        fetchClientAppointments(slug, clientToken),
        fetchClientScheduleRequests(slug, clientToken).catch(() => ({ schedule_requests: [] })),
      ]);
      setAppointments(aptRes.appointments);
      setScheduleRequests(reqRes.schedule_requests || []);
    } catch (err: any) {
      onToast(err.message || 'No pudimos actualizar tus citas.');
    } finally {
      setRefreshing(false);
    }
  }

  useEffect(() => {
    refreshList();
  }, [clientToken, slug]);

  async function handleDecision(aptId: string, decision: 'APPROVE_ADJUSTMENT' | 'REJECT_AND_CANCEL') {
    if (!clientToken) return;
    try {
      const updated = await decideDesignAdjustment(slug, clientToken, aptId, decision);
      setAppointments(appointments.map((a) => (a.id === aptId ? updated : a)));
      onToast(decision === 'APPROVE_ADJUSTMENT' ? '¡Ajuste aprobado y cita confirmada!' : 'Cita cancelada.');
    } catch (err: any) {
      onToast(err.message || 'No pudimos registrar tu respuesta.');
    }
  }

  async function handleSendMessage(aptId: string) {
    if (!clientToken) return;
    const text = (draftMessages[aptId] || '').trim();
    if (!text) return;
    try {
      const msg = await postClientMessage(slug, clientToken, aptId, text);
      setAppointments(
        appointments.map((a) => (a.id === aptId ? { ...a, messages: [...(a.messages || []), msg] } : a))
      );
      setDraftMessages((prev) => ({ ...prev, [aptId]: '' }));
    } catch (err: any) {
      onToast(err.message || 'No pudimos enviar el mensaje.');
    }
  }

  async function openReschedule(apt: AppointmentRecord) {
    setRescheduleApt(apt);
    const days = bootstrap?.upcoming_days?.filter((d) => d.is_open) || [];
    const initDate = days[0]?.iso || apt.date;
    setRescheduleDate(initDate);
    try {
      const res = await fetchAvailability(slug, {
        date: initDate,
        service_ids: apt.service_ids,
        professional_id: apt.professional_id,
      });
      setRescheduleSlots(res.slots);
    } catch {
      setRescheduleSlots([]);
    }
  }

  async function loadRescheduleDate(newDate: string) {
    if (!rescheduleApt) return;
    setRescheduleDate(newDate);
    try {
      const res = await fetchAvailability(slug, {
        date: newDate,
        service_ids: rescheduleApt.service_ids,
        professional_id: rescheduleApt.professional_id,
      });
      setRescheduleSlots(res.slots);
    } catch {
      setRescheduleSlots([]);
    }
  }

  async function confirmRescheduleSlot(slot: AvailabilitySlot) {
    if (!rescheduleApt || !clientToken) return;
    try {
      const updated = await rescheduleAppointment(slug, clientToken, rescheduleApt.id, {
        date: rescheduleDate,
        start_time: slot.start_time,
        professional_id: slot.professional_id,
      });
      setAppointments(appointments.map((a) => (a.id === updated.id ? updated : a)));
      setRescheduleApt(null);
      onToast(`Cita reprogramada para el ${updated.date} a las ${slot.label_12h}.`);
    } catch (err: any) {
      onToast(err.message || 'Ese horario se ocupó, elige otro.');
    }
  }

  async function handleSendScheduleMsg(reqId: string) {
    if (!clientToken) return;
    const text = (reqDrafts[reqId] || '').trim();
    if (!text) return;
    try {
      const msg = await postClientScheduleMessage(slug, clientToken, reqId, text);
      setScheduleRequests((prev) =>
        prev.map((r) => (r.id === reqId ? { ...r, messages: [...(r.messages || []), msg] } : r))
      );
      setReqDrafts((p) => ({ ...p, [reqId]: '' }));
    } catch (err: any) {
      onToast(err.message || 'No pudimos enviar tu mensaje.');
    }
  }

  return (
    <div className="w-full max-w-2xl mx-auto px-3.5 pt-2 pb-28 space-y-3.5">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-display font-bold text-xl text-[#1F1A18]">Mis Citas y Diseños</h2>
          <p className="text-xs text-[#6C635E]">Todo seguimiento ocurre directo aquí en tu app.</p>
        </div>
        <button
          type="button"
          onClick={refreshList}
          disabled={refreshing}
          className="min-h-[40px] px-3 rounded-xl bg-white border border-[#EAE1D8] text-xs font-semibold flex items-center gap-1.5"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? 'animate-spin' : ''}`} />
          Actualizar
        </button>
      </div>

      {/* Conversaciones de acuerdo de horario con la dueña */}
      {scheduleRequests.length > 0 && (
        <div className="space-y-2.5">
          {scheduleRequests.map((req) => (
            <div key={req.id} className="bg-white rounded-3xl border border-[#EAE1D8] p-4 space-y-2.5 shadow-sm">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="text-[11px] font-bold text-[#8A7F79]">Acuerdo {req.code} · {req.requested_date}</span>
                  <h3 className="font-bold text-sm text-[#1F1A18]">{req.service_names.join(' + ')} ({req.total_work_min} min)</h3>
                  {req.preferred_time_hint && (
                    <div className="text-[11px] text-[#6C635E]">Sugeriste: {req.preferred_time_hint}</div>
                  )}
                </div>
                <span
                  className={`px-2.5 py-1 rounded-full border text-[10px] font-bold shrink-0 ${
                    req.status === 'CONFIRMED'
                      ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                      : 'bg-amber-50 text-amber-800 border-amber-200'
                  }`}
                >
                  {req.status === 'CONFIRMED' ? `✓ Agendada (${req.appointment_code || ''})` : '💬 Acordando horario'}
                </span>
              </div>
              <div className="space-y-1.5 max-h-36 overflow-y-auto pr-1">
                {(req.messages || []).map((m) => (
                  <div
                    key={m.id}
                    className={`p-2 rounded-xl text-xs ${
                      m.sender_role === 'CLIENT'
                        ? 'bg-[var(--brand-primary-soft)] text-[#1F1A18] ml-6'
                        : 'bg-[#F5F1EC] text-[#1F1A18] mr-6'
                    }`}
                  >
                    <span className="font-bold text-[10px] block opacity-75">{m.sender_name}</span>
                    {m.body}
                  </div>
                ))}
              </div>
              {req.status === 'OPEN' && (
                <div className="flex gap-1.5">
                  <input
                    type="text"
                    value={reqDrafts[req.id] || ''}
                    onChange={(e) => setReqDrafts((p) => ({ ...p, [req.id]: e.target.value }))}
                    placeholder="Responde para acordar la hora..."
                    className="flex-1 min-h-[40px] px-3 rounded-xl border border-[#DFD5CC] text-xs"
                  />
                  <button
                    type="button"
                    onClick={() => handleSendScheduleMsg(req.id)}
                    className="min-w-[44px] min-h-[40px] rounded-xl bg-[var(--brand-primary)] text-white flex items-center justify-center"
                    aria-label="Enviar mensaje de acuerdo"
                  >
                    <Send className="w-4 h-4" />
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {appointments.length === 0 ? (
        <div className="bg-white rounded-3xl border border-[#EAE1D8] p-8 text-center space-y-3">
          <Sparkles className="w-8 h-8 text-[var(--brand-primary)] mx-auto opacity-80" />
          <div className="font-bold text-sm text-[#1F1A18]">Aún no tienes citas agendadas</div>
          <p className="text-xs text-[#6C635E]">Diseña tu look en el Estudio y elige tu horario sin salir de aquí.</p>
          <button
            type="button"
            onClick={onGoStudio}
            className="min-h-[46px] px-5 rounded-2xl bg-[var(--brand-primary)] text-white text-xs font-semibold"
          >
            Ir al Estudio Visual →
          </button>
        </div>
      ) : (
        appointments.map((apt) => {
          const badge = STATUS_BADGES[apt.status] || { label: apt.status, cls: 'bg-stone-100 text-stone-700 border-stone-200' };
          return (
            <div key={apt.id} className="bg-white rounded-3xl border border-[#EAE1D8] p-4 space-y-3 shadow-sm">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="text-[11px] font-bold text-[#8A7F79]">{apt.code}</span>
                  <h3 className="font-bold text-sm text-[#1F1A18]">{apt.service_names.join(' + ')}</h3>
                  <div className="text-xs text-[#6C635E] mt-0.5">
                    📅 {apt.date} · 🕒 {apt.start_time} a {apt.end_time} · {apt.professional_name}
                  </div>
                </div>
                <span className={`px-2.5 py-1 rounded-full border text-[10px] font-bold shrink-0 ${badge.cls}`}>
                  {badge.label}
                </span>
              </div>

              {/* Tarjeta del diseño enviado */}
              {apt.design_brief && (
                <div className="flex items-center gap-3 p-2.5 rounded-2xl bg-[#FAF6F2] border border-[#EFE7DF]">
                  {apt.design_brief.preview_snapshot_data_url && (
                    <img
                      src={apt.design_brief.preview_snapshot_data_url}
                      alt="Diseño enviado"
                      className="w-16 h-12 rounded-xl object-cover border border-[#DFD5CC] shrink-0"
                    />
                  )}
                  <div className="min-w-0">
                    <div className="text-xs font-bold text-[#1F1A18] truncate">{apt.design_brief.name}</div>
                    <div className="text-[10px] text-[#6C635E] truncate">
                      {(apt.design_brief.chips || []).join(' · ')}
                    </div>
                  </div>
                </div>
              )}

              {/* Alerta interactiva si la estilista propuso ajuste técnico (+15m / $) */}
              {apt.status === 'PENDING_CLIENT_APPROVAL' && apt.proposed_adjustment && (
                <div className="p-3 rounded-2xl bg-purple-50 border border-purple-200 space-y-2">
                  <div className="text-xs font-bold text-purple-900">
                    Propuesta de {apt.professional_name}: +{apt.proposed_adjustment.extra_minutes} min
                    {apt.proposed_adjustment.extra_price_cop > 0
                      ? ` (+$ ${apt.proposed_adjustment.extra_price_cop.toLocaleString('es-CO')})`
                      : ''}
                  </div>
                  <p className="text-xs text-purple-800">{apt.proposed_adjustment.tech_note}</p>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleDecision(apt.id, 'APPROVE_ADJUSTMENT')}
                      className="flex-1 min-h-[42px] rounded-xl bg-emerald-700 text-white text-xs font-semibold flex items-center justify-center gap-1"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" /> Aceptar y Confirmar
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDecision(apt.id, 'REJECT_AND_CANCEL')}
                      className="min-h-[42px] px-3 rounded-xl bg-white border border-red-200 text-red-700 text-xs font-semibold flex items-center gap-1"
                    >
                      <XCircle className="w-3.5 h-3.5" /> Rechazar
                    </button>
                  </div>
                </div>
              )}

              {/* Hilo de mensajes In-App con el salón */}
              <div className="pt-2 border-t border-[#F0EAE3] space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold text-[#6C635E] flex items-center gap-1">
                    <MessageCircle className="w-3.5 h-3.5" /> Mensajes con tu especialista
                  </span>
                  {!['COMPLETED', 'CANCELLED'].includes(apt.status) && (
                    <button
                      type="button"
                      onClick={() => openReschedule(apt)}
                      className="text-[11px] font-semibold text-[var(--brand-primary)] flex items-center gap-1"
                    >
                      <CalendarClock className="w-3.5 h-3.5" /> Reprogramar
                    </button>
                  )}
                </div>

                <div className="space-y-1.5 max-h-36 overflow-y-auto pr-1">
                  {(apt.messages || []).map((m) => (
                    <div
                      key={m.id}
                      className={`p-2 rounded-xl text-xs ${
                        m.sender_role === 'CLIENT'
                          ? 'bg-[var(--brand-primary-soft)] text-[#1F1A18] ml-6'
                          : 'bg-[#F5F1EC] text-[#1F1A18] mr-6'
                      }`}
                    >
                      <span className="font-bold text-[10px] block opacity-75">{m.sender_name}</span>
                      {m.body}
                    </div>
                  ))}
                </div>

                {!['COMPLETED', 'CANCELLED'].includes(apt.status) && (
                  <div className="flex gap-1.5">
                    <input
                      type="text"
                      value={draftMessages[apt.id] || ''}
                      onChange={(e) => setDraftMessages((p) => ({ ...p, [apt.id]: e.target.value }))}
                      placeholder="Escribe un mensaje sobre tu diseño o cita..."
                      className="flex-1 min-h-[42px] px-3 rounded-xl border border-[#DFD5CC] text-xs focus:outline-none focus:border-[var(--brand-primary)]"
                    />
                    <button
                      type="button"
                      onClick={() => handleSendMessage(apt.id)}
                      className="min-w-[44px] min-h-[42px] rounded-xl bg-[var(--brand-primary)] text-white flex items-center justify-center"
                      aria-label="Enviar mensaje"
                    >
                      <Send className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          );
        })
      )}

      {/* Modal simple para Reprogramar In-App */}
      {rescheduleApt && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-md w-full p-5 space-y-3 shadow-2xl">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-lg">Reprogramar Cita {rescheduleApt.code}</h3>
              <button
                type="button"
                onClick={() => setRescheduleApt(null)}
                className="text-xs font-semibold text-[#6C635E]"
              >
                Cerrar
              </button>
            </div>
            <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
              {(bootstrap?.upcoming_days || [])
                .filter((d) => d.is_open)
                .slice(0, 10)
                .map((d) => (
                  <button
                    key={d.iso}
                    type="button"
                    onClick={() => loadRescheduleDate(d.iso)}
                    className={`px-3 py-2 rounded-xl border text-xs font-semibold shrink-0 ${
                      rescheduleDate === d.iso
                        ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                        : 'border-[#DFD5CC]'
                    }`}
                  >
                    {d.weekday} {d.day_num}
                  </button>
                ))}
            </div>
            <div className="grid grid-cols-3 gap-2 max-h-48 overflow-y-auto">
              {rescheduleSlots.map((slot) => (
                <button
                  key={slot.start_time}
                  type="button"
                  onClick={() => confirmRescheduleSlot(slot)}
                  className="min-h-[44px] px-2 rounded-xl border border-[#DFD5CC] text-xs font-bold hover:border-[var(--brand-primary)]"
                >
                  {slot.label_12h}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
