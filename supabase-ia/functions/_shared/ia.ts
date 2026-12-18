// Codi compartit de les funcions dels tallers d'IA.
import { createClient } from "npm:@supabase/supabase-js@2";
import Stripe from "npm:stripe@17";

export const SITE = Deno.env.get("SITE_URL") ?? "https://ariadnamartin.dev";
export const OWNER_EMAIL = Deno.env.get("OWNER_EMAIL") ?? "hello@ariadnamartin.dev";

export const cors = {
  "Access-Control-Allow-Origin": SITE,
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

export function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { ...cors, "Content-Type": "application/json" } });
}

// Client amb la service role: salta RLS. Només s'executa al servidor.
export function admin() {
  return createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
}

// PAGAMENT REAL BLOQUEJAT. Ariadna ha de validar abans hisenda, Seguretat Social i SEPE.
// Per activar-lo cal canviar aquest codi expressament (no n'hi ha prou amb una variable d'entorn).
const LIVE_PAYMENTS_AUTHORISED = false;

export function stripe(): Stripe {
  const key = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
  if (!key) throw new Error("STRIPE_SECRET_KEY no configurada");
  const live = /^(sk|rk)_live_/.test(key);
  if (live && !LIVE_PAYMENTS_AUTHORISED) throw new Error("Pagament real no autoritzat: fes servir una clau de prova (sk_test_)");
  return new Stripe(key, { httpClient: Stripe.createFetchHttpClient() });
}
export const liveAllowed = () => LIVE_PAYMENTS_AUTHORISED;

const fmt = new Intl.DateTimeFormat("ca-ES", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", timeZone: "Europe/Madrid" });
export const when = (iso?: string | null) => (iso ? fmt.format(new Date(iso)) : "data per confirmar");

// Correu via Resend (https://resend.com) si RESEND_API_KEY i EMAIL_FROM estan configurades. Si no, no fa res.
export async function sendEmail(to: string, subject: string, text: string): Promise<boolean> {
  const key = Deno.env.get("RESEND_API_KEY");
  const from = Deno.env.get("EMAIL_FROM");
  if (!key || !from) return false;
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from, to: [to], reply_to: OWNER_EMAIL, subject, text }),
  });
  if (!r.ok) console.error("email", r.status, await r.text());
  return r.ok;
}

type Booking = { id: string; full_name: string; email: string; status: string; workshop_slug: string; amount_cents: number | null; mode?: string };
type Session = { workshop_name: string; starts_at: string; location: string | null; mode?: string } | null;

export function participantEmail(b: Booking, s: Session) {
  const name = s?.workshop_name ?? b.workshop_slug;
  const first = b.full_name.split(" ")[0];
  if (b.status === "confirmed") {
    return {
      subject: `Plaça confirmada: ${name}`,
      text: `Hola ${first},\n\nLa teva plaça al taller «${name}» (${when(s?.starts_at)}) està confirmada.` +
        (s?.mode === "online"
          ? (s?.location ? `\n\nEs fa en línia. Enllaç: ${s.location}` : `\n\nEs fa en línia: t'enviaré l'enllaç de la videotrucada abans del taller.`)
          : (s?.location ? `\n\nLloc: ${s.location}` : `\n\nT'enviaré l'adreça de la sala abans del taller.`)) +
        `\n\nTingues el portàtil carregat. Si tens qualsevol dubte, respon aquest correu.\n\nFins aviat,\nAriadna Martín\n${SITE}/tallers-ia/`,
    };
  }
  if (b.status === "waitlist" && b.mode === "empresa") {
    return {
      subject: `Sol·licitud rebuda: ${name} a la teva empresa`,
      text: `Hola ${first},\n\nGràcies per l'interès en fer el taller «${name}» a la vostra empresa. T'escriuré en dos dies laborables per preparar una proposta amb data i preu.\n\nAriadna Martín\n${SITE}/tallers-ia/`,
    };
  }
  if (b.status === "waitlist") {
    return {
      subject: `T'he apuntat a la llista: ${name}`,
      text: `Hola ${first},\n\nGràcies per l'interès en el taller «${name}». T'escriuré quan hi hagi una data.\n\nAriadna Martín\n${SITE}/tallers-ia/`,
    };
  }
  return {
    subject: `Sol·licitud rebuda: ${name}`,
    text: `Hola ${first},\n\nHe rebut la teva sol·licitud per al taller «${name}» (${when(s?.starts_at)}) i t'he guardat una plaça.\n\n` +
      `El grup es confirma amb un mínim de 4 persones. Quan estigui confirmat t'escriuré amb l'adreça i com fer el pagament. No pagaràs res abans.\n\nAriadna Martín\n${SITE}/tallers-ia/`,
  };
}
