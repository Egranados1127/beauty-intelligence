import React, { useEffect, useMemo, useState } from 'react';
import { Calendar, CheckCircle2, Clock, CreditCard, MessageCircle, Send, Sparkles, User } from 'lucide-react';
import { createAppointment, createClientScheduleRequest, fetchAvailability, fetchClientAppointments } from '../api';
import { computeDesignAndVisualParams } from '../designBriefHelper';
import { useAppStore } from '../store';
import type { AvailabilityResponse, AvailabilitySlot } from '../types';
import type { BeforeAfterStudioRenderer } from '../visionEngine';

interface Props {
  rendererRef: React.MutableRefObject<BeforeAfterStudioRenderer | null>;
  onBookedSuccess: () => void;
  onToast: (msg: string) => void;
}

export function BookingTab({ rendererRef, onBookedSuccess, onToast }: Props) {
  const store = useAppStore();
  const {
    slug,
    bootstrap,
    activeVertical,
    selectedServiceIds,
    clientToken,
    clientProfile,
    nail,
    brow,
    lash,
    hair,
    barber,
    skin,
    inspirationDataUrl,
    customColorHex,
    accentColorHex,
    nailSizeScale,
    inspirationTitle,
  } = store;

  const days = bootstrap?.upcoming_days || [];
  const firstOpenDay = days.find((d) => d.is_open)?.iso || days[0]?.iso || '';
  const [selectedDate, setSelectedDate] = useState<string>(firstOpenDay);
  const [selectedProId, setSelectedProId] = useState<string>('ANY');
  const [availability, setAvailability] = useState<AvailabilityResponse | null>(null);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [selectedSlot, setSelectedSlot] = useState<AvailabilitySlot | null>(null);
  const [paymentMethod, setPaymentMethod] = useState<'EN_SEDE' | 'BRE_B' | 'WOMPI'>('EN_SEDE');
  const [needsTechVal, setNeedsTechVal] = useState(true);
  const [notes, setNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [showAgreeBox, setShowAgreeBox] = useState(false);
  const [agreeHint, setAgreeHint] = useState('');
  const [agreeMessage, setAgreeMessage] = useState('');
  const [sendingAgree, setSendingAgree] = useState(false);

  const { brief } = useMemo(
    () =>
      computeDesignAndVisualParams({
        activeVertical,
        catalog: bootstrap?.studio_catalog,
        nail,
        brow,
        lash,
        hair,
        barber,
        skin,
        customColorHex,
        accentColorHex,
        nailSizeScale,
        inspirationTitle,
      }),
    [
      activeVertical,
      bootstrap?.studio_catalog,
      nail,
      brow,
      lash,
      hair,
      barber,
      skin,
      customColorHex,
      accentColorHex,
      nailSizeScale,
      inspirationTitle,
    ]
  );

  useEffect(() => {
    setNeedsTechVal(Boolean(brief.complex || inspirationDataUrl));
  }, [brief.complex, inspirationDataUrl]);

  useEffect(() => {
    if (!selectedDate && firstOpenDay) setSelectedDate(firstOpenDay);
  }, [firstOpenDay, selectedDate]);

  useEffect(() => {
    if (!selectedDate || selectedServiceIds.length === 0) return;
    let cancelled = false;
    setLoadingSlots(true);
    fetchAvailability(slug, {
      date: selectedDate,
      service_ids: selectedServiceIds,
      professional_id: selectedProId,
      extra_minutes: brief.extra_minutes,
      extra_price_cop: brief.extra_price_cop,
    })
      .then((res) => {
        if (!cancelled) {
          setAvailability(res);
          setSelectedSlot(null);
        }
      })
      .catch((err) => {
        if (!cancelled) onToast(err.message || 'No pudimos consultar horarios.');
      })
      .finally(() => {
        if (!cancelled) setLoadingSlots(false);
      });
    return () => {
      cancelled = true;
    };
  }, [slug, selectedDate, selectedProId, selectedServiceIds, brief.extra_minutes, brief.extra_price_cop]);

  async function handleConfirmBooking() {
    if (!selectedSlot) {
      onToast('Selecciona una hora disponible.');
      return;
    }
    if (!clientProfile || !clientToken) {
      onToast('Inicia sesión para confirmar tu cita.');
      return;
    }
    setSubmitting(true);
    try {
      const snapshot = activeVertical !== 'SKIN_STUDIO'
        ? rendererRef.current?.exportAfterSnapshot()
        : undefined;

      const fullBrief = {
        ...brief,
        preview_snapshot_data_url: snapshot,
        inspiration_photo_data_url: inspirationDataUrl || undefined,
      };

      const apt = await createAppointment(slug, clientToken, {
        date: selectedDate,
        start_time: selectedSlot.start_time,
        service_ids: selectedServiceIds,
        professional_id: selectedSlot.professional_id,
        client_name: clientProfile.full_name,
        client_phone: clientProfile.phone_e164,
        payment_method: paymentMethod,
        look_reference: { name: brief.name, hex: brief.hex, chips: brief.chips },
        design_brief: fullBrief,
        extra_minutes: brief.extra_minutes,
        extra_price_cop: brief.extra_price_cop,
        needs_tech_validation: needsTechVal,
        notes: activeVertical === 'SKIN_STUDIO' ? '' : notes.trim(),
      });

      const listRes = await fetchClientAppointments(slug, clientToken);
      store.setAppointments(listRes.appointments);
      onToast(`Cita ${apt.code} registrada. Mírala en "Mis Citas".`);
      onBookedSuccess();
    } catch (err: any) {
      onToast(err.message || 'Error al agendar cita.');
    } finally {
      setSubmitting(false);
    }
  }

  const verticalServices = (bootstrap?.services || []).filter((s) => selectedServiceIds.includes(s.id));
  const totalCop = availability?.total_price_cop ?? verticalServices.reduce((a, s) => a + s.price_cop, 0) + brief.extra_price_cop;

  return (
    <div className="w-full max-w-2xl mx-auto px-3.5 pt-2 pb-28 space-y-3.5">
      {/* Tarjeta compacta del look que estás agendando */}
      <div className="bg-white rounded-2xl border border-[#EAE1D8] p-3.5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <span className="w-8 h-8 rounded-xl border border-[#DFD5CC] shrink-0" style={{ backgroundColor: brief.hex }} />
          <div className="min-w-0">
            <div className="text-xs font-bold text-[#1F1A18] truncate">{brief.name}</div>
            <div className="text-[11px] text-[#6C635E] truncate">
              {verticalServices.map((s) => s.name).join(' + ')}
            </div>
          </div>
        </div>
        <div className="text-right shrink-0">
          <div className="text-sm font-bold text-[var(--brand-primary)]">$ {totalCop.toLocaleString('es-CO')}</div>
          <div className="text-[10px] text-[#6C635E]">{availability?.total_work_min ?? 50} min</div>
        </div>
      </div>

      {/* Especialista */}
      <div className="bg-white rounded-2xl border border-[#EAE1D8] p-3.5 space-y-2.5">
        <div className="flex items-center gap-1.5 text-xs font-bold text-[#473E3A]">
          <User className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Especialista
        </div>
        <div className="flex gap-2 overflow-x-auto no-scrollbar pb-0.5">
          <button
            type="button"
            onClick={() => setSelectedProId('ANY')}
            className={`min-h-[42px] px-3.5 rounded-full text-xs font-semibold border shrink-0 ${
              selectedProId === 'ANY'
                ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                : 'border-[#EAE1D8] text-[#473E3A]'
            }`}
          >
            Cualquiera disponible
          </button>
          {(bootstrap?.professionals || []).map((pro) => (
            <button
              key={pro.id}
              type="button"
              onClick={() => setSelectedProId(pro.id)}
              className={`min-h-[42px] px-3.5 rounded-full text-xs font-semibold border shrink-0 ${
                selectedProId === pro.id
                  ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)]'
                  : 'border-[#EAE1D8] text-[#473E3A]'
              }`}
            >
              {pro.display_name}
            </button>
          ))}
        </div>
      </div>

      {/* Calendario horizontal táctil 14 días */}
      <div className="bg-white rounded-2xl border border-[#EAE1D8] p-3.5 space-y-3">
        <div className="flex items-center gap-1.5 text-xs font-bold text-[#473E3A]">
          <Calendar className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Elige el día
        </div>
        <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
          {days.map((d) => (
            <button
              key={d.iso}
              type="button"
              disabled={!d.is_open}
              onClick={() => setSelectedDate(d.iso)}
              className={`min-w-[66px] min-h-[72px] p-2 rounded-2xl border flex flex-col items-center justify-center shrink-0 transition-all ${
                !d.is_open
                  ? 'opacity-40 bg-[#F5F2EE] border-[#EAE1D8] cursor-not-allowed'
                  : selectedDate === d.iso
                  ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)] shadow-md'
                  : 'bg-[#FAF6F2] border-[#E8DFD7] text-[#1F1A18]'
              }`}
            >
              <span className="text-[10px] font-semibold uppercase">{d.weekday}</span>
              <span className="text-lg font-bold leading-tight">{d.day_num}</span>
              <span className="text-[10px] opacity-80">{d.is_holiday ? 'Festivo' : d.month}</span>
            </button>
          ))}
        </div>

        {/* Horarios disponibles */}
        <div className="pt-1">
          <div className="flex items-center gap-1.5 text-xs font-bold text-[#473E3A] mb-2">
            <Clock className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Horarios disponibles
          </div>
          {loadingSlots ? (
            <div className="py-6 text-center text-xs text-[#6C635E]">Consultando agenda en vivo...</div>
          ) : !availability?.is_open ? (
            <div className="p-3 rounded-xl bg-amber-50 text-xs text-amber-800 space-y-2">
              <div>{availability?.closed_reason}</div>
              {(availability?.smart_suggestions?.next_days_suggestions || []).length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {availability!.smart_suggestions!.next_days_suggestions.map((sug) => (
                    <button
                      key={sug.date}
                      type="button"
                      onClick={() => setSelectedDate(sug.date)}
                      className="px-2.5 py-1 rounded-lg bg-white border border-amber-300 text-[11px] font-semibold text-amber-900"
                    >
                      {sug.label} · {sug.recommended_slot.label_12h}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ) : availability.slots.length === 0 ? (
            <div className="p-3 rounded-xl bg-[#FAF6F2] text-xs text-[#6C635E] space-y-2">
              <div>{availability.smart_suggestions?.message || 'Sin espacios completos disponibles este día.'}</div>
              {(availability.smart_suggestions?.next_days_suggestions || []).length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {availability.smart_suggestions!.next_days_suggestions.map((sug) => (
                    <button
                      key={sug.date}
                      type="button"
                      onClick={() => setSelectedDate(sug.date)}
                      className="px-3 py-1.5 rounded-xl bg-white border border-[#DFD5CC] text-[11px] font-semibold text-[var(--brand-primary)]"
                    >
                      ✨ {sug.label}: {sug.recommended_slot.label_12h}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="space-y-2.5">
              {availability.smart_suggestions && (
                <div className="p-2.5 rounded-xl bg-[#FAF6F2] border border-[#EFE7DF] flex items-center justify-between gap-2">
                  <div className="text-[11px] text-[#473E3A] leading-snug">
                    {availability.smart_suggestions.message}
                  </div>
                  {availability.smart_suggestions.recommended_slot && availability.slots.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setSelectedSlot(availability.slots[0])}
                      className="px-2.5 py-1.5 rounded-lg bg-[var(--brand-primary)] text-white text-[10px] font-bold shrink-0"
                    >
                      Sugerido {availability.slots[0].label_12h}
                    </button>
                  )}
                </div>
              )}
              <div className="grid grid-cols-3 gap-2">
                {availability.slots.map((slot) => {
                  const active = selectedSlot?.start_time === slot.start_time;
                  return (
                    <button
                      key={`${slot.start_time}-${slot.professional_id}`}
                      type="button"
                      onClick={() => setSelectedSlot(slot)}
                      className={`min-h-[48px] px-2 rounded-xl border text-center transition-all ${
                        active
                          ? 'bg-[var(--brand-primary)] text-white border-[var(--brand-primary)] shadow-sm'
                          : 'bg-white border-[#DFD5CC] text-[#1F1A18]'
                      }`}
                    >
                      <div className="text-xs font-bold">{slot.label_12h}</div>
                      <div className="text-[10px] opacity-80 truncate">{slot.professional_name.split(' ')[0]}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Acordar horario directo In-App con la dueña */}
          <div className="pt-2 border-t border-[#F0EAE3]">
            <button
              type="button"
              onClick={() => setShowAgreeBox((v) => !v)}
              className="w-full min-h-[42px] px-3 rounded-xl bg-[#FAF6F2] hover:bg-[#F3EDE6] text-xs font-semibold text-[var(--brand-primary)] flex items-center justify-center gap-1.5"
            >
              <MessageCircle className="w-4 h-4" />
              {showAgreeBox
                ? 'Ocultar chat para acordar horario'
                : `¿No te sirve ningún espacio? Habla con ${bootstrap?.tenant?.brand_name || 'la dueña'}`}
            </button>

            {showAgreeBox && (
              <div className="mt-2.5 p-3 rounded-2xl bg-[#FAF6F2] border border-[#EAE1D8] space-y-2.5">
                <p className="text-[11px] text-[#5C534E]">
                  Cuéntale qué hora necesitas para tu servicio ({availability?.total_work_min ?? 50} min) y acuerden un espacio directo aquí en la app.
                </p>
                <input
                  type="text"
                  value={agreeHint}
                  onChange={(e) => setAgreeHint(e.target.value)}
                  placeholder="Franja que prefieres (ej. Hoy 5:00 PM o Sábado 7:30 AM)"
                  className="w-full min-h-[40px] px-3 rounded-xl bg-white border border-[#DFD5CC] text-xs"
                />
                <div className="flex gap-1.5">
                  <input
                    type="text"
                    value={agreeMessage}
                    onChange={(e) => setAgreeMessage(e.target.value)}
                    placeholder="Escribe tu mensaje para llegar a un acuerdo..."
                    className="flex-1 min-h-[42px] px-3 rounded-xl bg-white border border-[#DFD5CC] text-xs"
                  />
                  <button
                    type="button"
                    disabled={sendingAgree}
                    onClick={async () => {
                      if (!clientProfile || !clientToken) {
                        onToast('Inicia sesión en Perfil o Mis Citas para escribirle directo a la dueña.');
                        return;
                      }
                      const msg = agreeMessage.trim();
                      if (msg.length < 2) {
                        onToast('Escribe qué horario te gustaría acordar.');
                        return;
                      }
                      setSendingAgree(true);
                      try {
                        const snapshot = activeVertical !== 'SKIN_STUDIO'
                          ? rendererRef.current?.exportAfterSnapshot()
                          : undefined;
                        await createClientScheduleRequest(slug, clientToken, {
                          requested_date: selectedDate,
                          preferred_time_hint: agreeHint.trim(),
                          service_ids: selectedServiceIds,
                          professional_id: selectedProId,
                          extra_minutes: brief.extra_minutes,
                          extra_price_cop: brief.extra_price_cop,
                          design_brief: { ...brief, preview_snapshot_data_url: snapshot },
                          message: msg,
                        });
                        setAgreeHint('');
                        setAgreeMessage('');
                        setShowAgreeBox(false);
                        onToast('Solicitud enviada a la dueña. Continúa la conversación en "Mis Citas".');
                        onBookedSuccess();
                      } catch (err: any) {
                        onToast(err.message || 'No pudimos enviar tu solicitud de horario.');
                      } finally {
                        setSendingAgree(false);
                      }
                    }}
                    className="min-w-[44px] min-h-[42px] px-3 rounded-xl bg-[var(--brand-primary)] text-white text-xs font-semibold flex items-center justify-center gap-1"
                  >
                    <Send className="w-3.5 h-3.5" />
                    Enviar
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Validación previa + Método de Pago + Confirmación 100% In-App */}
      {selectedSlot && (
        <div className="bg-white rounded-2xl border border-[#EAE1D8] p-3.5 space-y-3">
          <label className="flex items-start gap-2.5 p-2.5 rounded-xl bg-[#FAF6F2] text-xs text-[#3F3734] cursor-pointer">
            <input
              type="checkbox"
              checked={needsTechVal}
              onChange={(e) => setNeedsTechVal(e.target.checked)}
              className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
            />
            <span>
              <strong>Validación previa del diseño en la app:</strong> la especialista revisará tu diseño y te responderá aquí mismo sin salir de la app.
            </span>
          </label>

          {activeVertical !== 'SKIN_STUDIO' && (
            <div>
              <label className="block text-xs font-semibold text-[#473E3A] mb-1">Nota para tu especialista (opcional)</label>
              <input
                type="text"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Ej. Prefiero brillo mate o detalle dorado"
                className="w-full min-h-[44px] px-3 rounded-xl border border-[#DFD5CC] text-xs focus:outline-none focus:border-[var(--brand-primary)]"
              />
            </div>
          )}

          <div>
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#473E3A] mb-2">
              <CreditCard className="w-3.5 h-3.5 text-[var(--brand-primary)]" /> Método de pago
            </div>
            <div className="grid grid-cols-3 gap-2">
              {[
                { id: 'EN_SEDE', label: 'En el estudio' },
                { id: 'BRE_B', label: 'QR Bre-B' },
                { id: 'WOMPI', label: 'Wompi / PSE' },
              ].map((m) => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => setPaymentMethod(m.id as any)}
                  className={`min-h-[44px] px-2 rounded-xl border text-xs font-semibold ${
                    paymentMethod === m.id
                      ? 'border-[var(--brand-primary)] bg-[var(--brand-primary-soft)] text-[var(--brand-primary)]'
                      : 'border-[#DFD5CC] text-[#473E3A]'
                  }`}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>

          <button
            type="button"
            disabled={submitting}
            onClick={handleConfirmBooking}
            className="w-full min-h-[52px] rounded-2xl bg-[var(--brand-primary)] text-white font-semibold text-sm shadow-lg flex items-center justify-center gap-2 active:scale-[0.99] disabled:opacity-50"
          >
            {submitting ? (
              'Confirmando cita...'
            ) : (
              <>
                <CheckCircle2 className="w-4 h-4" />
                Confirmar Cita para las {selectedSlot.label_12h}
                <Sparkles className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
