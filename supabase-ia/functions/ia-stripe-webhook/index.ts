// Webhook de Stripe: l'única font de veritat sobre els pagaments.
// Verifica la signatura, ignora esdeveniments repetits i actualitza la inscripció.
import Stripe from "npm:stripe@17";
import { admin, liveAllowed, OWNER_EMAIL, participantEmail, sendEmail, stripe, when } from "../_shared/ia.ts";

const crypto = Stripe.createSubtleCryptoProvider();

Deno.serve(async (req) => {
  const sig = req.headers.get("stripe-signature");
  const secret = Deno.env.get("STRIPE_WEBHOOK_SECRET");
  if (!sig || !secret) return new Response("missing signature", { status: 400 });
  const body = await req.text();
  let event: Stripe.Event;
  try {
    event = await stripe().webhooks.constructEventAsync(body, sig, secret, undefined, crypto);
  } catch (e) {
    console.error("signature", e);
    return new Response("bad signature", { status: 400 });
  }
  if (event.livemode && !liveAllowed()) return new Response("live mode not authorised", { status: 400 });

  const db = admin();
  // Idempotència: si ja l'hem processat, responem OK i prou.
  const { error: dup } = await db.from("ia_stripe_events").insert({ id: event.id, type: event.type });
  if (dup) return new Response("already processed", { status: 200 });

  try {
    switch (event.type) {
      case "checkout.session.completed":
      case "checkout.session.async_payment_succeeded": {
        const cs = event.data.object as Stripe.Checkout.Session;
        if (cs.payment_status !== "paid") break; // pagaments diferits: esperem async_payment_succeeded
        await confirm(db, cs.metadata?.booking_id, cs.id, String(cs.payment_intent ?? ""), cs.amount_total);
        break;
      }
      case "checkout.session.async_payment_failed": {
        const cs = event.data.object as Stripe.Checkout.Session;
        await db.from("ia_bookings").update({ status: "payment_failed", payment_status: "failed" })
          .eq("id", cs.metadata?.booking_id ?? "").eq("status", "pending_payment");
        break;
      }
      case "checkout.session.expired": {
        const cs = event.data.object as Stripe.Checkout.Session;
        await db.from("ia_bookings").update({ status: "expired", payment_status: "none" })
          .eq("id", cs.metadata?.booking_id ?? "").eq("status", "pending_payment");
        break;
      }
      case "charge.refunded": {
        const ch = event.data.object as Stripe.Charge;
        if (ch.refunded) {
          await db.from("ia_bookings").update({ status: "refunded", payment_status: "refunded" })
            .eq("stripe_payment_intent", String(ch.payment_intent ?? ""));
        }
        break;
      }
    }
  } catch (e) {
    // Esborrem el registre perquè Stripe ho reintenti.
    await db.from("ia_stripe_events").delete().eq("id", event.id);
    console.error(e);
    return new Response("error", { status: 500 });
  }
  return new Response("ok", { status: 200 });
});

// deno-lint-ignore no-explicit-any
async function confirm(db: any, bookingId: string | undefined, checkoutId: string, intent: string, amount: number | null) {
  if (!bookingId) return;
  const { data: b } = await db.from("ia_bookings")
    .select("*, session:ia_sessions(workshop_name, starts_at, location, mode)").eq("id", bookingId).single();
  if (!b) return;
  if (b.amount_cents !== amount) console.warn("amount mismatch", bookingId, b.amount_cents, amount);
  // Confirmem encara que la retenció hagi caducat: la persona ha pagat. Si això passa de la capacitat, l'admin ho veurà.
  const { data: updated } = await db.from("ia_bookings")
    .update({ status: "confirmed", payment_status: "paid", stripe_checkout_id: checkoutId, stripe_payment_intent: intent })
    .eq("id", bookingId).in("status", ["pending_payment", "expired", "payment_failed"]).select("*").maybeSingle();
  if (!updated) return;
  const m = participantEmail(updated, b.session);
  if (await sendEmail(updated.email, m.subject, m.text)) {
    await db.from("ia_bookings").update({ confirmation_sent_at: new Date().toISOString() }).eq("id", bookingId);
  }
  await sendEmail(OWNER_EMAIL, `Nova inscripció pagada: ${b.session?.workshop_name}`,
    `${updated.full_name} (${updated.email}) ha pagat ${(amount ?? 0) / 100} € per a ${b.session?.workshop_name}, ${when(b.session?.starts_at)}. Mode de prova de Stripe.`);
}
