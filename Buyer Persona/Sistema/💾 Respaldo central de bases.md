---
tipo: sistema
actualizado: 2026-11-24
---

# 💾 Respaldo central de bases (desde el 24/11/2026)

Cada app ya tenía su respaldo nocturno **en el mismo servidor** (SRPY186, `~/backups`, 14 días). El 24/11/2026 se sumó una copia **fuera del servidor** con registro de cada movimiento.

## Cómo funciona

| Hora | Dónde | Qué hace |
|---|---|---|
| 02:30 a 03:51 | SRPY186 | Cada app hace su `pg_dump` verificado (Taller, Selección, Renew, Presupuesto, los 6 Supabase, Botika, Ads, Directus, Pantallas y `respaldar-otras-bases.sh` con el resto) |
| **04:20** | SRPY186 | `~/bin/respaldo-central.sh`: junta lo de las últimas 26 h, saca sha256 de cada archivo y lo copia a la DGX en `central/AAAA-MM-DD/`; mide el tamaño en vivo de cada base |
| **05:10** | DGX | `~/bin/verificar-central-dgx.sh`: `sha256sum -c` de la carpeta del día, rota a 30 días, avisa por ntfy si falta o falla |

La llave que usa SRPY186 para escribir en la DGX es de **solo escritura** (rrsync `-wo`): si alguien entra a SRPY186 no puede leer ni borrar la copia de la DGX.

## Dónde están los registros

- `~/backups/registro-central.csv` (SRPY186): una línea por corrida (fecha, archivos, bytes, GB, resultado DGX y NAS).
- `~/backups/registro-bases.csv` (SRPY186): una línea por base y por día con su tamaño en vivo, para ver cómo crece cada una.
- `~/respaldos-srpy186/central-verificacion.csv` (DGX): lo que verificó el cron de las 05:10.
- `~/respaldos-srpy186/central/AAAA-MM-DD/manifest.csv` y `manifest.sha256`: qué archivos hay y su huella.
- Logs: `~/backups/respaldo-central.log` (SRPY186).

## Tamaños medidos el 24/11/2026

- **Bases Postgres en vivo (sin la base interna `_supabase`): 3,73 GB.**
- **Respaldo de una noche: 50 archivos, 4,31 GB** (comprimido, incluye también los archivos de Ads, Presupuesto y Kuma, y la base de Selección dos veces).
- Desde el 24/11 la base de Selección ya no se copia duplicada: la copia a la DGX baja de 4,4 a ~2,5 GB por noche.
- En la DGX (antes de ese ajuste): 4,4 GB por día, 30 días de historia = unos 130 GB. Hay 3,0 TB libres.

| Base | MB en vivo |
|---|---:|
| Selección SRPY (`srpy-postgres/seleccion`, con los CV) | 2041 |
| Bot / Botika (`bot-supabase-db`) | 931 |
| Coolify | 243 |
| Bitrix (`bitrix-supabase-db`) | 172 |
| Cotizador (`cotizacionsr`) | 43 |
| PDI (`pdi-supabase-db`) | 38 |
| Renew subastas espejo | 31 |
| SR360 Taller | 30 |
| CRM | 24 |
| Tasación | 24 |
| Compras | 22 |
| Renew (`srpy-postgres/renew`) | 16 |
| Renew Supabase | 15 |
| Presupuesto | 11 |
| Callbot | 9 |
| Supoclip, Marcación (`5tho60…`), Operaciones | 8 cada una |
| Monitoreo, `srpy` | 7 cada una |

## Los tres lugares

1. **SRPY186** (`~/backups`): 14 días, lo hace cada app. Pesa hoy 82 GB (incluye espejos de storage).
2. **DGX Spark**: 30 días, con verificación diaria. **Activo.**
3. **NAS** (`\\192.168.222.9\Marketing\respaldos-bases`, lo copia la DGX a las 05:30; lunes a sábado sin Selección ~0,5 GB, domingos con Selección; 30 días ≈ 25 GB): **falta la credencial.** La dirección 192.168.221.50 que se dio el 24/11 resultó ser una impresora Ricoh (Web Image Monitor), no un NAS: no se le mandó nada. Por ahora solo la DGX. El script ya tiene el gancho: cuando exista, se define `NAS_CON` en el cron (ver `docs/respaldo-central.md` del repo de Hermes Agente) y empieza a copiar solo.

## Qué falta

- Dirección, protocolo (SMB, NFS o SSH) y usuario con permiso de escritura del NAS.
- La copia fuera del edificio (B2) ya tiene su script `respaldo-externo.sh`, apagado.
- Prueba de restauración de una base desde la copia de la DGX: todavía no está programada (la verificación diaria comprueba que los archivos no estén dañados, pero no los restaura).
- Código fuente: `~/Escritorio/HERMES AGENTE/scripts/respaldo-central.sh` y `verificar-central-dgx.sh`.
