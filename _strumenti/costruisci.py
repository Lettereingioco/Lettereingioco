#!/usr/bin/env python3
"""Genera le pagine del sito Lettere in gioco a partire da giochi.json.

Uso:  python3 _strumenti/costruisci.py
Per aggiungere un gioco: una voce in giochi.json, il file HTML in giochi/<slug>/gioco.html
e "stato": "pronto". Poi si rilancia lo script.
"""
import json
from html import escape
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
GIOCHI = json.loads((RADICE / "_strumenti" / "giochi.json").read_text(encoding="utf-8"))
SCHEDE = json.loads((RADICE / "_strumenti" / "schede.json").read_text(encoding="utf-8"))
SOGLIE = [("sotto 30", "non ancora raggiunto"), ("da 30", "base (voto 6)"), ("da 40", "intermedio"), ("50", "avanzato")]
ANNO = 2026
DISCIPLINE = ["Storia", "Italiano", "Geografia"]
SOGLIA_RICERCA = 0  # la barra di ricerca compare quando i giochi pubblicati sono almeno tanti (0 = sempre)
EMAIL_CONTATTO = "info@lettereingioco.it"
# Contatori pubblici delle visite (GoatCounter): da accendere l'11 gennaio 2027.
# Richiede in GoatCounter > Settings l'opzione "Allow adding visitor counts on your website".
MOSTRA_VISITE = False
NEWSLETTER = "https://lettereingioco.substack.com/subscribe"
LICENZA_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.it"

import hashlib as _h
VERSIONE_CSS = _h.md5(open(Path(__file__).resolve().parent.parent / "assets" / "stile.css", "rb").read()).hexdigest()[:8]

ICONE = {
    "Storia": '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="2" width="16" height="2.6" rx="1" fill="currentColor"/><rect x="4" y="19.4" width="16" height="2.6" rx="1" fill="currentColor"/><path d="M6.6 4.6c0 4.6 4.2 5.6 4.2 7.4s-4.2 2.8-4.2 7.4M17.4 4.6c0 4.6-4.2 5.6-4.2 7.4s4.2 2.8 4.2 7.4" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M8.6 7.4h6.8L12 10.8zM8 19.4c.6-2.6 2.2-3.9 4-4.3 1.8.4 3.4 1.7 4 4.3z" fill="currentColor"/><path d="M12 10.8v4.3" stroke="currentColor" stroke-width=".8" stroke-dasharray="1 1"/></svg>',
    "Italiano": '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 2.5C14.5 3 9.6 7.4 7.6 14.2l2.2 2.2C16.6 14.4 21 9.5 21 2.5z" fill="currentColor"/><path d="M21 2.5L4 19.5" stroke="#fff" stroke-width="1"/><path d="M8.7 15.3L3.6 20.4M3.6 20.4l-.9 1.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M13.5 8l2.3.4M11.5 10.6l2.4.3M16 5.6l2 .4" stroke="#fff" stroke-width=".9" stroke-linecap="round"/></svg>',
    "Geografia": '<svg class="icona" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M15.5 8.5l-2 5-5 2 2-5z" fill="currentColor"/></svg>',
}
# Tipi di gioco: quando ne esce uno nuovo, si aggiunge qui e si indica "tipo" in giochi.json. La legenda si aggiorna da sola.
TIPI = {
    "strategia": ("Strategia", "si raccolgono indizi e si prendono decisioni",
                  '<svg class="tipo" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 21h10l-1-3H8l-1 3zM8.5 18l1-7h5l1 7M8 11h8l1-4h-2.2V5h-1.6v2h-2.4V5H9.2v2H7l1 4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>'),
    "dialogo": ("Dialogo con un autore", "si fanno domande a uno scrittore del passato",
                '<svg class="tipo" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v10H10l-4 4v-4H4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M8 9h8M8 12h5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>'),
    "indagine": ("Indagine a enigmi", "si risolvono enigmi per chiudere un caso",
                 '<svg class="tipo" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M14.5 14.5L20 20" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'),
    "escape": ("Escape room", "si aprono lucchetti risolvendo rompicapi",
               '<svg class="tipo" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 14.5v2.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'),
    "viaggio": ("Viaggio di esplorazione", "si visitano luoghi reali, anche con Google Earth",
                '<svg class="tipo" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M9 4v14M15 6v14" stroke="currentColor" stroke-width="1.5"/></svg>'),
}


def icona_tipo(g):
    t = TIPI.get(g.get("tipo", ""))
    return t[2] if t else ""


PEDINA = ('<svg class="pedina" viewBox="0 0 30 40" aria-hidden="true"><ellipse cx="15" cy="37" rx="12" ry="3" fill="#000" opacity=".18"/>'
          '<path d="M15 3a6 6 0 0 1 3.6 10.8c2.6 1.6 3.4 4 3.4 6.2h-2.4l3.4 13H7l3.4-13H8c0-2.2.8-4.6 3.4-6.2A6 6 0 0 1 15 3z" fill="#c2372e" stroke="#7c1f19" stroke-width="1.2"/>'
          '<ellipse cx="12.8" cy="8" rx="1.8" ry="2.4" fill="#fff" opacity=".45"/></svg>')
