// Envia l'acusament de rebut d'una sol·licitud (pagament desactivat o llista d'espera)
// i avisa l'Ariadna. Només una vegada per inscripció.
import { admin, cors, json, OWNER_EMAIL, participantEmail, sendEmail, when } from "../_shared/ia.ts";

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  try {
    const { booking_id, token } = await req.json();
    if (typeof booking_id !== "string" || typeof token !== "string") return json({ error: "bad_request" }, 400);
    const db = admin();
    const { data: b } = await db.from("ia_bookings")
      .select("*, session:ia_sessions(workshop_name, starts_at, location, mode)")
      .eq("id", booking_id).eq("access_token", token).is("confirmation_sent_at", null).single();
    if (!b || !["requested", "waitlist"].includes(b.status)) return json({ sent: false });
    // Marquem primer per no enviar-lo dues vegades.
    await db.from("ia_bookings").update({ confirmation_sent_at: new Date().toISOString() }).eq("id", b.id);
    const m = participantEmail(b, b.session);
    const sent = await sendEmail(b.email, m.subject, m.text);
    await sendEmail(OWNER_EMAIL, `Nova ${b.status === "waitlist" ? "persona a la llista" : "sol·licitud"}: ${b.session?.workshop_name ?? b.workshop_slug}`,
      `${b.full_name} (${b.email}${b.phone ? ", " + b.phone : ""})\nActivitat: ${b.activity}\nModalitat: ${b.mode} · Idioma: ${b.language}\nHorari preferit: ${(b.schedule_pref ?? []).join(", ") || "-"}\nData: ${when(b.session?.starts_at)}\n${b.comments ?? ""}`);
    return json({ sent });
  } catch (e) {
    console.error(e);
    return json({ error: "server" }, 500);
  }
});
