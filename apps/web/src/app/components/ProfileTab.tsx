import React, { useEffect, useState } from 'react';
import { LogOut, Shield, User } from 'lucide-react';
import { fetchClientProfile, fileClientArco } from '../api';
import { useAppStore } from '../store';
import type { ArcoItem } from '../types';

export function ProfileTab({ onToast }: { onToast: (msg: string) => void }) {
  const { slug, clientToken, clientProfile, setClientSession } = useAppStore();
  const [arcoItems, setArcoItems] = useState<ArcoItem[]>([]);
  const [arcoType, setArcoType] = useState<'ACCESO_CONSULTA' | 'RECTIFICACION' | 'SUPRESION'>('ACCESO_CONSULTA');
  const [arcoReason, setArcoReason] = useState('');
  const [sending, setSending] = useState(false);

  useEffect(() => {
    if (!clientToken) return;
    fetchClientProfile(slug, clientToken)
      .then((res) => setArcoItems(res.arco_requests || []))
      .catch(() => {});
  }, [slug, clientToken]);

  async function handleArcoSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!clientToken) return;
    setSending(true);
    try {
      const created = await fileClientArco(slug, clientToken, arcoType, arcoReason);
      setArcoItems((prev) => [created, ...prev]);
      setArcoReason('');
      onToast(`Solicitud ${created.request_type} radicada (límite ${created.due_date}).`);
    } catch (err: any) {
      onToast(err.message || 'No pudimos radicar la solicitud.');
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="w-full max-w-2xl mx-auto px-3.5 pt-2 pb-28 space-y-3.5">
      <div className="bg-white rounded-3xl border border-[#EAE1D8] p-4 space-y-2 shadow-sm">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[var(--brand-primary-soft)] text-[var(--brand-primary)] flex items-center justify-center">
              <User className="w-5 h-5" />
            </div>
            <div>
              <h2 className="font-bold text-base text-[#1F1A18]">{clientProfile?.full_name}</h2>
              <p className="text-xs text-[#6C635E]">{clientProfile?.phone_e164}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setClientSession(null, null)}
            className="min-h-[40px] px-3 rounded-xl border border-[#DFD5CC] text-xs font-semibold flex items-center gap-1.5 text-[#473E3A]"
          >
            <LogOut className="w-3.5 h-3.5" /> Salir
          </button>
        </div>
      </div>

      {/* Centro ARCO Ley 1581 dentro de la App */}
      <div className="bg-white rounded-3xl border border-[#EAE1D8] p-4 space-y-3 shadow-sm">
        <div className="flex items-center gap-2 text-xs font-bold text-[#1F1A18]">
          <Shield className="w-4 h-4 text-emerald-700" /> Tus Derechos de Datos (Ley 1581 / ARCO)
        </div>
        <p className="text-xs text-[#6C635E]">
          No guardamos biometría ni rastreo GPS en tus fotos. Desde aquí puedes consultar o solicitar supresión de tus datos.
        </p>
        <form onSubmit={handleArcoSubmit} className="space-y-2.5">
          <select
            value={arcoType}
            onChange={(e) => setArcoType(e.target.value as any)}
            className="w-full min-h-[44px] px-3 rounded-xl border border-[#DFD5CC] text-xs bg-white"
          >
            <option value="ACCESO_CONSULTA">Consulta de mis datos (10 días hábiles)</option>
            <option value="RECTIFICACION">Actualización / Rectificación (15 días hábiles)</option>
            <option value="SUPRESION">Supresión / Anonimización (15 días hábiles)</option>
          </select>
          <input
            type="text"
            value={arcoReason}
            onChange={(e) => setArcoReason(e.target.value)}
            placeholder="Detalle de tu solicitud (opcional)"
            className="w-full min-h-[44px] px-3 rounded-xl border border-[#DFD5CC] text-xs"
          />
          <button
            type="submit"
            disabled={sending}
            className="min-h-[44px] px-4 rounded-xl bg-[#1F1A18] text-white text-xs font-semibold"
          >
            {sending ? 'Radicando...' : 'Radicar Solicitud ARCO'}
          </button>
        </form>

        {arcoItems.length > 0 && (
          <div className="pt-2 space-y-1.5">
            {arcoItems.map((it) => (
              <div key={it.request_id} className="p-2.5 rounded-xl bg-[#FAF6F2] text-xs flex justify-between">
                <span>{it.request_type}</span>
                <span className="font-semibold text-[#6C635E]">Vence: {it.due_date}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