PUNTI_DADO = {1: [(20,20)], 2: [(12,12),(28,28)], 3: [(12,12),(20,20),(28,28)], 4: [(12,12),(28,12),(12,28),(28,28)],
              5: [(12,12),(28,12),(20,20),(12,28),(28,28)], 6: [(12,11),(28,11),(12,20),(28,20),(12,29),(28,29)]}
def dado(n):
    return ('<svg class="dado" viewBox="0 0 40 40" aria-hidden="true"><rect x="3" y="3" width="34" height="34" rx="7" fill="#fff" stroke="#1e4636" stroke-width="2.5"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="3.3" fill="#1e4636"/>' for x, y in PUNTI_DADO[n]) + '</svg>')
DADO = ('<button type="button" class="lancia" id="lancia"><span class="lancia-testo">Lancia i dadi ed esplora un gioco</span>'
        '<span class="lancia-dadi">' + dado(5) + dado(2) + '</span></button>')
OCA = ('<svg class="oca" viewBox="0 0 40 32" aria-hidden="true"><path fill="currentColor" '
       'd="M3 22c0-4 4-7 10-7h9c3 0 5-2 5-5V7c0-3 2-5 5-5 2 0 4 1 4 3l3 1-3 2v5c0 9-5 15-14 15H9c-3 0-6-2-6-6z"/></svg>')
MARCHIO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="4" y="4" width="26" height="26" rx="5" fill="#1e4636"/>'
           '<rect x="1.5" y="1.5" width="26" height="26" rx="5" fill="#8cc084" stroke="#1e4636" stroke-width="2.5"/>'
           '<text x="14.5" y="22.5" text-anchor="middle" font-family="Young Serif, Georgia, serif" font-size="19" fill="#1e4636">L</text></svg>')


def pronto(g):
    return g.get("stato") == "pronto"


VISITE_PIEDE = ('<p class="visite" data-visite="TOTAL" hidden>Visite al sito: <span></span></p>' if MOSTRA_VISITE else "")
VISITE_SCRIPT = ("""<script>
document.querySelectorAll("[data-visite]").forEach(function(el){
  fetch("https://lettereingioco.goatcounter.com/counter/"+encodeURIComponent(el.dataset.visite)+".json")
    .then(function(r){return r.ok?r.json():null})
    .then(function(d){if(!d||!d.count)return;var n=String(d.count).trim();
      var s=el.querySelector("span");
      if(el.dataset.una&&n==="1"){el.textContent=el.dataset.una}else{s.textContent=n}
      el.hidden=false})
    .catch(function(){});
});
</script>""" if MOSTRA_VISITE else "")

def visite_gioco(g):
    if not MOSTRA_VISITE:
        return ""
    return (f'<p class="visite" data-visite="/giochi/{g["slug"]}/" data-una="Pagina visitata una volta" hidden>'
            'Pagina visitata <span></span> volte</p>')

def pagina(titolo, descrizione, corpo, livello=0, attivo=""):
    r = "../" * livello
    def voce(href, nome, chiave):
        cur = ' aria-current="page"' if chiave == attivo else ""
        return f'<li><a href="{r}{href}"{cur}>{nome}</a></li>'
    titolo_completo = "Lettere in gioco" if not titolo else f"{titolo} | Lettere in gioco"
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titolo_completo)}</title>
<meta name="description" content="{escape(descrizione)}">
<meta name="author" content="Giorgio Guerra">
<link rel="icon" href="{r}assets/icona.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/young-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/stile.css?v={VERSIONE_CSS}">
<script>window.goatcounter={{path:function(p){{return location.pathname.replace(/index[.]html$/,"")}}}}</script>
<script data-goatcounter="https://lettereingioco.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body>
<a class="salta" href="#principale">Vai al contenuto</a>
<header class="testata">
  <div class="contenitore">
    <a class="marchio" href="{r}index.html">{MARCHIO}Lettere in gioco</a>
    <nav aria-label="Menu principale"><ul class="menu">
      {voce("index.html#giochi", "Giochi", "giochi")}
      {voce("index.html#in-classe", "In classe", "")}
      {voce("chi-sono/index.html", "Chi sono", "chi-sono")}
    </ul></nav>
  </div>
</header>
<main id="principale">
{corpo}
</main>
<footer class="piede">
  <div class="contenitore">
    <p>© {ANNO} Giorgio Guerra. Giochi e testi con licenza <a href="{LICENZA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>: si possono usare e adattare citando l'autore, senza scopi commerciali.</p>
    <ul>
      <li><a href="{r}chi-sono/index.html">Chi sono</a></li>
      <li><a href="{r}privacy/index.html">Privacy</a></li>
      <li><a href="{NEWSLETTER}" target="_blank" rel="noopener">Newsletter</a></li>
      <li><a href="https://www.youtube.com/@lettereingioco" target="_blank" rel="noopener">YouTube</a></li>
      <li><a href="https://www.instagram.com/lettereingioco/" target="_blank" rel="noopener">Instagram</a></li>
      <li><a href="https://www.facebook.com/lettereingioco" target="_blank" rel="noopener">Facebook</a></li>
    </ul>
    {VISITE_PIEDE}
  </div>
