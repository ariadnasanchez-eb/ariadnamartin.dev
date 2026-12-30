# Alerta Mes 12: puesta en marcha

Mientras `CFG` en `luz/index.html` esté vacío, la página es una vista previa y no guarda nada.

1. En https://supabase.com/dashboard, abre el proyecto `ariadna-ia` o créalo (región **Frankfurt, eu-central-1**). No uses el de Kidoweek.
2. *SQL Editor*: pega y ejecuta `001_alerta_luz.sql`.
3. *Settings → API*: copia la *Project URL* y la *publishable key* a `CFG` en `luz/index.html`. Nunca la clave secreta.
4. Publica, abre https://ariadnamartin.dev/luz/?c=amigos y regístrate con tu email.
5. En el *SQL Editor*: `select * from luz_pendientes;` debe mostrarte. Bórrate con
   `delete from luz_registros where email = 'tu-email';`

## Enlaces por canal
`?c=ig`, `?c=tiktok`, `?c=yt`, `?c=foros`, `?c=grupos`. Con familia y amigos usa siempre `?c=amigos`: no cuenta en el resultado.

## Consultas
- `select * from luz_resultado;` veredicto de la semana
- `select * from luz_por_canal;` qué canal funciona
- `select * from luz_pendientes;` a quién escribir y cuándo

## Antes de publicar otra semana de prueba
Vacía las visitas con `truncate luz_visitas;`. No borres registros: les has prometido un aviso.
