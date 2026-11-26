#!/usr/bin/env python3
"""Vigía semanal de las novedades de Meta Ads. Determinista: SIN modelo de lenguaje.

Qué hace, cada lunes 06:00 (Hermes, --no-agent, notebook):

  1. Baja 18 páginas OFICIALES de Meta (14 fijas más las de cada versión vigente de la Marketing API, hasta 6): documentación de la
     Marketing API en su versión Markdown, precios de WhatsApp, versiones de Graph, blog de desarrolladores y novedades de negocio.
     Las normaliza (sin fechas de render, menús ni UI) y las compara por líneas con la foto de la semana anterior.
  2. Las líneas NUEVAS de cada fuente se copian, tal cual y como cita, a una nota APARTE:
         Seguridad/🔄 Novedades Meta Ads — Cambios detectados.md
     Es contenido bajado de internet, sin verificar, y NO debe llegar a ningún modelo ni agente. Por eso vive en Seguridad/ y no en
     Sistema/: Seguridad/ está fuera de las listas de lectura del Cerebro de Croman Ads (la IA de pauta, el asistente y el MCP) y fuera
     del índice por significado de Hermes (`vault_embeddings.py`, que indexa todo menos Seguridad, .obsidian y .trash). En Sistema/ la
     habría indexado ese índice cada hora y la habrían consultado agentes de Hermes que tienen herramientas.
     Ojo, lo que NO resuelve esa carpeta: el espejo de AIS-OS (`sync-buyer-persona.sh`, rsync sin excluir Seguridad/) y la publicación del
     vault a git (`git add -A "Buyer Persona"`) la copian igual. Quien la lea es Croman o Claude en una sesión suya.
  3. Lee (solo lee) la nota principal `Sistema/🔄 Novedades Meta Ads.md`: su sección «Fechas que vienen» y la fila de versiones de la
     tabla, para avisar una sola vez por fecha cuando una vence en los próximos 30 días (o pasó hace menos de 14 sin figurar como resuelta).
  4. Escribe en stdout un aviso corto (Hermes lo entrega por el canal del job). Sin nada que avisar: silencio total.

Lo que NO hace, a propósito:
  - NUNCA escribe en la nota principal: cero ediciones, ni siquiera su «actualizado». La abre en solo lectura. Esa nota la lee la IA de
    pauta (su sección «Lo que importa ya»), el asistente de la app y las herramientas MCP; un agente que escribiera ahí texto de internet
    sin revisión sería una puerta de inyección. La síntesis y el paso a la nota principal los hace Croman (o Claude en una sesión con su OK).
  - No usa ningún modelo (un modelo local chico inventa fechas y datos) y no sintetiza: detecta por diferencia.
  - No sigue enlaces fuera de dominios de Meta. Todo lo bajado es dato hostil: nunca se interpreta ni se ejecuta, y cada línea que llega a
    la nota va como cita, una por renglón, sin poder crear un encabezado, un callout, una etiqueta ni salirse de la cita.
  - Nada bajado de internet sale por el aviso, por stderr ni por el estado: solo nombres de fuentes (constantes), contadores, tipos de
    error y fechas de la nota principal. Con --seco las citas van a un archivo aparte (estado/seco/), nunca a stdout.

Dónde guarda las cosas (fuera del vault): ~/.hermes/state/novedades-meta/ (o $NOVEDADES_META_ESTADO)
    snapshots/<fuente>.txt      el texto normalizado de la semana anterior
    estado.json                 hash, fecha y estado de cada fuente
    fechas-avisadas.json        fechas ya avisadas (una vez por fecha)
    respaldo/                   las últimas 8 versiones de la nota de cambios
    seco/                       las entradas que escribiría una corrida --seco (las últimas 8)
    ultima-corrida.json         latido: cuándo corrió y cuántas fuentes leyó (también detecta un reloj raro)
    .lock                       una sola corrida a la vez (la segunda sale en silencio con código 0)

Primera corrida de una fuente: solo guarda la base, sin avisar. Una fuente que falla o que cambia de forma radical (más del 60 % de sus
líneas nuevas) no se trata como novedad: se marca «con problema» a lo sumo una vez por semana.

Uso:
  novedades_meta.py [--seco] [--hoy AAAA-MM-DD] [--estado DIR] [--vault DIR] [--solo TEXTO]
    --seco     no escribe nada en el vault ni en el estado (salvo estado/seco/) y no avisa: imprime solo contadores y nombres de fuentes
    --hoy      simula la fecha de hoy (pruebas del vigía de fechas)
    --estado   carpeta de estado (por defecto $NOVEDADES_META_ESTADO o ~/.hermes/state/novedades-meta)
    --vault    la carpeta «Buyer Persona» del vault, con Sistema/ y Seguridad/ (por defecto <proyecto>/Buyer Persona)
    --solo     solo las fuentes cuyo id o nombre contiene TEXTO (depuración)
Código de salida: 0 bien (con o sin aviso); 1 error (una línea «ERROR: ...» en stderr, visible en `hermes cron list`).
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import html
import http.client
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unicodedata
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse

PROYECTO = Path(__file__).resolve().parents[1]
VAULT_POR_DEFECTO = PROYECTO / "Buyer Persona"


def estado_por_defecto() -> Path:
    return Path(os.environ.get("NOVEDADES_META_ESTADO") or (Path.home() / ".hermes" / "state" / "novedades-meta"))

NOTA_PRINCIPAL = "🔄 Novedades Meta Ads.md"
NOTA_CAMBIOS = "🔄 Novedades Meta Ads — Cambios detectados.md"
RUTA_NOTA_CAMBIOS = "Seguridad/🔄 Novedades Meta Ads — Cambios detectados"   # como se la nombra en el aviso (carpeta Seguridad/ del vault)

AVISO_FIJO = "Contenido bajado de internet sin verificar. No es una fuente para la IA de pauta ni para el asistente."
SELLO = "Sin verificar; no entra a «Lo que importa ya» hasta que lo revise Croman."
MARCADOR_ENTRADAS = "<!-- nm:entradas -->"
MARCADOR_ENTRADA = re.compile(r"^<!-- nm:entrada (\d{4}-\d{2}-\d{2}) -->$")

UA = "Mozilla/5.0 (compatible; SRPYNovedadesMeta/1.0)"
HOSTS_PERMITIDOS = {"developers.facebook.com", "www.facebook.com", "facebook.com", "business.facebook.com", "about.fb.com"}
MAX_BYTES = 8_000_000
TIMEOUT_S = 45                 # espera máxima de cada lectura del socket
MAX_TIEMPO_DESCARGA_S = 90     # y tope TOTAL por descarga (un servidor que gotea un byte por segundo no se espera para siempre)
BLOQUE_S = 65536
MAX_VERSIONES = 6
ESPERA_REINTENTO_S = 3
PAUSA_ENTRE_FUENTES_S = 1.0

MIN_LINEAS = 5                 # una página con menos líneas que esto no es una lectura válida
MAX_LINEA_GUARDADA = 2000
MAX_LINEA_CITA = 300
MAX_LINEAS_POR_FUENTE = 40
MAX_CARACTERES_POR_FUENTE = 4000
FRACCION_CAMBIO_RADICAL = 0.60
LINEAS_MINIMAS_PARA_RADICAL = 8
DIAS_ENTRADA_VIGENTE = 42      # 6 semanas
RESPALDOS_A_GUARDAR = 8
DIAS_ENTRE_AVISOS_DE_PROBLEMA = 7
MAX_PROBLEMAS_EN_AVISO = 4
DIAS_MAX_ENTRE_CORRIDAS = 30   # más que esto sin correr (o una fecha anterior a la última corrida) = reloj raro
DIAS_ADELANTE = 30
DIAS_ATRAS = 14


class FuenteError(Exception):
    """Una fuente no se pudo leer o no es una lectura válida."""


class ErrorFatal(Exception):
    """Algo que impide seguir: se informa como una línea ERROR y salida 1."""


# --------------------------------------------------------------------------------------------------------------------
# Fuentes
# --------------------------------------------------------------------------------------------------------------------

DEV = "https://developers.facebook.com"
MAPI = DEV + "/documentation/ads-commerce/marketing-api"
WA = DEV + "/documentation/business-messaging/whatsapp"


@dataclass(frozen=True)
class Fuente:
    id: str
    nombre: str
    url: str
    formato: str = "md"          # md: versión Markdown de la página (<página>.md) · html: texto visible de la página
    opcional: bool = False       # un 404 sin base previa no es un problema (p. ej. la página del año que recién empieza)


def fuentes_fijas(hoy: date) -> list[Fuente]:
    return [
        Fuente("mapi-changelog", "Marketing API · registro de cambios", MAPI + "/marketing-api-changelog.md"),
        Fuente("mapi-versiones", "Marketing API · versiones y bajas", MAPI + "/marketing-api-changelog/versions.md"),
        Fuente("mapi-fuera-de-ciclo", "Marketing API · cambios fuera de ciclo (índice)", MAPI + "/out-of-cycle-changes.md"),
        Fuente(f"mapi-fuera-de-ciclo-{hoy.year}", f"Marketing API · cambios fuera de ciclo {hoy.year}",
               MAPI + f"/out-of-cycle-changes/occ-{hoy.year}.md", opcional=True),
        Fuente("mapi-versionado", "Marketing API · versionado", MAPI + "/overview/versioning.md"),
        Fuente("mapi-limites", "Marketing API · límites de uso", MAPI + "/overview/rate-limiting.md"),
        Fuente("mapi-ctwa", "Anuncios que van a WhatsApp (CTWA)", MAPI + "/ad-creative/messaging-ads/click-to-whatsapp.md"),
        Fuente("mapi-leads", "Anuncios de formulario (leads)", MAPI + "/guides/lead-ads.md"),
        Fuente("mapi-advantage", "Campañas Advantage+", MAPI + "/advantage-campaigns.md"),
        Fuente("capi-leads", "Conversions API para CRM (leads)", DEV + "/documentation/ads-commerce/conversions-api/conversion-leads-integration.md"),
        Fuente("wa-precios", "WhatsApp · precios", WA + "/pricing.md"),
        Fuente("graph-versiones", "Graph API · versiones", DEV + "/docs/graph-api/changelog/versions/", "html"),
        Fuente("blog-desarrolladores", "Blog de desarrolladores de Meta", DEV + "/blog/", "html"),
        Fuente("noticias-negocios", "Novedades de Meta for Business", "https://www.facebook.com/business/news", "html"),
    ]


_FILA_VERSION = re.compile(r"^\|\s*(v\d{1,3}\.0)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|?$")
_FECHA_LARGA = re.compile(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})")


def _fecha_larga(texto: str) -> date | None:
    m = _FECHA_LARGA.search(texto)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%B %d %Y").date()
    except ValueError:
        return None


def _numero(v: str) -> int:
    return int(v[1:].split(".")[0])


def versiones_vigentes(lineas: list[str], hoy: date) -> list[str]:
    """Las versiones de la Marketing API que todavía rigen (baja «TBD» o en el futuro), según la tabla de versiones. Como mucho las 6 más altas:
    una tabla rota o hostil no puede hacer que se bajen cientos de páginas."""
    vigentes = []
    for linea in lineas:
        m = _FILA_VERSION.match(linea)
        if not m:
            continue
        baja = m.group(3)
        if baja.upper().startswith("TBD"):
            vigentes.append(m.group(1))
            continue
        f = _fecha_larga(baja)
        if f is not None and f >= hoy:
            vigentes.append(m.group(1))
    return sorted(set(vigentes), key=_numero, reverse=True)[:MAX_VERSIONES]


def fuentes_de_versiones(versiones: list[str]) -> list[Fuente]:
    """La página de cambios de cada versión vigente. La ruta es fija; solo el número de versión sale de la tabla."""
    validas = sorted({v for v in versiones if re.fullmatch(r"v\d{1,3}\.0", v)}, key=_numero, reverse=True)[:MAX_VERSIONES]
    return [Fuente(f"mapi-version-{v[1:]}", f"Marketing API · cambios de {v}", f"{MAPI}/marketing-api-changelog/version{v[1:]}.md") for v in validas]


# --------------------------------------------------------------------------------------------------------------------
# Descarga (solo dominios de Meta)
# --------------------------------------------------------------------------------------------------------------------

def url_permitida(url: str) -> bool:
    p = urlparse(url)
    return p.scheme == "https" and (p.hostname or "") in HOSTS_PERMITIDOS


class _SoloMeta(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not url_permitida(newurl):
            raise FuenteError("redirección fuera de Meta")          # sin el host: es texto del servidor, no se repite en ningún aviso
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def descargar(url: str) -> bytes:
    """Los bytes de una página de Meta. Todo lo que sale mal se traduce a un FuenteError con un mensaje FIJO (código HTTP o nombre del tipo de
    error): nunca se repite texto que venga del servidor."""
    if not url_permitida(url):
        raise FuenteError("dirección fuera de los dominios de Meta")
    # Accept: */* a propósito: con «text/html» la versión .md devuelve la cáscara de la app, sin el texto.
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Accept": "*/*"})
    limite = time.monotonic() + MAX_TIEMPO_DESCARGA_S
    trozos: list[bytes] = []
    total = 0
    try:
        with urllib.request.build_opener(_SoloMeta).open(req, timeout=TIMEOUT_S) as r:
            esperado = r.headers.get("Content-Length")
            while True:
                if time.monotonic() > limite:
                    raise FuenteError("descarga demasiado lenta")
                bloque = r.read1(min(BLOQUE_S, MAX_BYTES + 1 - total))      # read1: vuelve apenas hay algo, así el tope de tiempo se mira seguido
                if not bloque:
                    break
                trozos.append(bloque)
                total += len(bloque)
                if total > MAX_BYTES:
                    raise FuenteError("respuesta demasiado grande")
    except HTTPError as e:
        raise FuenteError(f"HTTP {int(e.code)}") from None
    except FuenteError:
        raise
    except (URLError, TimeoutError, OSError, http.client.HTTPException, ValueError) as e:
        raise FuenteError(f"sin respuesta ({type(e).__name__})") from None
    if esperado is not None and esperado.strip().isdigit() and total != int(esperado):
        raise FuenteError("respuesta incompleta")
    return b"".join(trozos)


def con_reintento(fetch, url: str) -> bytes:
    """Un reintento: Meta devuelve a veces un 400 o un corte suelto que a los pocos segundos no está."""
    try:
        return fetch(url)
    except FuenteError as primero:
        if "fuera de" in str(primero):          # nunca se reintenta lo que no se debe seguir
            raise
        if ESPERA_REINTENTO_S:
            time.sleep(ESPERA_REINTENTO_S)
        return fetch(url)


# --------------------------------------------------------------------------------------------------------------------
# Normalización: de la página al texto estable (lista de líneas)
# --------------------------------------------------------------------------------------------------------------------

_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")
_SELECTORES = re.compile("[\ufe00-\ufe0f\U000e0100-\U000e01ef]")      # selectores de variación (categoría Mn): invisibles
_MARCA_MD = 'data-testid="developer-docs-markdown-page"'
_ENLACE_MD = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
# Lo que cambia solo, sin que la página haya cambiado: sellos de actualización y textos de la interfaz.
VOLATILES = [
    re.compile(r"^Updated:\s", re.I),
    re.compile(r"^Last updated\b", re.I),
    re.compile(r"^(Copy for LLM|View as Markdown)$", re.I),
    re.compile(r"\bnonce[-=:]\s*\w+", re.I),
]


def limpiar_linea(s: str) -> str:
    """Una línea sin saltos ni controles ni caracteres invisibles (bidi, ancho cero): es la que se guarda y la que se cita."""
    s = unicodedata.normalize("NFC", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) not in ("Cf", "Cs"))
    s = _SELECTORES.sub("", s)
    s = _CONTROL.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()[:MAX_LINEA_GUARDADA]


def texto_de_md(raw: bytes) -> str:
    """El Markdown de una página .md de Meta, que viene dentro de un <pre> marcado. Se busca con find (lineal): una regex sobre
    `<pre ...>` repetido y sin cerrar tarda tiempo cuadrático."""
    t = raw.decode("utf-8", "replace")
    i = t.find(_MARCA_MD)
    ini = t.rfind("<pre", 0, i) if i != -1 else -1
    gt = t.find(">", i) if i != -1 else -1
    fin = t.find("</pre>", gt + 1) if gt != -1 else -1
    if i == -1 or ini == -1 or ">" in t[ini:i] or fin == -1:
        raise FuenteError("no es la versión Markdown de la página")
    return _ENLACE_MD.sub(r"\1", html.unescape(t[gt + 1:fin]))


_OMITIR = {"script", "style", "noscript", "template", "svg", "head", "iframe", "nav", "aside", "button", "footer", "select", "form"}
_BLOQUE = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "br", "section", "article", "table", "ul", "ol", "pre", "blockquote", "td", "th", "dd", "dt"}


class _TextoVisible(HTMLParser):
    """El texto de <main> (o de toda la página si no tiene <main>), sin menús, scripts ni botones."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.omitir = 0
        self.en_main = 0
        self.vio_main = False
        self.main: list[str] = []
        self.todo: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.en_main += 1
            self.vio_main = True
        if tag in _OMITIR:
            self.omitir += 1
        if tag in _BLOQUE:
            self.main.append("\n")
            self.todo.append("\n")

    def handle_endtag(self, tag):
        if tag == "main" and self.en_main:
            self.en_main -= 1
        if tag in _OMITIR and self.omitir:
            self.omitir -= 1
        if tag in _BLOQUE:
            self.main.append("\n")
            self.todo.append("\n")

    def handle_data(self, data):
        if not self.omitir:
            self.todo.append(data)
            if self.en_main:
                self.main.append(data)