</footer>
{VISITE_SCRIPT}
</body>
</html>
"""


def dati_gioco(g):
    parti = [f'<span class="disciplina">{escape(g["disciplina"])}</span>', f'classe {escape(g["classe"])}']
    if g.get("durata"):
        parti.append(escape(g["durata"].split(",")[0]))
    return ", ".join(parti)


def tabellone():
    caselle = []
    ultimo = min(len(GIOCHI), 14) - 1
    for i in range(15):
        n = i + 1
        riga, col = i // 5 + 1, (i % 5) + 1 if (i // 5) % 2 == 0 else 5 - (i % 5)
        pos = f'style="--r:{riga};--c:{col}"'
        if i < len(GIOCHI) and i < 14:
            g = GIOCHI[i]
            pedina = PEDINA if i == ultimo else ""
            caselle.append(f'<li class="casella gioco" data-disciplina="{escape(g["disciplina"])}" {pos}><span class="numero">{n}</span>'
                           f'<span class="simboli">{icona_tipo(g)}{ICONE.get(g["disciplina"], "")}</span><a href="giochi/{g["slug"]}/index.html">{escape(g["titolo"])}</a>{pedina}</li>')
        elif n == 15:
            caselle.append(f'<li class="casella arrivo" {pos}><span class="numero">{n}</span><span>Arrivo: altri giochi in viaggio</span></li>')
        else:
            caselle.append(f'<li class="casella libera" {pos} aria-hidden="true"><span class="numero">{n}</span></li>')
    return ('<figure class="tabellone"><div class="plancia">' + DADO + '<ol class="caselle" aria-label="I giochi pubblicati">'
            + "".join(caselle)
            + '</ol></div><figcaption id="lancia-esito" aria-live="polite">Ogni casella è un gioco. Ne arriva uno nuovo ogni due settimane.</figcaption>'
            + legenda()
            + '</figure>')


def legenda():
    usati = [k for k in TIPI if any(g.get("tipo") == k for g in GIOCHI)]
    disc = "".join(f'<li data-disciplina="{d}">{ICONE[d]}<span><b>{d}</b></span></li>'
                   for d in ["Storia", "Italiano", "Geografia"])
    tipi = "".join(f'<li>{TIPI[k][2]}<span><b>{TIPI[k][0]}</b>: {TIPI[k][1]}</span></li>' for k in usati)
    return ('<div class="legenda"><p class="legenda-titolo">Disciplina</p><ul>' + disc + '</ul>'
            + '<p class="legenda-titolo">Tipo di gioco</p><ul class="legenda-tipi">' + tipi + '</ul>'
            + f'<ul class="legenda-pedina"><li>{PEDINA}<span><b>Pedina</b>: l\'ultimo gioco uscito</span></li></ul></div>')



def scheda_catalogo(g):
    stato = '' if pronto(g) else '<span class="stato">In arrivo</span>'
    testo = " ".join([g["titolo"], g["argomento"], g["sintesi"], g["disciplina"], "classe " + g["classe"],
                      TIPI.get(g.get("tipo", ""), ("",))[0], " ".join(g.get("attivita", []))])
    return f"""<li class="scheda" data-disciplina="{escape(g["disciplina"])}" data-testo="{escape(testo.lower())}">
  <span class="emblema">{ICONE.get(g["disciplina"], "")}</span>
  <h3><a href="giochi/{g["slug"]}/index.html">{escape(g["titolo"])}</a>{stato}</h3>
  <p class="dati">{dati_gioco(g)}. {escape(g["argomento"])}.</p>
  {f'<p class="tipo-gioco">{icona_tipo(g)}{escape(TIPI[g["tipo"]][0])}</p>' if g.get("tipo") in TIPI else ""}
  <p>{escape(g["sintesi"])}</p>
  <a class="pulsante secondario" href="giochi/{g["slug"]}/index.html">Apri la scheda del gioco</a>
</li>"""


def home():
    filtri = '<button type="button" class="filtro" aria-pressed="true" data-filtro="tutti">Tutti</button>' + "".join(
        f'<button type="button" class="filtro" aria-pressed="false" data-filtro="{d}">{d}</button>' for d in DISCIPLINE)
    ricerca = ('<div class="ricerca"><label for="cerca">Cerca un gioco</label>'
               '<input type="search" id="cerca" placeholder="Parola chiave: autore, epoca, luogo, tipo di gioco…" autocomplete="off"></div>'
               if len(GIOCHI) >= SOGLIA_RICERCA else "")
    corpo = f"""
