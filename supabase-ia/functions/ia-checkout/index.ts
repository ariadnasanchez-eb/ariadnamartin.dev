// Crea una sessió de Stripe Checkout per a una inscripció "pending_payment".
// L'import surt de la base de dades, mai del navegador.
import { admin, cors, json, SITE, stripe, when } from "../_shared/ia.ts";

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  try {
    const { booking_id, token } = await req.json();
    if (typeof booking_id !== "string" || typeof token !== "string") return json({ error: "bad_request" }, 400);
    const db = admin();

    const { data: mode } = await db.from("ia_settings").select("value").eq("key", "payments").single();
    if (mode?.value !== "test") return json({ error: "payments_off" }, 409);

    const { data: b } = await db.from("ia_bookings")
      .select("id, email, status, amount_cents, hold_expires_at, stripe_checkout_id, session:ia_sessions(workshop_name, starts_at)")
      .eq("id", booking_id).eq("access_token", token).single();
    if (!b) return json({ error: "not_found" }, 404);
    if (b.status !== "pending_payment" || !b.hold_expires_at || new Date(b.hold_expires_at) < new Date()) return json({ error: "expired" }, 409);
    if (!b.amount_cents || b.amount_cents < 50) return json({ error: "amount" }, 409);

    const s = stripe();
    // Si ja n'hi ha una d'oberta per a aquesta inscripció, la reutilitzem (evita duplicats en doble clic).
    if (b.stripe_checkout_id) {
      const old = await s.checkout.sessions.retrieve(b.stripe_checkout_id);
      if (old.status === "open" && old.url) return json({ url: old.url });
    }
    // deno-lint-ignore no-explicit-any
    const sess = b.session as any;
    const checkout = await s.checkout.sessions.create({
      mode: "payment",
      customer_email: b.email,
      client_reference_id: b.id,
      locale: "es",
      line_items: [{
        quantity: 1,
        price_data: { currency: "eur", unit_amount: b.amount_cents, product_data: { name: `Taller: ${sess?.workshop_name ?? "IA"}`, description: when(sess?.starts_at) } },
      }],
      metadata: { booking_id: b.id },
      payment_intent_data: { metadata: { booking_id: b.id } },
      expires_at: Math.floor(Date.now() / 1000) + 30 * 60, // abans que caduqui la retenció de 35 min
      success_url: `${SITE}/tallers-ia/?reserva=ok#reserva`,
      cancel_url: `${SITE}/tallers-ia/?reserva=cancelada#reserva`,
    }, { idempotencyKey: `checkout-${b.id}-${b.hold_expires_at}` });

    await db.from("ia_bookings").update({ stripe_checkout_id: checkout.id }).eq("id", b.id);
    return json({ url: checkout.url });
  } catch (e) {
    console.error(e);
    return json({ error: "server" }, 500);
  }
});
