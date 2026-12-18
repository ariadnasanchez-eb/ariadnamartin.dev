-- Tallers i consultoria d'IA · ariadnamartin.dev
-- Executa-ho un cop al SQL Editor del projecte de Supabase NOU (no el de Kidoweek).
-- Tot és al schema public amb prefix ia_ perquè l'API el vegi sense configurar res més.
--
-- Principis:
--  * Ningú anònim pot llegir cap taula. El públic només pot cridar tres funcions:
--    ia_public_sessions (dates i places lliures, sense dades personals), ia_book i ia_lead.
--  * Les places es compten al servidor amb la data bloquejada (FOR UPDATE): dues reserves
--    simultànies no poden passar del màxim.
--  * L'estat de pagament només el canvia el webhook de Stripe (amb la service role) o l'admin.

create extension if not exists pgcrypto;

-- Configuració ------------------------------------------------------------
create table if not exists public.ia_settings (
  key text primary key,
  value text not null
);
insert into public.ia_settings (key, value) values ('payments', 'off') on conflict (key) do nothing;
alter table public.ia_settings drop constraint if exists ia_settings_payments;
alter table public.ia_settings add constraint ia_settings_payments check (key <> 'payments' or value in ('off', 'test'));

-- Admins ------------------------------------------------------------------
create table if not exists public.ia_admins (
  email text primary key
);
-- Després d'executar això: insert into public.ia_admins (email) values ('el-teu-correu');

create or replace function public.ia_is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.ia_admins a
    join auth.users u on lower(u.email) = lower(a.email)
    where u.id = auth.uid() and u.email_confirmed_at is not null
  );
$$;