<section class="apertura">
  <div class="contenitore">
    <div>
      <h1>Giochi per l'ora di Lettere, pronti da portare in classe</h1>
      <p class="sottotitolo">Avventure di storia, dialoghi con gli autori, indagini sui generi letterari. Sono gratuiti, si giocano nel browser oppure si scaricano per Google Classroom e funzionano anche senza connessione.</p>
      <div class="azioni">
        <a class="pulsante" href="#giochi">Sfoglia i giochi</a>
        <a class="pulsante secondario" href="#in-classe">Come si usano in classe</a>
      </div>
    </div>
    {tabellone()}
  </div>
</section>

<section class="sezione" id="giochi" aria-labelledby="titolo-giochi">
  <div class="contenitore">
    <div class="intro">
      <h2 id="titolo-giochi">I giochi</h2>
      <p>Ogni gioco ha una scheda didattica con classe, obiettivi, durata e modalità di valutazione.</p>
    </div>
    {ricerca}
    <fieldset class="filtri">
      <legend>Mostra i giochi di</legend>
      {filtri}
    </fieldset>
    <ul class="schede">
      {"".join(scheda_catalogo(g) for g in GIOCHI)}
    </ul>
    <p class="vuoto" id="nessun-gioco" hidden>Il primo gioco di questa disciplina è in preparazione.</p>
  </div>
</section>

<section class="sezione" id="in-classe" aria-labelledby="titolo-classe">
  <div class="contenitore">
    <div class="intro">
      <h2 id="titolo-classe">Come si usano in classe</h2>
      <p>Bastano la LIM o un computer o un tablet ogni due persone. Una partita dura in genere una lezione, e si può dividere in due.</p>
    </div>
    <ol class="passi">
      <li><h3>Scegli il gioco</h3><p>Leggi la scheda didattica e prova la prima scena da sola o da solo: bastano cinque minuti.</p></li>
      <li><h3>Organizza la classe</h3><p>Funziona bene a coppie, con due ruoli: chi legge e chi decide. In alternativa si gioca tutti insieme alla LIM.</p></li>
      <li><h3>Chiudi con il punteggio</h3><p>La schermata finale dà un punteggio su base 50 con tre livelli e indica gli argomenti da ripassare.</p></li>
    </ol>
  </div>
</section>

<section class="newsletter" aria-labelledby="titolo-newsletter">
  <div class="contenitore">
    <h2 id="titolo-newsletter">Un gioco nuovo ogni due settimane</h2>
    <p>Una domenica sì e una no, la newsletter ti porta il gioco nuovo, un'idea per usarlo in classe e il prompt con cui è nato. La prima uscita è il 17 gennaio 2027.</p>
    <a class="pulsante" href="{NEWSLETTER}" target="_blank" rel="noopener">Iscriviti alla newsletter</a>
  </div>
</section>

<script>
(function () {{
  var bottoni = document.querySelectorAll('.filtro');
  var schede = document.querySelectorAll('.scheda');
  var vuoto = document.getElementById('nessun-gioco');
  var cerca = document.getElementById('cerca');
  var filtro = 'tutti';
  function norma(t) {{ return (t || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, ''); }}
  function aggiorna() {{
    var parole = norma(cerca ? cerca.value : '').split(/\\s+/).filter(Boolean), visibili = 0;
    schede.forEach(function (s) {{
      var testo = norma(s.getAttribute('data-testo'));
      var mostra = (filtro === 'tutti' || s.getAttribute('data-disciplina') === filtro)
        && parole.every(function (p) {{ return testo.indexOf(p) !== -1; }});
      s.hidden = !mostra; if (mostra) visibili++;
    }});
    vuoto.textContent = parole.length ? 'Nessun gioco corrisponde alla ricerca: prova con un altro termine.' : 'Il primo gioco di questa disciplina è in preparazione.';
    vuoto.hidden = visibili > 0;
  }}
  bottoni.forEach(function (b) {{
    b.addEventListener('click', function () {{
      filtro = b.getAttribute('data-filtro');
      bottoni.forEach(function (x) {{ x.setAttribute('aria-pressed', String(x === b)); }});
      aggiorna();
    }});
  }});
  if (cerca) cerca.addEventListener('input', aggiorna);
}})();
</script>

