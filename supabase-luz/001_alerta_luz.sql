-- Alerta Mes 12 · ariadnamartin.dev/luz/
-- Pégalo y ejecútalo una vez en el SQL Editor de Supabase. NO en el proyecto de Kidoweek.
--  * Nadie anónimo puede leer nada. El público solo puede llamar a luz_visita y luz_registro.
--  * Las visitas son un contador por día y canal: sin IP, sin cookies, sin identificadores.

create table if not exists public.luz_visitas (
  dia date not null,
  canal text not null check (canal ~ '^[a-z0-9-]{1,20}$'),
  n int not null default 0,
  primary key (dia, canal)
);

create table if not exists public.luz_registros (
  id bigint generated always as identity primary key,
  email text not null check (char_length(email) <= 200 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  vence date check (vence = date_trunc('month', vence)::date),  -- primer día del mes; null = no lo sabe
  hogar text[] not null default '{}' check (hogar <@ array['aerotermia', 'coche', 'placas']::text[]),
  revisar_ya boolean not null default false,
  acepta_aviso_at timestamptz not null,
  acepta_recomendaciones_at timestamptz,
  texto_version text not null,
  canal text not null check (canal ~ '^[a-z0-9-]{1,20}$'),
  created_at timestamptz not null default now()
);
create unique index if not exists luz_registros_email on public.luz_registros (lower(email));

alter table public.luz_visitas enable row level security;
alter table public.luz_registros enable row level security;
revoke all on public.luz_visitas, public.luz_registros from anon, authenticated;

create or replace function public.luz_canal(p text) returns text
language sql immutable set search_path = public as $$
  select case when lower(coalesce(p, '')) in ('ig', 'tiktok', 'yt', 'foros', 'grupos', 'amigos') then lower(p)
              when coalesce(p, '') = '' then 'directo' else 'otro' end;
$$;

create or replace function public.luz_visita(p_canal text) returns void
language sql security definer set search_path = public as $$
  insert into public.luz_visitas (dia, canal, n)
  values ((now() at time zone 'Europe/Madrid')::date, public.luz_canal(p_canal), 1)
  on conflict (dia, canal) do update set n = luz_visitas.n + 1;
$$;

-- Un email repetido no cambia nada y responde igual, para no revelar quién está apuntado.
create or replace function public.luz_registro(
  p_email text, p_vence date, p_hogar text[], p_revisar boolean,
  p_aviso boolean, p_recomendaciones boolean, p_texto text, p_canal text
) returns void
language plpgsql security definer set search_path = public as $$
begin
  if p_aviso is not true then raise exception 'consentimiento'; end if;
  if (select count(*) from public.luz_registros where created_at > now() - interval '1 hour') >= 200 then
    raise exception 'limite';
  end if;
  insert into public.luz_registros (email, vence, hogar, revisar_ya, acepta_aviso_at, acepta_recomendaciones_at, texto_version, canal)
  values (lower(trim(p_email)), p_vence, coalesce(p_hogar, '{}'), coalesce(p_revisar, false), now(),
          case when p_recomendaciones then now() end, left(coalesce(p_texto, '?'), 20), public.luz_canal(p_canal))
  on conflict (lower(email)) do nothing;
end; $$;

revoke all on function public.luz_canal(text), public.luz_visita(text),
  public.luz_registro(text, date, text[], boolean, boolean, boolean, text, text) from public, anon, authenticated;
grant execute on function public.luz_visita(text),
  public.luz_registro(text, date, text[], boolean, boolean, boolean, text, text) to anon, authenticated;

-- Resultados. Solo se ven desde el panel de Supabase. No cuenta el canal «amigos».
--   select * from luz_resultado;    veredicto de la semana
--   select * from luz_por_canal;    qué canal funciona
--   select * from luz_pendientes;   a quién escribir y cuándo
create or replace view public.luz_resultado with (security_invoker = true) as
with t as (
  select (select coalesce(sum(n), 0) from public.luz_visitas where canal <> 'amigos') as visitas,
         count(*) as registros,
         count(*) filter (where revisar_ya or vence <= (now() at time zone 'Europe/Madrid')::date + 60) as calientes
  from public.luz_registros where canal <> 'amigos'
)
select visitas, registros, calientes,
  case when registros >= 25 and calientes >= 8 then 'SIGUE: consulta el alta antes de añadir comisiones'
       when registros >= 25 then 'SIGUE SIN PROGRAMAR: busca vencimientos cercanos'
       when visitas < 150 then 'NO VÁLIDA: faltan visitas'
       when registros >= 10 then 'CAMBIA UNA COSA y repite una semana'
       else 'PIVOTA: la oferta no interesa' end as decision
from t;

create or replace view public.luz_por_canal with (security_invoker = true) as
select canal, coalesce(v.visitas, 0) as visitas, coalesce(r.registros, 0) as registros, coalesce(r.calientes, 0) as calientes
from (select canal, sum(n) as visitas from public.luz_visitas group by canal) v
full join (select canal, count(*) as registros,
             count(*) filter (where revisar_ya or vence <= (now() at time zone 'Europe/Madrid')::date + 60) as calientes
           from public.luz_registros group by canal) r using (canal)
order by registros desc, visitas desc;

create or replace view public.luz_pendientes with (security_invoker = true) as
select email, vence, vence - 45 as avisar_el, revisar_ya, hogar,
       acepta_recomendaciones_at is not null as acepta_recomendaciones, canal, created_at
from public.luz_registros order by revisar_ya desc, vence nulls last;

revoke all on public.luz_resultado, public.luz_por_canal, public.luz_pendientes from anon, authenticated;
