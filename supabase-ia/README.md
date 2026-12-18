# Backend dels tallers i la consultoria d'IA

La web és estàtica (GitHub Pages). Per a reserves amb places reals, consultes guardades i l'admin, fa servir
un **projecte de Supabase propi** (separat de Kidoweek) i, opcionalment, **Stripe en mode de prova**.

Mentre `backend` de `data/ia.json` estigui buit, els formularis funcionen en **mode correu**: preparen un
correu per a hello@ariadnamartin.dev i no es guarda res enlloc.

## 1. Crear el projecte (10 minuts)

1. A https://supabase.com/dashboard → *New project*. Nom: `ariadna-ia`. Regió: **Frankfurt (eu-central-1)**.
2. *SQL Editor* → enganxa i executa `migrations/001_tallers_ia.sql`.
3. *Authentication → Users → Add user*: crea el teu usuari (correu + contrasenya) i marca'l com a confirmat.
4. *SQL Editor*: `insert into public.ia_admins (email) values ('el-teu-correu');`
5. *Authentication → Sign In / Providers*: desactiva *Allow new users to sign up* (només entres tu).
6. *Settings → API*: copia la *Project URL* i la *publishable key* a `data/ia.json` → `backend`, i executa
   `python3 scripts/build-ia.py`. (La clau publicable és pública per disseny; la seguretat la fan les
   polítiques RLS de la migració.)
7. Afegeix el domini del projecte (`xxxx.supabase.co`) a l'allowlist de `scripts/check.sh` si el check ho demana.

A partir d'aquí: les dates es creen a https://ariadnamartin.dev/tallers-ia/admin/ i les reserves compten places.

## 2. Correus de confirmació (opcional)

Amb un compte de Resend (o canviant `sendEmail` a `functions/_shared/ia.ts` per un altre proveïdor):

```
supabase secrets set RESEND_API_KEY=... EMAIL_FROM="Ariadna Martín <tallers@ariadnamartin.dev>" OWNER_EMAIL=hello@ariadnamartin.dev SITE_URL=https://ariadnamartin.dev
supabase functions deploy ia-booking-email
```

Sense aquestes variables, les funcions no envien res i la web igualment mostra la confirmació en pantalla.
Si s'afegeix un proveïdor de correu, cal afegir-lo a la política de privacitat (`/avis-legal/` i `legal.html`).

## 3. Stripe en MODE DE PROVA

**El pagament real està bloquejat al codi** (`LIVE_PAYMENTS_AUTHORISED = false` a `functions/_shared/ia.ts`):
les funcions rebutgen claus `sk_live_` i esdeveniments `livemode`. No el canviïs fins haver validat
hisenda, Seguretat Social i SEPE.

1. Al tauler de Stripe, en **mode de prova**, copia la clau secreta `sk_test_...`.
2. `supabase secrets set STRIPE_SECRET_KEY=sk_test_...`
3. `supabase functions deploy ia-checkout ia-stripe-webhook`
4. Stripe → *Developers → Webhooks → Add endpoint* (mode de prova):
   `https://xxxx.supabase.co/functions/v1/ia-stripe-webhook`, amb els esdeveniments
   `checkout.session.completed`, `checkout.session.async_payment_succeeded`,
   `checkout.session.async_payment_failed`, `checkout.session.expired`, `charge.refunded`.
5. `supabase secrets set STRIPE_WEBHOOK_SECRET=whsec_...`
6. A l'admin → *Pagaments* → **Mode de prova**, i posa `"payments": "test"` a `data/ia.json` (només canvia el text del botó).
7. Prova amb la targeta `4242 4242 4242 4242`.

### Com funciona el flux

1. La persona tria taller i data i envia el formulari.
2. `ia_book` (Postgres) bloqueja la data, compta places i crea la inscripció.
   - Pagament desactivat → `requested`: plaça guardada, la confirmes tu a l'admin.
   - Mode de prova → `pending_payment`: plaça retinguda 35 minuts.
3. `ia-checkout` crea la sessió de Stripe Checkout amb l'import de la base de dades (mai del navegador).
4. Stripe avisa `ia-stripe-webhook` (signatura verificada, esdeveniments idempotents).
5. Només llavors la inscripció passa a `confirmed` / `paid` i s'envia el correu.
6. Si el pagament falla o caduca, la plaça s'allibera. Les devolucions es fan al tauler de Stripe i el
   webhook marca la inscripció com a `refunded`.

No es guarden mai dades de targeta: les gestiona Stripe.

### Abans d'activar el pagament real (checklist)
- [ ] Alta d'autònoma i NIF; validació de Seguretat Social i SEPE.
- [ ] Tractament de l'IVA dels tallers confirmat amb la gestoria (i preus mostrats en conseqüència).
- [ ] `/condicions-contractacio/` revisades (cancel·lacions, devolucions, desistiment).
- [ ] Stripe afegit a la política de privacitat com a encarregat del tractament.
- [ ] Canvi explícit de `LIVE_PAYMENTS_AUTHORISED` en un PR a part.

## Seguretat, en resum
- RLS a totes les taules; el públic només crida `ia_public_sessions`, `ia_book` i `ia_lead`.
- `ia_public_sessions` no retorna cap dada personal ni l'adreça de la sala.
- L'admin entra amb Supabase Auth i ha de ser a `ia_admins` amb el correu confirmat.
- L'admin no pot marcar una inscripció com a pagada: només el webhook (constraint a la taula).
- Anti-spam bàsic: camp parany ocult als formularis i un correu per data. Si arriba spam, es pot afegir
  Cloudflare Turnstile o un límit per IP en una funció.