<script>
(function () {{
  var bottone = document.getElementById('lancia');
  if (!bottone) return;
  var esito = document.getElementById('lancia-esito');
  var dadi = bottone.querySelectorAll('.dado');
  var caselle = Array.prototype.slice.call(document.querySelectorAll('.casella.gioco'));
  var pedina = document.querySelector('.caselle .pedina');
  var calmo = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var PUNTI = {{"1": [[20, 20]], "2": [[12, 12], [28, 28]], "3": [[12, 12], [20, 20], [28, 28]], "4": [[12, 12], [28, 12], [12, 28], [28, 28]], "5": [[12, 12], [28, 12], [20, 20], [12, 28], [28, 28]], "6": [[12, 11], [28, 11], [12, 20], [28, 20], [12, 29], [28, 29]]}};
  function faccia(d, n) {{
    d.querySelectorAll('circle').forEach(function (c) {{ c.remove(); }});
    PUNTI[n].forEach(function (p) {{
      var c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      c.setAttribute('cx', p[0]); c.setAttribute('cy', p[1]); c.setAttribute('r', '3.3'); c.setAttribute('fill', '#1e4636');
      d.appendChild(c);
    }});
  }}
  window.addEventListener('pageshow', function () {{ bottone.disabled = false; }});
  function caso() {{ return 1 + Math.floor(Math.random() * 6); }}
  bottone.addEventListener('click', function () {{
    if (bottone.disabled || !caselle.length) return;
    bottone.disabled = true;
    var a = caso(), b = caso(), somma = a + b;
    var partenza = Math.max(0, caselle.findIndex(function (c) {{ return c.contains(pedina); }}));
    var arrivo = (partenza + somma) % caselle.length;
    if (arrivo === partenza) arrivo = (arrivo + 1) % caselle.length;
    var link = caselle[arrivo].querySelector('a');
    function vai() {{
      esito.innerHTML = ''; var forte = document.createElement('strong'); esito.appendChild(forte); forte.textContent = 'È uscito ' + a + ' + ' + b + ' = ' + somma + ': si va a ' + link.textContent + '.';
      caselle[arrivo].classList.add('scelta');
      setTimeout(function () {{ window.location.href = link.getAttribute('href'); }}, calmo ? 600 : 1300);
    }}
    if (calmo) {{ faccia(dadi[0], a); faccia(dadi[1], b); if (pedina) caselle[arrivo].appendChild(pedina); vai(); return; }}
    bottone.classList.add('rotola');
    var giri = 0, t = setInterval(function () {{
      faccia(dadi[0], caso()); faccia(dadi[1], caso());
      if (++giri >= 9) {{
        clearInterval(t); faccia(dadi[0], a); faccia(dadi[1], b); bottone.classList.remove('rotola');
        var passo = 0, i = partenza, passi = (arrivo - partenza + caselle.length) % caselle.length || caselle.length;
        var m = setInterval(function () {{
          i = (i + 1) % caselle.length;
          if (pedina) caselle[i].appendChild(pedina);
          caselle[i].classList.add('tocco'); setTimeout(function (c) {{ c.classList.remove('tocco'); }}, 220, caselle[i]);
          if (++passo >= passi) {{ clearInterval(m); vai(); }}
        }}, 230);
      }}
    }}, 90);
  }});
}})();
</script>
"""
    return pagina("", "Giochi didattici gratuiti per italiano, storia e geografia nella scuola secondaria di primo grado, pronti da usare in classe o su Google Classroom.", corpo, 0, "giochi")


def blocchi_scheda(g, sc, h="h3"):
    """Le voci del modello di scheda didattica, in quattro blocchi."""
    def lista(v, tag="ul"):
        return f"<{tag}>" + "".join(f"<li>{escape(x)}</li>" for x in v) + f"</{tag}>"
    def dl(righe):
        return '<dl class="scheda-didattica">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in righe if v) + "</dl>"
    classe = f'{escape(g["disciplina"])}, classe {escape(g["classe"])}' + (f' ({escape(sc["unita"])})' if sc.get("unita") else "")
    b1 = dl([("Titolo", escape(g["titolo"])), ("Disciplina e classe", classe), ("Argomento", escape(g["argomento"])),
             ("Tipo di gioco", escape(g["genere"])), ("In breve", escape(g["sintesi"])), ("Durata", escape(g.get("durata", "")))])
    trag = (f'<p class="nota">{escape(sc["fonte_traguardi"])}</p>' + lista([f"«{t}»" for t in sc["traguardi"]])) if sc.get("traguardi") else ""
    b2 = dl([("Traguardi di competenza", trag), ("Obiettivi di apprendimento", lista(sc.get("obiettivi") or g["obiettivi"])),
             ("Prerequisiti", escape(sc.get("prerequisiti", ""))), ("Competenze trasversali", escape(sc.get("trasversali", "")))])
    fasi = "<ol>" + "".join(f"<li><em>{escape(f)}, {escape(t)}.</em> {escape(d)}</li>" for f, t, d in sc.get("svolgimento", [])) + "</ol>"
    b3 = dl([("Che cosa si fa", lista(g["attivita"])), ("Materiali", escape(sc.get("materiali", ""))),
             ("Organizzazione", escape(sc.get("organizzazione", ""))), ("Svolgimento", fasi if sc.get("svolgimento") else ""),
             ("Inclusione", escape(sc.get("inclusione", "")))])
    titoli = sc.get("titoli") or ["", "", "", ""]
    tab = ('<table class="livelli"><thead><tr><th>Punteggio su 50</th><th>Livello</th><th>Titolo nel gioco</th></tr></thead><tbody>'
           + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{escape(t)}</td></tr>" for (a, b), t in zip(SOGLIE, titoli)) + "</tbody></table>")
    b4 = dl([("Valutazione", escape(g.get("valutazione", ""))), ("Livelli", tab), ("Dopo il gioco", escape(sc.get("dopo", ""))),
             ("Riferimenti", escape(sc.get("riferimenti", "")))])
    return (f'<{h}>1. Carta d\'identità</{h}>{b1}<{h}>2. Progettazione</{h}>{b2}'
            f'<{h}>3. In classe</{h}>{b3}<{h}>4. Valutazione e oltre</{h}>{b4}')


def pagina_scheda(g):
    """Versione da stampare (due facciate A4), da cui si ricava il PDF."""
    sc = SCHEDE.get(g["slug"], {})
    return f"""<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scheda didattica · {escape(g["titolo"])}</title>