-- Dates de taller -----------------------------------------------------------
create table if not exists public.ia_sessions (
  id uuid primary key default gen_random_uuid(),
  workshop_slug text not null check (workshop_slug ~ '^[a-z0-9-]{1,60}$'),
  workshop_name text not null check (char_length(workshop_name) <= 120),
  starts_at timestamptz not null,
  duration_min int not null check (duration_min between 30 and 600),
  price_cents int not null check (price_cents >= 0),
  capacity int not null default 6 check (capacity between 1 and 6),
  min_participants int not null default 4 check (min_participants between 1 and 6),
  mode text not null default 'presencial' check (mode in ('presencial', 'online')),
  language text not null default 'ca' check (language in ('ca', 'es', 'en')),
  location text check (char_length(location) <= 300),
  status text not null default 'draft' check (status in ('draft', 'open', 'confirmed', 'cancelled', 'done')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Inscripcions --------------------------------------------------------------
-- status:
--   waitlist         sense data: "avisa'm quan hi hagi data"
--   requested        plaça guardada, pagament desactivat: la confirma l'admin
--   pending_payment  plaça retinguda 35 min mentre la persona paga a Stripe
--   confirmed        pagada (webhook) o confirmada per l'admin
--   payment_failed / expired / cancelled / refunded
create table if not exists public.ia_bookings (
  id uuid primary key default gen_random_uuid(),
  session_id uuid references public.ia_sessions(id) on delete restrict,
  workshop_slug text not null check (workshop_slug ~ '^[a-z0-9-]{1,60}$'),
  full_name text not null check (char_length(full_name) between 2 and 120),
  email text not null check (char_length(email) <= 200 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  phone text check (char_length(phone) <= 40),
  activity text not null check (char_length(activity) between 1 and 200),
  comments text check (char_length(comments) <= 2000),
  -- Preferència d'horari: matins, tardes, caps_de_setmana (per decidir quan programar tallers)
  mode text not null default 'presencial' check (mode in ('presencial', 'online', 'empresa')),
  language text not null default 'ca' check (language in ('ca', 'es', 'en')),
  schedule_pref text[] not null default '{}' check (schedule_pref <@ array['matins', 'tardes', 'caps_de_setmana']::text[]),
  privacy_accepted_at timestamptz not null,
  status text not null check (status in ('waitlist', 'requested', 'pending_payment', 'confirmed', 'payment_failed', 'expired', 'cancelled', 'refunded')),
  payment_status text not null default 'none' check (payment_status in ('none', 'pending', 'paid', 'failed', 'refunded', 'manual')),
  amount_cents int,
  hold_expires_at timestamptz,
  stripe_checkout_id text unique,
  stripe_payment_intent text,
  access_token uuid not null default gen_random_uuid(),
  confirmation_sent_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
-- Evita reserves duplicades: un mateix correu no pot tenir dues places actives a la mateixa data.
create unique index if not exists ia_bookings_no_dup on public.ia_bookings (session_id, lower(email))
  where session_id is not null and status in ('requested', 'pending_payment', 'confirmed');
create unique index if not exists ia_bookings_no_dup_wait on public.ia_bookings (workshop_slug, lower(email))
  where session_id is null and status = 'waitlist';
create index if not exists ia_bookings_session on public.ia_bookings (session_id);

-- Consultes del formulari de contacte --------------------------------------
create table if not exists public.ia_leads (
  id uuid primary key default gen_random_uuid(),
  name text not null check (char_length(name) between 1 and 120),
  email text not null check (char_length(email) <= 200 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  phone text check (char_length(phone) <= 40),
  activity text not null check (char_length(activity) between 1 and 200),
  improve text not null check (char_length(improve) between 1 and 3000),
  contact_method text not null check (contact_method in ('correu', 'telefon', 'videotrucada', 'presencial')),
  service text check (char_length(service) <= 60),
  privacy_accepted_at timestamptz not null,
  created_at timestamptz not null default now()
);

-- Esdeveniments de Stripe ja processats (idempotència del webhook) ----------
create table if not exists public.ia_stripe_events (
  id text primary key,
  type text not null,
  received_at timestamptz not null default now()
);

-- updated_at ----------------------------------------------------------------
create or replace function public.ia_touch() returns trigger language plpgsql as $$
begin new.updated_at = now(); return new; end; $$;
drop trigger if exists ia_sessions_touch on public.ia_sessions;
create trigger ia_sessions_touch before update on public.ia_sessions for each row execute function public.ia_touch();
drop trigger if exists ia_bookings_touch on public.ia_bookings;
create trigger ia_bookings_touch before update on public.ia_bookings for each row execute function public.ia_touch();

-- Seguretat: RLS a totes les taules. Només els admins hi accedeixen directament.
alter table public.ia_settings enable row level security;
alter table public.ia_admins enable row level security;
alter table public.ia_sessions enable row level security;
alter table public.ia_bookings enable row level security;
alter table public.ia_leads enable row level security;
alter table public.ia_stripe_events enable row level security;

revoke all on public.ia_settings, public.ia_admins, public.ia_sessions, public.ia_bookings, public.ia_leads, public.ia_stripe_events from anon;

drop policy if exists ia_settings_admin_read on public.ia_settings;
create policy ia_settings_admin_read on public.ia_settings for select to authenticated using (public.ia_is_admin());
drop policy if exists ia_sessions_admin on public.ia_sessions;
create policy ia_sessions_admin on public.ia_sessions for all to authenticated using (public.ia_is_admin()) with check (public.ia_is_admin());
drop policy if exists ia_bookings_admin_read on public.ia_bookings;
create policy ia_bookings_admin_read on public.ia_bookings for select to authenticated using (public.ia_is_admin());
drop policy if exists ia_bookings_admin_update on public.ia_bookings;
create policy ia_bookings_admin_update on public.ia_bookings for update to authenticated using (public.ia_is_admin()) with check (public.ia_is_admin());
drop policy if exists ia_leads_admin_read on public.ia_leads;
create policy ia_leads_admin_read on public.ia_leads for select to authenticated using (public.ia_is_admin());
-- L'admin pot canviar l'estat d'una inscripció, però no les dades de pagament de Stripe.
revoke update on public.ia_bookings from authenticated;
grant update (status, payment_status) on public.ia_bookings to authenticated;
-- I no pot marcar com a pagada (paid) una inscripció: això només ho fa el webhook.
alter table public.ia_bookings drop constraint if exists ia_bookings_paid_has_stripe;
alter table public.ia_bookings add constraint ia_bookings_paid_has_stripe check (payment_status <> 'paid' or stripe_payment_intent is not null);

-- Places ocupades -------------------------------------------------------------
create or replace function public.ia_taken(p_session uuid) returns int
language sql stable security definer set search_path = public as $$
  select count(*)::int from public.ia_bookings
  where session_id = p_session
    and (status in ('requested', 'confirmed') or (status = 'pending_payment' and hold_expires_at > now()));
$$;
revoke all on function public.ia_taken(uuid) from public, anon, authenticated;

-- Funcions públiques ------------------------------------------------------------
-- Dates obertes i places lliures. Cap dada personal ni el lloc exacte.
create or replace function public.ia_public_sessions()
returns table (id uuid, workshop_slug text, workshop_name text, mode text, language text, starts_at timestamptz, duration_min int,
               price_cents int, capacity int, min_participants int, places_left int, status text)
language sql stable security definer set search_path = public as $$
  select s.id, s.workshop_slug, s.workshop_name, s.mode, s.language, s.starts_at, s.duration_min, s.price_cents, s.capacity,
         s.min_participants, greatest(s.capacity - public.ia_taken(s.id), 0), s.status
  from public.ia_sessions s
  where s.status in ('open', 'confirmed') and s.starts_at > now()
  order by s.starts_at;
$$;

create or replace function public.ia_book(
  p_session uuid, p_workshop text, p_name text, p_email text, p_phone text,
  p_activity text, p_comments text, p_schedule text[], p_mode text, p_language text, p_privacy boolean
) returns json
language plpgsql security definer set search_path = public as $$
declare
  s public.ia_sessions;
  mode text;
  b public.ia_bookings;
begin
  if p_privacy is not true then raise exception 'privacy'; end if;
  select value into mode from public.ia_settings where key = 'payments';

  if p_session is null then
    insert into public.ia_bookings (workshop_slug, full_name, email, phone, activity, comments, schedule_pref, mode, language, privacy_accepted_at, status)
    values (p_workshop, trim(p_name), lower(trim(p_email)), nullif(trim(p_phone), ''), trim(p_activity), nullif(trim(p_comments), ''), coalesce(p_schedule, '{}'),
            coalesce(p_mode, 'presencial'), coalesce(p_language, 'ca'), now(), 'waitlist')
    returning * into b;
  else
    select * into s from public.ia_sessions where id = p_session for update;
    if not found or s.status not in ('open', 'confirmed') or s.starts_at <= now() then raise exception 'closed'; end if;
    if public.ia_taken(s.id) >= s.capacity then raise exception 'full'; end if;
    insert into public.ia_bookings (session_id, workshop_slug, full_name, email, phone, activity, comments, schedule_pref, mode, language, privacy_accepted_at,
                                    status, payment_status, amount_cents, hold_expires_at)
    values (s.id, s.workshop_slug, trim(p_name), lower(trim(p_email)), nullif(trim(p_phone), ''), trim(p_activity), nullif(trim(p_comments), ''), coalesce(p_schedule, '{}'), s.mode, coalesce(p_language, s.language), now(),
            case when mode = 'test' then 'pending_payment' else 'requested' end,
            case when mode = 'test' then 'pending' else 'none' end,
            s.price_cents,
            case when mode = 'test' then now() + interval '35 minutes' end)
    returning * into b;
  end if;
  return json_build_object('id', b.id, 'token', b.access_token, 'status', b.status);
exception
  when unique_violation then raise exception 'duplicate';
end; $$;

create or replace function public.ia_lead(
  p_name text, p_email text, p_activity text, p_improve text, p_contact_method text,
  p_phone text, p_service text, p_privacy boolean
) returns void
language plpgsql security definer set search_path = public as $$
begin
  if p_privacy is not true then raise exception 'privacy'; end if;
  insert into public.ia_leads (name, email, phone, activity, improve, contact_method, service, privacy_accepted_at)
  values (trim(p_name), lower(trim(p_email)), nullif(trim(p_phone), ''), trim(p_activity), trim(p_improve), p_contact_method, nullif(p_service, ''), now());
end; $$;

-- Funcions d'admin ----------------------------------------------------------------
create or replace function public.ia_admin_cancel_session(p_session uuid) returns json
language plpgsql security definer set search_path = public as $$
declare paid int;
begin
  if not public.ia_is_admin() then raise exception 'forbidden'; end if;
  update public.ia_sessions set status = 'cancelled' where id = p_session;
  update public.ia_bookings set status = 'cancelled'
    where session_id = p_session and status in ('requested', 'pending_payment');
  select count(*) into paid from public.ia_bookings where session_id = p_session and payment_status = 'paid';
  -- Les pagades queden "confirmed" fins que es fa la devolució a Stripe (el webhook les passa a refunded).
  return json_build_object('paid', paid);
end; $$;

create or replace function public.ia_admin_set_payments(p_mode text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.ia_is_admin() then raise exception 'forbidden'; end if;
  if p_mode not in ('off', 'test') then raise exception 'Només off o test. El pagament real no està autoritzat.'; end if;
  update public.ia_settings set value = p_mode where key = 'payments';
end; $$;

revoke all on function public.ia_public_sessions(), public.ia_book(uuid, text, text, text, text, text, text, text[], text, text, boolean),
  public.ia_lead(text, text, text, text, text, text, text, boolean), public.ia_admin_cancel_session(uuid),
  public.ia_admin_set_payments(text), public.ia_is_admin() from public;
grant execute on function public.ia_public_sessions() to anon, authenticated;
grant execute on function public.ia_book(uuid, text, text, text, text, text, text, text[], text, text, boolean) to anon, authenticated;
grant execute on function public.ia_lead(text, text, text, text, text, text, text, boolean) to anon, authenticated;
grant execute on function public.ia_is_admin() to authenticated;
grant execute on function public.ia_admin_cancel_session(uuid), public.ia_admin_set_payments(text) to authenticated;