def texto_de_html(raw: bytes) -> str:
    p = _TextoVisible()
    try:
        p.feed(raw.decode("utf-8", "replace"))
        p.close()
    except Exception as e:  # HTMLParser puede fallar con marcado roto: es una fuente ilegible, no un error del script
        raise FuenteError(f"HTML ilegible ({type(e).__name__})") from None
    texto = "".join(p.main if p.vio_main and "".join(p.main).strip() else p.todo)
    return texto


def normalizar(raw: bytes, formato: str) -> list[str]:
    """Lista de líneas estables. Misma página dos veces (aunque cambien los sellos de fecha) = mismas líneas."""
    cuerpo = texto_de_md(raw) if formato == "md" else texto_de_html(raw)
    lineas = []
    for l in cuerpo.splitlines():
        l = limpiar_linea(l)
        if l and not any(v.search(l) for v in VOLATILES):
            lineas.append(l)
    if len(lineas) < MIN_LINEAS:
        raise FuenteError(f"página casi vacía ({len(lineas)} líneas)")
    return lineas


def hash_de(lineas: list[str]) -> str:
    return hashlib.sha256("\n".join(lineas).encode("utf-8")).hexdigest()


def lineas_nuevas(viejo: list[str], nuevo: list[str]) -> list[str]:
    """Las líneas de `nuevo` que no estaban en `viejo` (por cantidad, en el orden en que aparecen). Reordenar no cuenta como cambio."""
    disponibles = Counter(viejo)
    salida = []
    for l in nuevo:
        if disponibles[l] > 0:
            disponibles[l] -= 1
        else:
            salida.append(l)
    return salida


