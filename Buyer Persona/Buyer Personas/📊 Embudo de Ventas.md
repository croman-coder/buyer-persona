---
type: embudo-ventas
created: '2026-11-23'
updated: '2026-11-23'
period_start: '2026-10-24'
period_end: '2026-11-23'
tags:
- embudo
- bitrix
- conversion
---

# 📊 Embudo de ventas — lo que dice el CRM

> [!info] **Armado por script el 2026-11-23** contra Bitrix24.
> Período: **2026-10-24 al 2026-11-23** (30 días).
>
> [!danger] **La versión anterior de este documento tenía los números
> inventados.** Mostraba un embudo de 5.000 personas → 400 leads → 150
> cotizaciones y una «conversión global del 3,0%», mientras cada sección de
> abajo decía «Sin datos de esta etapa» y «Total de leads: 0». Un diagrama
> prolijo con cifras que no salieron de ningún lado es peor que una página
> vacía: la página vacía se nota.
>
> Acá cada etapa se dibuja **sólo si hay dato**. Donde la medición se corta, se
> dice dónde y por qué.

---

## 1️⃣ Entran: 14.886 leads

De los cuales **13.822 (92,9%) vienen de Meta Ads**. El CRM guarda la cuenta de origen, así que la pauta y el CRM se pueden cruzar.

| Origen | Leads | % |
|---|---|---|
| JETOUR Meta Ads - Cuenta Madre | 1.642 | 11,0% |
| RENEW Meta Ads - Cuenta Madre | 1.379 | 9,3% |
| JMEV Meta Ads - Cuenta Madre | 1.377 | 9,3% |
| MITSUBISHI Meta Ads - Cuenta Madre | 1.268 | 8,5% |
| GWM Meta Ads - Cuenta Asesores | 1.192 | 8,0% |
| JETOUR Meta Ads - Cuenta Asesores | 1.147 | 7,7% |
| JAC Meta Ads - Cuenta Madre | 820 | 5,5% |
| ZEEKR Meta Ads - Cuenta Madre | 740 | 5,0% |
| RENAULT Meta Ads - Cuenta Madre | 733 | 4,9% |
| Prospecto del asesor | 607 | 4,1% |
| GWM Meta Ads - Cuenta Madre | 604 | 4,1% |
| SOUEAST Meta Ads - Cuenta Asesores | 593 | 4,0% |

---

## 2️⃣ El cuello de botella: el contacto

> [!danger] **1.651 leads (11,1%) no fueron contactados.**
>
> A un CPL de **$1,92**, los leads de pauta que nadie llamó representan aproximadamente **$2.951** de inversión en Meta que no llegó a una conversación.
>
> No es plata tirada del todo — un lead sin contactar todavía se puede llamar — pero cada día que pasa vale menos.

| Estado del lead | Leads | % |
|---|---|---|
| Leads contactado | 9.093 | 61,1% |
| Nuevos Leads sin contactar | 1.651 | 11,1% |
| Solo curiosidad | 1.429 | 9,6% |
| Convertido a Negociación | 1.178 | 7,9% |
| Incontactable | 688 | 4,6% |
| Datos falsos / Spam / Repetidos | 481 | 3,2% |
| No Califica para Credito | 94 | 0,6% |
| Lead en espera | 68 | 0,5% |
| Busca otro producto | 49 | 0,3% |
| Duplicado | 37 | 0,2% |
| Falta de Stock | 29 | 0,2% |
| Leads para difusión | 27 | 0,2% |

Descartados por calidad (duplicado, spam, datos falsos, no califica, incontactable): **1.349** (9,1%). Ese porcentaje es la mejor medida de la calidad del lead que entrega la pauta: si sube, el problema está antes del CRM.

---

## 3️⃣ Dónde se corta la medición

> [!warning] **El embudo NO se puede cerrar hasta la venta para la mayoría de las marcas, y no es un problema de este documento: es que los deals no están en el CRM.**

| Embudo | Deals (histórico) | Ganados | En este período |
|---|---|---|---|
| GWM Ventas | 991 | 58 | 379 |
| JETOUR Ventas | 732 | 54 | 480 |
| MITSUBISHI Ventas | 360 | 6 | 233 |
| JAC Ventas | 296 | 23 | 113 |
| SOUEAST Ventas | 175 | 40 | 46 |
| RENEW Ventas | 117 | 56 | 40 |
| JMEV Ventas | 42 | 0 | 21 |
| LEAPMOTOR Ventas | 36 | 0 | 32 |
| ZEEKR Ventas | 9 | 0 | 4 |
| XPENG Ventas | 4 | 0 | 1 |

---

## 4️⃣ Lo que sí cerró en el CRM

**32 ventas** por **$799.575** en el período, concentradas en los embudos que sí se usan:

| Embudo | Ventas | Monto |
|---|---|---|
| JETOUR Ventas | 14 | $398.310 |
| SOUEAST Ventas | 8 | $217.027 |
| GWM Ventas | 5 | $21.990 |
| RENEW Ventas | 3 | $74.645 |
| MITSUBISHI Ventas | 2 | $87.603 |

> Este número mide **lo que el CRM registra**, no lo que la empresa vendió. Para las unidades reales del grupo está CADAM, que es otra fuente y otro evento (matriculación, no cierre).


---

## 🎯 Las dos cosas que este embudo dice hacer

1. **Llamar a los 1.651 leads sin contactar.** Es el número más
   grande y el más barato de mover: no requiere pauta nueva ni creatividad
   nueva, sólo que alguien los llame. Todo lo demás del embudo está aguas
   abajo de esto.
2. **Decidir si el CRM es el sistema de cierre o no.** Hoy es una respuesta a
   medias: RENEW cierra ahí, GWM y JETOUR ni siquiera abren un deal. Mientras
   siga así, «conversión de lead a venta» es una métrica que no existe para la
   mayor parte del negocio — y ninguna herramienta la va a poder calcular.


---

*Armado el 2026-11-23 por `armar-embudo.py`. Volvé a correrlo en vez de editarlo a mano.*

