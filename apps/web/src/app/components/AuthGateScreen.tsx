import React, { useState } from 'react';
import { Lock, MapPin, ShieldCheck, Sparkles, UserCheck } from 'lucide-react';
import { loginClient, registerClient } from '../api';
import type { ClientProfile, TenantInfo } from '../types';

interface Props {
  tenant: TenantInfo;
  onAuthenticated: (token: string, client: ClientProfile) => void;
  onToast: (msg: string) => void;
}

export function AuthGateScreen({ tenant, onAuthenticated, onToast }: Props) {
  const [mode, setMode] = useState<'register' | 'login'>('register');
  const [fullName, setFullName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [pin, setPin] = useState('');
  const [aptCode, setAptCode] = useState('');
  const [acceptLey, setAcceptLey] = useState(false);
  const [marketingOptIn, setMarketingOptIn] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErrorMsg('');

    if (mode === 'register') {
      if (fullName.trim().length < 2) return setErrorMsg('Escribe tu nombre completo.');
      if (phone.replace(/\D/g, '').length < 7) return setErrorMsg('Ingresa un número de celular válido.');
      if (!/^\d{4,6}$/.test(pin.trim())) return setErrorMsg('Crea un PIN de 4 a 6 números para tus citas.');
      if (!acceptLey) return setErrorMsg('Debes aceptar la política de datos (Ley 1581) para continuar.');

      setSubmitting(true);
      try {
        const res = await registerClient(tenant.slug, {
          full_name: fullName.trim(),
          phone_e164: phone.trim(),
          email: email.trim(),
          client_pin: pin.trim(),
          accept_ley1581: true,
          marketing_opt_in: marketingOptIn,
        });
        onToast(`¡Bienvenida, ${res.client.full_name}!`);
        onAuthenticated(res.client_session_token, res.client);
      } catch (err: any) {
        setErrorMsg(err.message || 'No pudimos completar el registro.');
      } finally {
        setSubmitting(false);
      }
      return;
    }

    // Login
    if (phone.replace(/\D/g, '').length < 7) return setErrorMsg('Ingresa tu número de celular registrado.');
    if (!pin.trim() && !aptCode.trim()) return setErrorMsg('Ingresa tu PIN o el código de una cita anterior.');
    setSubmitting(true);
    try {
      const res = await loginClient(tenant.slug, {
        phone_e164: phone.trim(),
        client_pin: pin.trim() || undefined,
        appointment_code: aptCode.trim() || undefined,
      });
      onToast(`¡Hola de nuevo, ${res.client.full_name}!`);
      onAuthenticated(res.client_session_token, res.client);
    } catch (err: any) {
      setErrorMsg(err.message || 'Celular o PIN incorrectos.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-[100dvh] w-full flex flex-col justify-center px-4 py-6 bg-[var(--brand-bg)]">
      <div className="w-full max-w-md mx-auto bg-white rounded-3xl border border-[#EAE1D8] shadow-[0_18px_45px_rgba(35,31,29,0.08)] p-6">
        <div className="flex items-center gap-3 mb-5">
          <div className="w-12 h-12 rounded-2xl bg-[var(--brand-primary)] text-white flex items-center justify-center font-display font-bold text-lg overflow-hidden shrink-0 shadow-sm">
            {tenant.logo_data_url ? (
              <img src={tenant.logo_data_url} alt={tenant.brand_name} className="w-full h-full object-cover" />
            ) : (
              tenant.monogram || tenant.brand_name.slice(0, 2).toUpperCase()
            )}
          </div>
          <div className="min-w-0">
            <h1 className="font-display font-bold text-xl text-[#1F1A18] truncate">{tenant.brand_name}</h1>
            <p className="text-xs text-[#6C635E] flex items-center gap-1 truncate">
              <MapPin className="w-3.5 h-3.5 shrink-0 text-[var(--brand-primary)]" />
              {tenant.municipality || 'Estudio de Belleza'}
            </p>
          </div>
        </div>

        <p className="text-xs text-[#6C635E] mb-4 leading-relaxed">
          Regístrate una sola vez en 15 segundos para diseñar tus looks, agendar en vivo y seguir tus citas 100% desde aquí.
        </p>

        {/* Selector Soy Nueva / Ya Tengo Cuenta */}
        <div className="grid grid-cols-2 gap-1.5 bg-[#F6F1EB] p-1 rounded-2xl mb-5">
          <button
            type="button"
            onClick={() => {
              setMode('register');
              setErrorMsg('');
            }}
            className={`min-h-[42px] rounded-xl text-xs font-semibold transition-all flex items-center justify-center gap-1.5 ${
              mode === 'register' ? 'bg-white text-[var(--brand-primary)] shadow-sm' : 'text-[#6C635E]'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5" />
            Soy Nueva
          </button>
          <button
            type="button"
            onClick={() => {
              setMode('login');
              setErrorMsg('');
            }}
            className={`min-h-[42px] rounded-xl text-xs font-semibold transition-all flex items-center justify-center gap-1.5 ${
              mode === 'login' ? 'bg-white text-[var(--brand-primary)] shadow-sm' : 'text-[#6C635E]'
            }`}
          >
            <UserCheck className="w-3.5 h-3.5" />
            Ya tengo cuenta
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {mode === 'register' && (
            <div>
              <label className="block text-xs font-semibold text-[#473E3A] mb-1">Nombre completo *</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Ej. María Camila Restrepo"
                className="w-full min-h-[46px] px-3.5 rounded-xl border border-[#DFD5CC] text-sm focus:outline-none focus:border-[var(--brand-primary)]"
              />
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-[#473E3A] mb-1">Celular *</label>
            <input
              type="tel"
              inputMode="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="Ej. 300 123 4567"
              className="w-full min-h-[46px] px-3.5 rounded-xl border border-[#DFD5CC] text-sm focus:outline-none focus:border-[var(--brand-primary)]"
            />
          </div>

          <div className="grid grid-cols-1 gap-3">
            <div>
              <label className="block text-xs font-semibold text-[#473E3A] mb-1">
                {mode === 'register' ? 'Crea tu PIN (4 dígitos) *' : 'Tu PIN de 4 dígitos'}
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-[#8A7F79] absolute left-3.5 top-3.5" />
                <input
                  type="password"
                  inputMode="numeric"
                  maxLength={6}
                  value={pin}
                  onChange={(e) => setPin(e.target.value.replace(/\D/g, ''))}
                  placeholder="Ej. 2468"
                  className="w-full min-h-[46px] pl-10 pr-3.5 rounded-xl border border-[#DFD5CC] text-sm focus:outline-none focus:border-[var(--brand-primary)]"
                />
              </div>
            </div>

            {mode === 'register' ? (
              <div>
                <label className="block text-xs font-semibold text-[#473E3A] mb-1">Correo electrónico (opcional)</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="correo@ejemplo.com"
                  className="w-full min-h-[46px] px-3.5 rounded-xl border border-[#DFD5CC] text-sm focus:outline-none focus:border-[var(--brand-primary)]"
                />
              </div>
            ) : (
              <div>
                <label className="block text-xs font-semibold text-[#473E3A] mb-1">¿Olvidaste tu PIN? Código de cita</label>
                <input
                  type="text"
                  value={aptCode}
                  onChange={(e) => setAptCode(e.target.value)}
                  placeholder="Ej. DY-1001 (opcional)"
                  className="w-full min-h-[46px] px-3.5 rounded-xl border border-[#DFD5CC] text-sm uppercase focus:outline-none focus:border-[var(--brand-primary)]"
                />
              </div>
            )}
          </div>

          {mode === 'register' && (
            <div className="space-y-2.5 pt-1">
              <label className="flex items-start gap-2.5 text-xs text-[#473E3A] cursor-pointer">
                <input
                  type="checkbox"
                  checked={acceptLey}
                  onChange={(e) => setAcceptLey(e.target.checked)}
                  className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
                />
                <span>
                  Acepto el tratamiento de mis datos personales para gestionar mis citas (Ley 1581 de 2012).
                </span>
              </label>

              <label className="flex items-start gap-2.5 text-xs text-[#6C635E] cursor-pointer">
                <input
                  type="checkbox"
                  checked={marketingOptIn}
                  onChange={(e) => setMarketingOptIn(e.target.checked)}
                  className="mt-0.5 w-4 h-4 accent-[var(--brand-primary)] shrink-0"
                />
                <span>Deseo recibir novedades y disponibilidad dentro de la app (opcional).</span>
              </label>
            </div>
          )}

          {errorMsg && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium">
              {errorMsg}
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="w-full min-h-[50px] rounded-2xl bg-[var(--brand-primary)] text-white font-semibold text-sm shadow-md active:scale-[0.99] transition-transform disabled:opacity-50"
          >
            {submitting
              ? 'Ingresando...'
              : mode === 'register'
              ? 'Registrarme y Entrar al Estudio →'
              : 'Entrar a Mi Cuenta →'}
          </button>
        </form>

        <div className="mt-4 pt-3 border-t border-[#F0EAE3] flex items-center justify-center gap-1.5 text-[11px] text-[#8A7F79]">
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-700" />
          <span>Datos protegidos · Cero spam · Sesión recordada</span>
        </div>
      </div>
    </div>
  );
}