# --------------------------------------------------------------------------------------------------------------------
# La misma lógica que usa Croman Ads para leer una nota (src/lib/vault/texto.ts e indice.ts), replicada para vigilar
# que la nota de cambios no se pueda confundir con la principal y para leer las secciones de fechas.
# --------------------------------------------------------------------------------------------------------------------

def clave_texto(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.category(c).startswith("M")).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _sin_cierre(s: str) -> str:
    fin = len(s)
    while fin > 0 and s[fin - 1].isspace():
        fin -= 1
    while fin > 0 and s[fin - 1] == "#":
        fin -= 1
    while fin > 0 and s[fin - 1].isspace():
        fin -= 1
    return s[:fin]


_VALLA = re.compile(r"^\s*(```|~~~)")
_ENCABEZADO = re.compile(r"^(#{1,6})\s+([\s\S]*)$")


def encabezados_de(cuerpo: str) -> list[tuple[int, str, int]]:
    """(nivel, título, línea) de los encabezados fuera de los bloques de código. Divide solo por «\\n», igual que el código de la app."""
    salida, en_codigo = [], False
    for i, linea in enumerate(cuerpo.split("\n")):
        if _VALLA.match(linea):
            en_codigo = not en_codigo
            continue
        if en_codigo:
            continue
        m = _ENCABEZADO.match(linea)
        if not m:
            continue
        titulo = _sin_cierre(m.group(2)).strip()
        if titulo:
            salida.append((len(m.group(1)), titulo, i))
    return salida