<style>
@font-face{{font-family:"Young Serif";src:url("../../assets/fonts/young-serif-latin-400-normal.woff2") format("woff2")}}
@font-face{{font-family:"Atkinson Hyperlegible";src:url("../../assets/fonts/atkinson-hyperlegible-latin-400-normal.woff2") format("woff2")}}
@font-face{{font-family:"Atkinson Hyperlegible";font-weight:700;src:url("../../assets/fonts/atkinson-hyperlegible-latin-700-normal.woff2") format("woff2")}}
@font-face{{font-family:"Atkinson Hyperlegible";font-style:italic;src:url("../../assets/fonts/atkinson-hyperlegible-latin-400-italic.woff2") format("woff2")}}
@page{{size:A4;margin:14mm 15mm 14mm 15mm}}
:root{{--ink:#1e4636;--testo:#1f2a24;--grigio:#56665c;--riga:#d6e6d9}}
body{{margin:0;font:9.6pt/1.38 "Atkinson Hyperlegible",system-ui,sans-serif;color:var(--testo);background:#fff}}
main{{max-width:180mm;margin:0 auto;padding:8mm 0}}
@media print{{main{{padding:0}}}}
.testa{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid var(--ink);padding-bottom:2mm;margin-bottom:3mm;color:var(--grigio);font-size:8.5pt}}
.testa b{{font-family:"Young Serif",Georgia,serif;font-weight:400;color:var(--ink);font-size:11pt}}
h1{{font-family:"Young Serif",Georgia,serif;font-weight:400;color:var(--ink);font-size:21pt;line-height:1.1;margin:0 0 1mm}}
.sotto{{margin:0 0 3mm;color:var(--grigio)}}
h3{{font-family:"Young Serif",Georgia,serif;font-weight:400;color:var(--ink);font-size:12pt;margin:3.5mm 0 1.2mm;break-after:avoid}}
dl{{display:grid;grid-template-columns:34mm 1fr;gap:1mm 4mm;margin:0;padding:1.5mm 0;border-top:1px solid var(--riga)}}
dt{{font-weight:700;color:var(--ink)}} dd{{margin:0}}
dl > *{{break-inside:avoid}}
ul,ol{{margin:0;padding-left:4.5mm}} li{{margin-bottom:.4mm}}
.nota{{color:var(--grigio);font-size:8.5pt;margin:0 0 .5mm}}
table.livelli{{border-collapse:collapse;width:100%}} .livelli th,.livelli td{{text-align:left;padding:.6mm 2mm .6mm 0;border-bottom:1px solid var(--riga)}}
.livelli th{{font-size:8.5pt;color:var(--grigio);font-weight:400}}
.piede{{margin-top:4mm;padding-top:2mm;border-top:1px solid var(--riga);font-size:8.5pt;color:var(--grigio)}}
a{{color:var(--ink)}}
</style></head><body><main>
<div class="testa"><b>Lettere in gioco</b><span>Scheda didattica · lettereingioco.it</span></div>
<h1>{escape(g["titolo"])}</h1>
<p class="sotto">{escape(g["disciplina"])}, classe {escape(g["classe"])} · {escape(g["argomento"])}</p>
{blocchi_scheda(g, sc)}
<p class="piede">Gioco ideato da Giorgio Guerra e realizzato con l'aiuto di Claude (Anthropic). Licenza CC BY-NC-SA 4.0: si può usare e adattare citando l'autore, senza scopi commerciali, condividendo le modifiche con la stessa licenza. Gratis su lettereingioco.it/giochi/{g["slug"]}/</p>
</main></body></html>
"""


def codice_incorpora(g):
    url = f"https://lettereingioco.it/giochi/{g['slug']}/"
    return (f'<iframe src="{url}gioco.html" title="{g["titolo"]} · Lettere in gioco" '
            f'width="100%" height="720" style="border:0;max-width:1100px" allow="fullscreen" loading="lazy"></iframe>\n'
            f'<p><a href="{url}" target="_blank" rel="noopener">{g["titolo"]}</a>, un gioco di Giorgio Guerra · '
            f'Lettere in gioco · CC BY-NC-SA 4.0</p>')


def incorpora(g):
    return f"""
    <h2>Incorpora il gioco</h2>
    <p>Per mettere il gioco nel sito della scuola o in una piattaforma (Google Sites, WordPress, Moodle, Padlet, Genially), copia questo codice e incollalo dove la piattaforma accetta un codice di incorporamento. La riga sotto il gioco riporta autore e licenza: lasciala, come chiede la licenza.</p>
    <textarea class="codice-incorpora" id="codice-incorpora" rows="6" readonly spellcheck="false" aria-label="Codice per incorporare il gioco">{escape(codice_incorpora(g))}</textarea>
    <p class="azioni"><button class="pulsante secondario" type="button" id="copia-codice">Copia il codice</button> <span class="nota" id="esito-copia" role="status"></span></p>
    <script>
    (function(){{
      var b=document.getElementById('copia-codice'), t=document.getElementById('codice-incorpora'), e=document.getElementById('esito-copia');
      function fatto(){{ e.textContent='Codice copiato.'; }}
      b.addEventListener('click', function(){{
        if (navigator.clipboard && window.isSecureContext) {{
          navigator.clipboard.writeText(t.value).then(fatto, function(){{ t.select(); document.execCommand('copy'); fatto(); }});
        }} else {{ t.select(); document.execCommand('copy'); fatto(); }}
      }});
    }})();
    </script>"""


def pagina_gioco(g):
    def lista(v):
        return "<ul>" + "".join(f"<li>{escape(x)}</li>" for x in v) + "</ul>"
    righe = [("Disciplina", escape(g["disciplina"])), ("Classe", escape(g["classe"])),
             ("Argomento", escape(g["argomento"])), ("Tipo di gioco", escape(g["genere"]))]
    if g.get("durata"):
        righe.append(("Durata", escape(g["durata"])))
    righe += [("Che cosa si fa", lista(g["attivita"])), ("Obiettivi", lista(g["obiettivi"]))]
    if g.get("valutazione"):
        righe.append(("Valutazione", escape(g["valutazione"])))
    scheda = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in righe)
    if g["slug"] in SCHEDE:
        corpo_scheda = (blocchi_scheda(g, SCHEDE[g["slug"]])
                        + '<p class="azioni"><a class="pulsante secondario" href="scheda.pdf" download>Scarica la scheda (PDF, 2 pagine)</a></p>')
    else:
        corpo_scheda = f'<dl class="scheda-didattica">{scheda}</dl>'
    if pronto(g):
        azioni = (f'<a class="pulsante" href="gioco.html">Gioca nel browser</a>'
                  f'<a class="pulsante secondario" href="gioco.html" download="{g["slug"]}.html">Scarica per Classroom</a>')
        nota = '<p class="nota">Il file scaricato si carica su Google Classroom come allegato e funziona anche senza connessione.</p>'
        nota += incorpora(g)
    else:
        azioni = ('<span class="pulsante" aria-disabled="true">Gioca nel browser</span>'
                  '<span class="pulsante secondario" aria-disabled="true">Scarica per Classroom</span>')
        nota = '<p class="nota">Il gioco è in preparazione e sarà disponibile a breve.</p>'
    corpo = f"""
<article class="pagina">
  <div class="contenitore contenuto">
    <p class="briciole"><a href="../../index.html#giochi">Tutti i giochi</a></p>
    <h1>{escape(g["titolo"])}</h1>
    <p class="dati">{dati_gioco(g)}. {escape(g["argomento"])}.</p>
    <p class="sottotitolo">{escape(g["sintesi"])}</p>
    <div class="azioni">{azioni}</div>
    {visite_gioco(g)}
    {nota}
    <h2>Scheda didattica</h2>
    {corpo_scheda}
    <h2>Licenza</h2>
    <p>Gioco ideato da Giorgio Guerra e realizzato con l'aiuto di Claude (Anthropic). Licenza <a href="{LICENZA_URL}" target="_blank" rel="noopener">CC BY-NC-SA 4.0</a>: puoi usarlo e adattarlo citando l'autore, senza scopi commerciali, condividendo le modifiche con la stessa licenza.</p>
  </div>
</article>
"""
    return pagina(g["titolo"], g["sintesi"], corpo, 2, "giochi")


def chi_sono():
    contatto = (f'<p>Per proposte di formazione o collaborazioni scrivi a <a href="mailto:{EMAIL_CONTATTO}">{EMAIL_CONTATTO}</a>.</p>'
                if EMAIL_CONTATTO else '<p>Per proposte di formazione o collaborazioni: indirizzo email in arrivo.</p>')
    corpo = f"""
<article class="pagina">
  <div class="contenitore contenuto">
    <h1>Chi sono</h1>
    <p class="sottotitolo">Sono Giorgio Guerra, insegno Lettere nella scuola secondaria di primo grado e da quindici anni mi occupo di formazione docenti a vario livello per diversi ambiti territoriali e Uffici Scolastici Regionali.</p>
    <p>Insegno Didattica dell'Italiano nei percorsi abilitanti per docenti dell'Università Cattolica di Brescia. Mi occupo in particolare di didattica per competenze, di data literacy e prove standardizzate di comprensione del testo, di gestione della classe e di uso delle nuove tecnologie nella didattica, compresa l'intelligenza artificiale. Sono stato autore INVALSI per le prove di comprensione del testo di grado 8.</p>
    <p>Sono autore di testi di scolastica per Rizzoli per la secondaria di I e II grado: sono coautore dell'antologia <i>Quante storie</i> e autore unico della grammatica <i>Siamo parole</i>.</p>
    <h2>Come nascono i giochi</h2>
    <p>Ogni gioco parte da un argomento del programma e da un obiettivo preciso. L'intelligenza artificiale mi aiuta a scrivere il codice, le scene e i personaggi; io progetto la struttura didattica, verifico date e fatti e controllo che ogni attività si possa risolvere con quello che la classe ha trovato giocando.</p>
    <p>Quando chi gioca sbaglia, la storia prosegue comunque come è andata davvero: la spiegazione dell'errore è il momento in cui si impara.</p>
    <h2>Formazione</h2>
    <p>Propongo percorsi per scuole, reti e ambiti sull'uso didattico e consapevole dell'intelligenza artificiale nell'insegnamento di Lettere, con i giochi come esempi da smontare e rifare.</p>
    {contatto}
  </div>
</article>
"""
    return pagina("Chi sono", "Giorgio Guerra, docente di Lettere e formatore: chi progetta i giochi di Lettere in gioco e come nascono.", corpo, 1, "chi-sono")


def privacy():
    titolare = f" Per qualunque richiesta puoi scrivere a {EMAIL_CONTATTO}." if EMAIL_CONTATTO else ""
    corpo = f"""
<article class="pagina">
  <div class="contenitore contenuto">
    <h1>Privacy</h1>
    <p class="sottotitolo">Questo sito non usa cookie, conta le visite solo in forma anonima e non raccoglie direttamente dati personali.</p>
    <h2>Titolare</h2>
    <p>Il sito è curato da Giorgio Guerra.{titolare}</p>
    <h2>Cookie e statistiche</h2>
    <p>Il sito non installa cookie e non usa strumenti di pubblicità. Per sapere quante persone visitano le pagine usa GoatCounter, un servizio di statistiche che non usa cookie, non identifica chi visita e non raccoglie dati personali: registra in forma aggregata la pagina vista, il sito di provenienza, il tipo di browser e di dispositivo e il paese. I dettagli sono nell'<a href="https://www.goatcounter.com/privacy" target="_blank" rel="noopener">informativa sulla privacy di GoatCounter</a>.</p>
    <p>Il conteggio riguarda solo le pagine del sito: i giochi, sia nel browser sia nel file scaricato per Classroom, non inviano nessun dato. I caratteri tipografici sono ospitati sul sito stesso, senza richieste a servizi esterni.</p>
    <h2>Ospitalità del sito</h2>
    <p>Il sito è pubblicato tramite GitHub Pages, servizio di GitHub, Inc. Come ogni server, GitHub può registrare l'indirizzo IP di chi visita il sito per ragioni di sicurezza e funzionamento. I dettagli sono nella <a href="https://docs.github.com/it/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">informativa sulla privacy di GitHub</a>.</p>
    <h2>I giochi</h2>
    <p>I giochi non chiedono nomi né account. Alcuni salvano i progressi della partita nella memoria del browser, solo sul dispositivo in uso: nessun dato viene inviato al sito. Per cancellarli basta il pulsante "Nuova partita" o la pulizia dei dati del browser.</p>
    <h2>Newsletter</h2>
    <p>La newsletter è gestita con Substack, servizio di Substack, Inc. L'iscrizione avviene sul sito di Substack, a cui il pulsante "Iscriviti alla newsletter" rimanda: questo sito non raccoglie direttamente nessun indirizzo.</p>
    <p>Per iscriversi basta l'indirizzo email, che serve solo per inviare la newsletter. Ogni email contiene il link per cancellarsi in qualunque momento. Il trattamento dei dati da parte di Substack è descritto nella sua <a href="https://substack.com/privacy" target="_blank" rel="noopener">informativa sulla privacy</a>.</p>
    <p class="nota">Ultimo aggiornamento: dicembre 2026.</p>
  </div>
</article>
"""
    return pagina("Privacy", "Informativa sulla privacy del sito Lettere in gioco.", corpo, 1)


def non_trovata():
    corpo = """
<article class="pagina">
  <div class="contenitore contenuto">
    <h1>Questa casella è vuota</h1>
    <p>La pagina che cerchi non esiste o è stata spostata.</p>
    <p><a class="pulsante" href="/index.html">Torna ai giochi</a></p>
  </div>
</article>
"""
    return pagina("Pagina non trovata", "Pagina non trovata.", corpo, 0)


def scrivi(percorso, testo):
    p = RADICE / percorso
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(testo, encoding="utf-8")


if __name__ == "__main__":
    scrivi("index.html", home())
    for g in GIOCHI:
        scrivi(f"giochi/{g['slug']}/index.html", pagina_gioco(g))
        if g["slug"] in SCHEDE:
            scrivi(f"giochi/{g['slug']}/scheda.html", pagina_scheda(g))
    scrivi("chi-sono/index.html", chi_sono())
    scrivi("privacy/index.html", privacy())
    scrivi("404.html", non_trovata())
    (RADICE / "assets" / "icona.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 30">' + MARCHIO.split(">", 1)[1].rsplit("</svg>", 1)[0] + "</svg>",
        encoding="utf-8")
    print(f"Pagine generate: {len(GIOCHI)} giochi + home, chi sono, privacy, 404")