def seccion_de(cuerpo: str, consulta: str) -> tuple[str, int, str] | None:
    """La sección cuyo PRIMER encabezado contiene `consulta` (sin tildes, mayúsculas ni emoji), hasta el siguiente de igual o mayor jerarquía."""
    buscada = clave_texto(consulta)
    if not buscada:
        return None
    lineas = cuerpo.split("\n")
    hs = encabezados_de(cuerpo)
    idx = next((i for i, h in enumerate(hs) if buscada in clave_texto(h[1])), -1)
    if idx == -1:
        return None
    nivel, titulo, linea = hs[idx]
    siguiente = next((h for h in hs[idx + 1:] if h[0] <= nivel), None)
    fin = siguiente[2] if siguiente else len(lineas)
    return titulo, nivel, "\n".join(lineas[linea:fin]).strip()


_FRONTMATTER = re.compile(r"^---\r?\n([\s\S]*?)\r?\n---[ \t]*(?:\r?\n|$)")


def cuerpo_sin_frontmatter(md: str) -> str:
    t = md[1:] if md[:1] == "\ufeff" else md
    m = _FRONTMATTER.match(t)
    return t[m.end():] if m else t


# Lo que el Cerebro de Croman Ads puede leer (src/lib/vault/indice.ts, rama de producción al 10-nov-2026). La nota de cambios NO está en
# ninguna de las dos listas; una prueba lo comprueba con la misma normalización (`clave_texto`).
CARPETAS_LEGIBLES = ["Buyer Personas", "Marcas", "Campañas", "Competencia", "Cuentas Meta", "Informes Semanales", "Investigación"]
NOTAS_LEGIBLES_EXTRA = [
    "Sistema/📋 Reglas de pauta (plataforma).md",
    "Sistema/💰 Ventas que vinieron de Meta.md",
    "Sistema/🎬 Materiales Meta — todas las marcas.md",
    "Sistema/🧠 Memoria de Audiencia.md",
    "Sistema/👥 Centro de compra — todas las marcas.md",
    "Sistema/📘 Manual Buyer Persona.md",
    "Sistema/🔄 Novedades Meta Ads.md",
]


def es_legible_para_el_cerebro(ruta: str, carpetas=CARPETAS_LEGIBLES, extra=NOTAS_LEGIBLES_EXTRA) -> bool:
    """Réplica de `esLegible` de indice.ts: carpeta legible (no en la raíz) o nota suelta de la lista, comparadas con `clave_texto`."""
    partes = ruta.split("/")
    return (len(partes) > 1 and clave_texto(partes[0]) in {clave_texto(c) for c in carpetas}) or clave_texto(ruta) in {clave_texto(n) for n in extra}


# --------------------------------------------------------------------------------------------------------------------
# La nota de cambios
# --------------------------------------------------------------------------------------------------------------------

def _romper(t: str, patron: str, reemplazo: str) -> str:
    while patron in t:
        t = t.replace(patron, reemplazo)
    return t


def cita(linea: str) -> str:
    """Una línea bajada de internet convertida en UNA línea de cita inofensiva: no puede empezar un encabezado, abrir un bloque de código,
    un enlace, una incrustación, un callout, una etiqueta, un comentario ni una etiqueta HTML, ni contener un salto de línea."""
    t = limpiar_linea(linea)
    if len(t) > MAX_LINEA_CITA:
        t = t[: MAX_LINEA_CITA - 1] + "…"
    t = t.replace("<", "&lt;").replace(">", "&gt;")
    for patron, reemplazo in (("[[", "[ ["), ("]]", "] ]"), ("](", "] ("), ("```", "'''"), ("~~~", "- - -"), ("%%", "% %"), ("$$", "$ $")):
        t = _romper(t, patron, reemplazo)
    t = re.sub(r"^\[!", "[ !", t)                                  # un «[!tipo]» al principio de la cita se dibujaría como callout de Obsidian
    t = re.sub(r"(^|\s)#(?=[^\s#])", r"\1\\#", t)                   # «#palabra» entraría al panel de etiquetas: «\#palabra» se ve igual y no etiqueta
    return "> " + t


@dataclass
class Cambio:
    fuente: Fuente
    nuevas: list[str]


def bloque_de_fuente(c: Cambio) -> list[str]:
    elegidas, caracteres = [], 0
    for l in c.nuevas:
        q = cita(l)
        if len(elegidas) >= MAX_LINEAS_POR_FUENTE or caracteres + len(q) > MAX_CARACTERES_POR_FUENTE:
            break
        elegidas.append(q)
        caracteres += len(q)
    resto = len(c.nuevas) - len(elegidas)
    salida = [f"### {c.fuente.nombre}", c.fuente.url, "", *elegidas]
    if resto > 0:
        salida += ["", f"… y {resto} línea(s) nueva(s) más en la página."]
    return salida


def entrada_de(hoy: date, cambios: list[Cambio]) -> str:
    n = len(cambios)
    partes = [f"<!-- nm:entrada {hoy.isoformat()} -->", f"## {hoy.isoformat()} · cambios en {n} fuente(s)", "", SELLO, ""]
    for c in cambios:
        partes += bloque_de_fuente(c) + [""]
    return "\n".join(partes).rstrip() + "\n"


def encabezado_de_nota(actualizado: date) -> str:
    return "\n".join([
        "---",
        "tags: [meta-ads, novedades, sin-verificar, automatico]",
        f"actualizado: {actualizado.isoformat()}",
        "---",
        "",
        "# 🔄 Novedades Meta Ads — Cambios detectados",
        "",
        f"> [!danger] {AVISO_FIJO}",
        "> Vive en Seguridad/ a propósito: esa carpeta no la indexa el buscador por significado de Hermes ni la lee la app de pautas (en Sistema/ sí pasaría).",
        "> Lo arma solo un cron semanal (lunes 06:00, sin IA): compara páginas oficiales de Meta con las de la semana anterior y copia acá las líneas nuevas, tal cual y como cita.",
        "> Para que algo llegue a la nota principal («🔄 Novedades Meta Ads») lo revisa y lo pasa Croman, o Claude en una sesión con su OK. Se puede borrar lo ya revisado; el cron solo agrega arriba y borra a las 6 semanas.",
        "",
        MARCADOR_ENTRADAS,
        "",
    ])


def _entradas_existentes(texto: str) -> list[tuple[date, str]]:
    """Las entradas ya escritas (fecha, bloque), a partir de los marcadores. Lo que haya antes del primero no se conserva."""
    if MARCADOR_ENTRADAS not in texto:
        return []
    resto = texto.split(MARCADOR_ENTRADAS, 1)[1]
    entradas: list[tuple[date, list[str]]] = []
    for linea in resto.split("\n"):
        m = MARCADOR_ENTRADA.match(linea)
        if m:
            try:
                entradas.append((date.fromisoformat(m.group(1)), [linea]))
            except ValueError:
                if entradas:
                    entradas[-1][1].append(linea)
        elif entradas:
            entradas[-1][1].append(linea)
    return [(f, "\n".join(ls).strip("\n") + "\n") for f, ls in entradas]


def componer_nota(existente: str | None, hoy: date, cambios: list[Cambio], podar: bool = True) -> str:
    """La nota completa: encabezado fijo + la entrada de hoy + las anteriores que tengan menos de 6 semanas (todas, si `podar` es False: con el
    reloj del sistema raro no se borra nada)."""
    vigentes = []
    for f, bloque in _entradas_existentes(existente or ""):
        if not podar or (hoy - f).days <= DIAS_ENTRADA_VIGENTE:
            vigentes.append((f, bloque))
    cuerpo = [entrada_de(hoy, cambios)] + [b for _, b in vigentes]
    ultima = max([hoy] + [f for f, _ in vigentes])
    return encabezado_de_nota(ultima) + "\n".join(cuerpo)


# --------------------------------------------------------------------------------------------------------------------
# Escritura atómica con respaldo
# --------------------------------------------------------------------------------------------------------------------

def escribir_atomico(destino: Path, contenido: str, estado_dir: Path, respaldar: bool = True) -> None:
    """Escribe a un temporal y renombra. Si el destino existe, antes guarda su versión anterior en respaldo/ (rotación de 8)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    if respaldar and destino.exists():
        rd = estado_dir / "respaldo"
        rd.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        copia = rd / f"cambios-{stamp}.md"
        n = 1
        while copia.exists():
            copia = rd / f"cambios-{stamp}-{n}.md"
            n += 1
        shutil.copy2(destino, copia)
        for vieja in sorted(rd.glob("cambios-*.md"))[:-RESPALDOS_A_GUARDAR]:
            vieja.unlink()
    tmp_dir = estado_dir / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=tmp_dir, prefix="nm-", suffix=".tmp")
    vecino: Path | None = None
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenido)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp crea el archivo en 0600; una nota del vault va como las demás (la lee Obsidian y la publica git).
        modo = (destino.stat().st_mode & 0o777) if destino.exists() else 0o644
        os.chmod(tmp, modo)
        try:
            os.replace(tmp, destino)
        except OSError:  # otro disco: se deja el temporal junto al destino y se renombra ahí (y se limpia pase lo que pase)
            vecino = destino.with_name(f".nm-{os.getpid()}.tmp")
            shutil.copyfile(tmp, vecino)
            os.chmod(vecino, modo)
            os.replace(vecino, destino)
            vecino = None
    finally:
        for resto in (tmp, vecino):
            if resto is not None and os.path.lexists(resto):
                with contextlib.suppress(OSError):
                    os.unlink(resto)


def escribir_entrada_seca(estado_dir: Path, contenido: str) -> Path:
    """Lo que escribiría una corrida --seco, para mirarlo a mano. Va a estado/seco/ y no por stdout: son citas bajadas de internet."""
    d = estado_dir / "seco"
    d.mkdir(parents=True, exist_ok=True)
    destino = d / f"entrada-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.md"
    destino.write_text(contenido, encoding="utf-8")
    for vieja in sorted(d.glob("entrada-*.md"))[:-RESPALDOS_A_GUARDAR]:
        vieja.unlink()
    return destino


def escribir_json(destino: Path, datos) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=".json-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, destino)


def leer_json(ruta: Path, defecto):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return defecto
    except (ValueError, OSError) as e:
        raise ErrorFatal(f"estado ilegible ({ruta}): {type(e).__name__}") from None


def leer_objeto(ruta: Path) -> dict:
    """Un JSON de estado que tiene que ser un objeto; otra cosa (una lista, null, un número) es un estado ilegible."""
    datos = leer_json(ruta, {})
    if not isinstance(datos, dict):
        raise ErrorFatal(f"estado ilegible ({ruta}): no es un objeto")
    return datos


def leer_snapshot(ruta: Path) -> list[str] | None:
    """Las líneas de la foto anterior, o None si no está, no se puede leer o está vacía: en ese caso la fuente se toma como base nueva y la
    foto se reescribe sola (si no, el script fallaría todas las semanas por un archivo roto)."""
    try:
        lineas = [l for l in ruta.read_text(encoding="utf-8").split("\n") if l]
    except (OSError, ValueError):
        return None
    return lineas or None


# --------------------------------------------------------------------------------------------------------------------
# Vigía de fechas (lee la nota principal; nunca la escribe)
# --------------------------------------------------------------------------------------------------------------------

_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
_RESUELTA = re.compile(r"\b(vencid[oa]s?|resuelt[oa]s?|hech[oa]s?|cerrad[oa]s?|completad[oa]s?)\b|✅|~~", re.I)


def _lineas_de_fechas(texto: str) -> list[str]:
    cuerpo = cuerpo_sin_frontmatter(texto)
    candidatas: list[str] = []
    sec = seccion_de(cuerpo, "fechas que vienen")
    if sec:
        candidatas += [l for l in sec[2].split("\n")[1:] if l.strip()]
    for l in cuerpo.split("\n"):
        if l.lstrip().startswith("|"):
            primera = l.strip().strip("|").split("|", 1)[0]
            if clave_texto(primera).startswith("versiones"):
                candidatas.append(l)
    return candidatas


def _trozos(linea: str) -> list[str]:
    """La línea partida en afirmaciones (celdas de tabla, «;», «. » antes de otra fecha), y cada una con más de una fecha, cortada en cada fecha."""
    celdas = linea.strip().strip("|").split("|") if linea.lstrip().startswith("|") else [re.sub(r"^\s*[-*]\s+", "", linea)]
    trozos: list[str] = []
    for celda in celdas:
        for parte in re.split(r";|(?<=[.])\s+(?=\d{4}-\d{2}-\d{2})", celda):
            fechas = list(_ISO.finditer(parte))
            cortes = [0]
            for previa, actual in zip(fechas, fechas[1:]):       # entre dos fechas se corta en la coma que las separa, o en la segunda fecha
                coma = parte.rfind(",", previa.end(), actual.start())
                cortes.append(coma + 1 if coma != -1 else actual.start())
            cortes.append(len(parte))
            trozos += [parte[a:b].strip() for a, b in zip(cortes, cortes[1:])]
    return [t for t in trozos if t]


def fechas_proximas(texto_nota: str, hoy: date) -> list[tuple[date, str]]:
    """(fecha, texto literal de su afirmación) de las fechas de «Fechas que vienen» y de la fila de versiones que caen en los próximos 30
    días o pasaron hace menos de 14, sin figurar como resueltas. Una vez por fecha: gana la primera línea que la trae."""
    vistas: dict[date, str] = {}
    for linea in _lineas_de_fechas(texto_nota):
        for trozo in _trozos(linea):
            if _RESUELTA.search(trozo):
                continue
            for m in _ISO.finditer(trozo):
                try:
                    f = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                except ValueError:
                    continue
                delta = (f - hoy).days
                if -(DIAS_ATRAS - 1) <= delta <= DIAS_ADELANTE and f not in vistas:
                    vistas[f] = limpiar_linea(trozo)
    return sorted(vistas.items())


# --------------------------------------------------------------------------------------------------------------------
# Una corrida
# --------------------------------------------------------------------------------------------------------------------

@dataclass
class Resultado:
    codigo: int = 0
    aviso: str = ""
    errores: list[str] = field(default_factory=list)
    detalle: list[str] = field(default_factory=list)      # para --seco
    cambios: list[Cambio] = field(default_factory=list)
    problemas: list[tuple[Fuente, str]] = field(default_factory=list)
    fechas: list[tuple[date, str]] = field(default_factory=list)
    entrada: str = ""
    reloj: str = ""


def _corto(t: str, n: int = 110) -> str:
    t = limpiar_linea(t)
    return t if len(t) <= n else t[: n - 1] + "…"


def _sin_fecha(t: str) -> str:
    """El texto de una fecha sin la fecha que lo abre («2026-11-10: v24.0 deja…» -> «v24.0 deja…»)."""
    return re.sub(r"^\d{4}-\d{2}-\d{2}\s*[:\-–]?\s*", "", t)


def _cuando(f: date, hoy: date) -> str:
    d = (f - hoy).days
    return "hoy" if d == 0 else f"en {d} día(s)" if d > 0 else f"pasó hace {-d} día(s)"


def armar_aviso(cambios: list[Cambio], problemas: list[tuple[Fuente, str]], fechas: list[tuple[date, str]], hoy: date, reloj: str = "") -> str:
    if not (cambios or problemas or fechas or reloj):
        return ""
    cabeza = []
    if cambios:
        cabeza.append(f"cambios sin revisar en {len(cambios)} fuente(s)")
    if fechas:
        cabeza.append(f"{len(fechas)} fecha(s) que vencen pronto")
    if not cabeza and problemas:
        cabeza.append(f"{len(problemas)} fuente(s) con problema")
    if not cabeza:
        cabeza.append("reloj raro")
    lineas = ["🔄 Novedades de Meta: " + " y ".join(cabeza) + "."]
    if cambios:
        lineas.append("- Cambios: " + "; ".join(c.fuente.nombre for c in cambios))
    if fechas:
        lineas.append("- Fechas: " + "; ".join(f"{f.isoformat()} ({_cuando(f, hoy)}) {_corto(_sin_fecha(t))}".rstrip() for f, t in fechas))
    if problemas:
        visibles = "; ".join(f"{f.nombre} ({m})" for f, m in problemas[:MAX_PROBLEMAS_EN_AVISO])
        mas = f" y {len(problemas) - MAX_PROBLEMAS_EN_AVISO} más" if len(problemas) > MAX_PROBLEMAS_EN_AVISO else ""
        lineas.append(f"- Fuentes con problema ({len(problemas)}): {visibles}{mas}")
    if reloj:
        lineas.append(f"- Reloj raro: {reloj}; esta vez no se borró ninguna entrada vieja de la nota de cambios.")
    if cambios:
        lineas.append(f"Abrí `{RUTA_NOTA_CAMBIOS}` y pedile a Claude que lo revise.")
    if fechas:
        lineas.append("Las fechas salen de «Fechas que vienen» de `Sistema/🔄 Novedades Meta Ads`.")
    return "\n".join(lineas)


def correr(vault: Path, estado_dir: Path, hoy: date, fetch, seco: bool = False, pausa: float = 0.0, solo: str | None = None) -> Resultado:
    res = Resultado()
    if not vault.is_dir():
        raise ErrorFatal("no encuentro el vault (la carpeta «Buyer Persona»)")
    nota_principal = vault / "Sistema" / NOTA_PRINCIPAL      # solo se lee
    nota_cambios = vault / "Seguridad" / NOTA_CAMBIOS       # lo único que se escribe en el vault

    estado = leer_objeto(estado_dir / "estado.json")
    fuentes_previas = estado.get("fuentes", {})
    if not isinstance(fuentes_previas, dict):
        raise ErrorFatal(f"estado ilegible ({estado_dir / 'estado.json'}): «fuentes» no es un objeto")
    previas: dict = {k: v for k, v in fuentes_previas.items() if isinstance(k, str) and isinstance(v, dict)}   # una entrada rota se toma como base nueva
    avisadas = {k: v for k, v in leer_objeto(estado_dir / "fechas-avisadas.json").items() if isinstance(k, str) and isinstance(v, str)}
    snaps = estado_dir / "snapshots"
    ultima = _ultima_corrida(estado_dir)
    reloj_raro = ultima is not None and (hoy < ultima or (hoy - ultima).days > DIAS_MAX_ENTRE_CORRIDAS)
    if reloj_raro:
        res.reloj = f"la fecha del sistema ({hoy.isoformat()}) no encaja con la última corrida ({ultima.isoformat()})"

    # ---- 1. leer las fuentes --------------------------------------------------------------------------------------
    lecturas: dict[str, tuple[Fuente, list[str] | None, str | None]] = {}

    def leer(f: Fuente) -> None:
        if solo and solo.lower() not in f.id.lower() and solo.lower() not in f.nombre.lower():
            return
        if lecturas and pausa:
            time.sleep(pausa)
        try:
            lecturas[f.id] = (f, normalizar(con_reintento(fetch, f.url), f.formato), None)
        except FuenteError as e:
            lecturas[f.id] = (f, None, str(e))
        except Exception as e:  # noqa: BLE001  una fuente que explota por algo imprevisto no tira las demás
            lecturas[f.id] = (f, None, f"error inesperado ({type(e).__name__})")

    for f in fuentes_fijas(hoy):
        leer(f)
    # Las páginas de cambios de cada versión vigente salen de la tabla de versiones (si esa falló, de las que ya se conocían).
    tabla = lecturas.get("mapi-versiones")
    if tabla and tabla[1] is not None:
        extras = fuentes_de_versiones(versiones_vigentes(tabla[1], hoy))
    else:
        extras = fuentes_de_versiones([("v" + k.removeprefix("mapi-version-")) for k in previas if k.startswith("mapi-version-")])
    for f in extras:
        leer(f)

    if lecturas and all(l is None for _, l, _ in lecturas.values()):
        raise ErrorFatal("ninguna fuente respondió (¿sin red o Meta bloqueó la lectura?)")

    # ---- 2. comparar con la semana anterior -------------------------------------------------------------------------
    nuevos_estados: dict[str, dict] = {}
    snapshots_a_guardar: dict[str, list[str]] = {}
    for fid, (f, lineas, error) in lecturas.items():
        prev = dict(previas.get(fid, {}))
        snap_prev = snaps / f"{fid}.txt"
        if error is not None:
            if f.opcional and error.startswith("HTTP 404") and not prev:
                res.detalle.append(f"  {f.id}: no existe todavía (opcional), se ignora")
                continue
            nuevo = {**prev, "error": error}
            if _toca_avisar_problema(prev, hoy):
                res.problemas.append((f, error))
                nuevo["problema_avisado"] = hoy.isoformat()
            nuevos_estados[fid] = nuevo
            res.detalle.append(f"  {f.id}: ERROR {error}")
            continue
        h = hash_de(lineas)
        viejo = leer_snapshot(snap_prev) if prev.get("hash") else None
        base = {"hash": h, "lineas": len(lineas), "desde": prev.get("desde", hoy.isoformat()), "error": None, "problema_avisado": None}
        if viejo is None:
            nuevos_estados[fid] = {**base, "desde": hoy.isoformat()}
            snapshots_a_guardar[fid] = lineas
            res.detalle.append(f"  {f.id}: base guardada ({len(lineas)} líneas), sin avisar")
        elif prev.get("hash") == h:
            if prev.get("error") or prev.get("problema_avisado"):
                nuevos_estados[fid] = base
            res.detalle.append(f"  {f.id}: sin cambios")
        else:
            nuevas = lineas_nuevas(viejo, lineas)
            if not nuevas:
                nuevos_estados[fid] = {**base, "desde": hoy.isoformat()}
                snapshots_a_guardar[fid] = lineas
                res.detalle.append(f"  {f.id}: cambió pero sin líneas nuevas (solo se quitó texto): se actualiza la base en silencio")
            elif len(viejo) >= LINEAS_MINIMAS_PARA_RADICAL and len(nuevas) / len(lineas) > FRACCION_CAMBIO_RADICAL:
                motivo = f"cambió de forma ({len(nuevas)} de {len(lineas)} líneas nuevas)"
                nuevo = {**base, "desde": hoy.isoformat()}
                if _toca_avisar_problema(prev, hoy):
                    res.problemas.append((f, motivo))
                    nuevo["problema_avisado"] = hoy.isoformat()
                nuevos_estados[fid] = nuevo
                snapshots_a_guardar[fid] = lineas
                res.detalle.append(f"  {f.id}: {motivo}; no se trata como novedad, se toma como base nueva")
            else:
                nuevos_estados[fid] = {**base, "desde": hoy.isoformat()}
                snapshots_a_guardar[fid] = lineas
                res.cambios.append(Cambio(f, nuevas))
                res.detalle.append(f"  {f.id}: {len(nuevas)} línea(s) nueva(s)")

    # ---- 3. fechas (solo lectura de la nota principal) ---------------------------------------------------------------
    try:
        with open(nota_principal, "r", encoding="utf-8", errors="replace") as fh:
            texto_principal = fh.read()
    except OSError as e:
        res.errores.append(f"no pude leer la nota principal ({nota_principal.name}): {type(e).__name__}")
        texto_principal = ""
    res.fechas = [(f, t) for f, t in fechas_proximas(texto_principal, hoy) if f.isoformat() not in avisadas]

    # ---- 4. escribir (la nota primero: si falla, no se guarda nada y la semana que viene se vuelve a detectar) ---------------
    if res.cambios:
        existente = None
        if nota_cambios.exists():
            existente = nota_cambios.read_text(encoding="utf-8")
        res.entrada = entrada_de(hoy, res.cambios)
        nota_nueva = componer_nota(existente, hoy, res.cambios, podar=not reloj_raro)
        if not seco:
            if existente is not None and MARCADOR_ENTRADAS not in existente:
                res.detalle.append("  la nota de cambios no tenía su marcador: se la rehízo y la anterior quedó en respaldo/")
            escribir_atomico(nota_cambios, nota_nueva, estado_dir)

    if not seco:
        for fid, lineas in snapshots_a_guardar.items():
            snaps.mkdir(parents=True, exist_ok=True)
            destino = snaps / f"{fid}.txt"
            fd, tmp = tempfile.mkstemp(dir=snaps, prefix=f".{fid}-", suffix=".tmp")      # nombre único: dos corridas a la vez no se pisan
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(lineas) + "\n")
                os.replace(tmp, destino)
            finally:
                with contextlib.suppress(OSError):
                    os.unlink(tmp)
        if nuevos_estados:
            previas.update(nuevos_estados)
            escribir_json(estado_dir / "estado.json", {"fuentes": previas})
        if res.fechas:
            for f, _ in res.fechas:
                avisadas[f.isoformat()] = hoy.isoformat()
            limite = (hoy - timedelta(days=120)).isoformat()
            escribir_json(estado_dir / "fechas-avisadas.json", {k: v for k, v in avisadas.items() if k >= limite})
        escribir_json(estado_dir / "ultima-corrida.json", {
            "fecha": datetime.now().isoformat(timespec="seconds"), "hoy": hoy.isoformat(),
            "fuentes_leidas": sum(1 for _, l, _ in lecturas.values() if l is not None),
            "fuentes_con_error": sum(1 for _, l, _ in lecturas.values() if l is None),
            "con_cambios": [c.fuente.id for c in res.cambios]})

    res.aviso = armar_aviso(res.cambios, res.problemas, res.fechas, hoy, res.reloj)
    if res.errores:
        res.codigo = 1
    return res


def _toca_avisar_problema(prev: dict, hoy: date) -> bool:
    ult = prev.get("problema_avisado")
    if not ult:
        return True
    try:
        return (hoy - date.fromisoformat(ult)).days >= DIAS_ENTRE_AVISOS_DE_PROBLEMA
    except (ValueError, TypeError):
        return True


def _ultima_corrida(estado_dir: Path) -> date | None:
    try:
        return date.fromisoformat(json.loads((estado_dir / "ultima-corrida.json").read_text(encoding="utf-8"))["hoy"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


# --------------------------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def lock_de_corrida(estado_dir: Path):
    """Una sola corrida a la vez: flock sobre estado/.lock. Entrega True si lo consiguió y False si otra corrida lo tiene."""
    estado_dir.mkdir(parents=True, exist_ok=True)
    with open(estado_dir / ".lock", "a+") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        yield True        # al cerrar el archivo se libera el lock


def main(argv: list[str] | None = None, fetch=None) -> int:
    ap = argparse.ArgumentParser(description="Vigía semanal de novedades de Meta Ads (sin IA).")
    ap.add_argument("--seco", action="store_true", help="no escribe en el vault ni avisa: imprime contadores y nombres de fuentes")
    ap.add_argument("--hoy", help="fecha simulada AAAA-MM-DD")
    ap.add_argument("--estado", default=None, help="carpeta de estado (por defecto $NOVEDADES_META_ESTADO o ~/.hermes/state/novedades-meta)")
    ap.add_argument("--vault", default=str(VAULT_POR_DEFECTO), help="la carpeta «Buyer Persona» del vault")
    ap.add_argument("--solo")
    args = ap.parse_args(argv)
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    try:
        hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    except ValueError:
        print("ERROR: --hoy debe ser AAAA-MM-DD", file=sys.stderr)
        return 1
    estado_dir = Path(args.estado) if args.estado else estado_por_defecto()
    try:
        if args.seco:
            return _correr_e_imprimir(args, hoy, estado_dir, fetch)
        with lock_de_corrida(estado_dir) as libre:
            if not libre:
                return 0          # hay otra corrida en curso: en silencio
            return _correr_e_imprimir(args, hoy, estado_dir, fetch)
    except ErrorFatal as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001  nada se traga en silencio, pero tampoco se repite su mensaje: puede traer texto de internet
        print(f"ERROR: {type(e).__name__}", file=sys.stderr)
        return 1


def _correr_e_imprimir(args, hoy: date, estado_dir: Path, fetch) -> int:
    res = correr(Path(args.vault), estado_dir, hoy, fetch or descargar, seco=args.seco, pausa=PAUSA_ENTRE_FUENTES_S if fetch is None else 0.0, solo=args.solo)
    for e in res.errores:
        print(f"ERROR: {e}", file=sys.stderr)
    if args.seco:
        print(f"[SECO] hoy={hoy.isoformat()} · no se escribió nada en el vault ni se avisó")
        print("\n".join(res.detalle))
        if res.entrada:
            archivo = escribir_entrada_seca(estado_dir, res.entrada)
            citadas = sum(len(c.nuevas) for c in res.cambios)
            print(f"[SECO] la entrada que se agregaría a la nota de cambios ({len(res.cambios)} fuente(s), {citadas} línea(s) nueva(s)) quedó en {archivo}")
        for f, m in res.problemas:
            print(f"[SECO] fuente con problema: {f.nombre} ({m})")
        print("[SECO] aviso que saldría:\n" + (res.aviso or "(ninguno: silencio)"))
        return res.codigo
    if res.aviso:
        print(res.aviso)
    return res.codigo


if __name__ == "__main__":
    raise SystemExit(main())
