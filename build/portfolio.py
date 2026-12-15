# -*- coding: utf-8 -*-
"""Injeta os textos aprovados nas regioes marcadas do index.html.

So mexe no que esta entre <!-- SYNC:x --> e <!-- /SYNC:x -->.
Fontes: dados/perfil.json (contato, trajetoria) e dados/portfolio_textos.json
(abertura e cards dos cases). O resto do arquivo nao e tocado.
"""
import html
import json
import os
import re
import sys

from comum import RAIZ

INDEX = os.path.join(RAIZ, "index.html")
TEXTOS = os.path.join(RAIZ, "dados", "portfolio_textos.json")
AVISO = "<!-- Gerado de dados/ — não edite à mão -->"
e = html.escape


def _trocar(doc, nome, conteudo, indent="      "):
    padrao = re.compile(
        r"(<!--\s*SYNC:%s\s*-->).*?(<!--\s*/SYNC:%s\s*-->)" % (nome, nome), re.DOTALL)
    if not padrao.search(doc):
        sys.exit("ERRO: nao achei o marcador SYNC:%s no index.html" % nome)
    return padrao.sub(
        lambda m: m.group(1) + AVISO + "\n" + conteudo + indent + m.group(2), doc)


def _abertura(t):
    a = t["abertura"]
    papel = a.get("papel")
    lead = ("<strong>%s</strong> " % e(papel) if papel else "") + e(a["paragrafo"])
    h = (
        '      <p class="eyebrow">%s</p>\n'
        '      <h1 id="titulo">%s</h1>\n'
        '      <p class="lead">%s</p>\n' % (e(a["cargo"]), e(a.get("nome", a["titulo"])), lead)
    )
    if a.get("status"):
        h += ('      <p class="hero-status"><span class="dot" aria-hidden="true"></span><strong>%s</strong>%s</p>\n'
              % (e(a["status"]), (" · " + e(a["modelo"])) if a.get("modelo") else ""))
    if a.get("ctas"):
        bts = ""
        for c in a["ctas"]:
            extra = ' target="_blank" rel="noopener"' if c.get("nova_aba") else ""
            sr = '<span class="sr-only"> (abre em nova aba)</span>' if c.get("nova_aba") else ""
            bts += '<a class="btn btn-%s" href="%s"%s>%s%s</a>' % (c.get("tipo", "ghost"), c["href"], extra, e(c["rotulo"]), sr)
        h += '      <div class="hero-cta">%s</div>\n' % bts
    if a.get("fatos"):
        h += '      <ul class="hero-facts">%s</ul>\n' % "".join("<li>%s</li>" % e(f) for f in a["fatos"])
    return h


def _apoio(t):
    a = t["como_apoio"]
    itens = "".join(
        '        <li><b>%s</b><span>%s</span></li>\n' % (e(i["titulo"]), e(i["texto"]))
        for i in a["itens"]
    )
    return (
        '      <div class="sec-head"><h2 id="h-apoio">%s</h2></div>\n'
        '      <ol class="apoio">\n%s      </ol>\n' % (e(a["titulo"]), itens)
    )


def _ia(t):
    a = t["ia_processo"]
    itens = "".join('          <li><b>%s</b>%s</li>\n' % (e(x["titulo"]), "<span>%s</span>" % e(x["texto"]) if x.get("texto") else "") for x in a["itens"])
    ferr = "".join("<li>%s</li>" % e(f) for f in a["ferramentas"])
    nota = ('        <p class="ia-nota">%s</p>\n' % e(a["nota"])) if a.get("nota") else ""
    return (
        '      <div class="ia-grid">\n'
        '        <div>\n'
        '        <h2 id="h-ia">%s</h2>\n'
        '        <p class="ia-intro">%s</p>\n'
        '        <ul class="ia-tools" aria-label="Ferramentas do dia a dia">%s</ul>\n'
        '%s'
        '        </div>\n'
        '        <ul class="ia-list">\n%s        </ul>\n'
        '      </div>\n' % (e(a["titulo"]), e(a["intro"]), ferr, nota, itens)
    )


def _cases(t):
    saida = ""
    for c in t["cases"]:
        video = botao = ""
        if c.get("video"):
            video = ('<video muted loop playsinline preload="metadata" poster="%s" data-src="%s"></video>'
                     % (e(c["poster"]), e(c["video"])))
            botao = '\n          <button type="button" class="vctl" aria-label="Pausar v\u00eddeo do case">Pausar</button>'
        saida += (
            '      <article class="case">\n'
            '        <div class="case-cover"%(attr)s>\n'
            '          <a class="cover-link" href="%(link)s" tabindex="-1" aria-hidden="true">'
            '<img src="%(poster)s" alt="" loading="lazy" width="1600" height="800">%(video)s</a>%(botao)s\n'
            '        </div>\n'
            '        <div class="case-meta">\n'
            '          <p class="case-who"><b>%(n)s</b>%(empresa)s<br>%(etiqueta)s<br><span class="case-date">%(periodo)s</span></p>\n'
            '          <h3><a href="%(link)s">%(frase)s</a></h3>\n'
            '          <p class="case-metric">%(metrica)s</p>\n'
            '        </div>\n'
            '      </article>\n' % {
                "link": e(c["link"]), "poster": e(c["poster"]), "video": video, "botao": botao,
                "attr": ' data-torre' if c.get("interativo") == "torre" else "",
                "n": e(c["n"]), "empresa": e(c["empresa"]), "etiqueta": e(c["etiqueta"]), "periodo": e(c["periodo"]),
                "frase": e(c["frase"]), "metrica": e(c["metrica"])}
        )
    return saida


def _experiencia(d):
    saida = ""
    for x in d["experiencia"]:
        saida += (
            '        <div class="tline">\n'
            '          <div class="when">%s</div>\n'
            '          <div>\n'
            '            <h3>%s</h3>\n'
            '            <p class="role">%s</p>\n'
            '            <p>%s</p>\n'
            '          </div>\n'
            '        </div>\n' % (e(x["periodo_site"]), e(x["cargo_curto"]),
                                  e(x["subtitulo_site"]), e(x["resumo_site"]))
        )
    return saida


def _contato(d):
    p = d["pessoal"]
    nova = '<span class="sr-only"> (abre em nova aba)</span>'
    return (
        '        <a class="contact-link" href="mailto:%s"><span><span class="lbl">E-mail</span>'
        '<span class="val">%s</span></span></a>\n'
        '        <a class="contact-link" href="%s" target="_blank" rel="noopener"><span>'
        '<span class="lbl">LinkedIn</span><span class="val">/%s%s</span></span></a>\n'
        '        <p class="contact-link"><span><span class="lbl">Localização</span>'
        '<span class="val">%s · %s</span></span></p>\n'
        % (e(p["email"]), e(p["email"]), e(p["linkedin"]),
           e(p["linkedin_curto"].split("/", 1)[1]), nova, e(p["cidade"]), e(p["pais"]))
    )


def sincronizar(d):
    t = json.load(open(TEXTOS, encoding="utf-8"))
    with open(INDEX, encoding="utf-8") as f:
        doc = f.read()
    antes = doc
    doc = _trocar(doc, "abertura", _abertura(t), "      ")
    doc = _trocar(doc, "apoio", _apoio(t), "      ")
    if t.get("ia_processo"):
        doc = _trocar(doc, "ia", _ia(t), "      ")
    doc = _trocar(doc, "cases", _cases(t), "      ")
    doc = re.sub(
        r"(<!--\s*SYNC:contato_titulo\s*-->).*?(<!--\s*/SYNC:contato_titulo\s*-->)",
        lambda m: m.group(1) + e(t["contato_titulo"]) + m.group(2), doc, flags=re.DOTALL)
    doc = _trocar(doc, "experiencia", _experiencia(d), "        ")
    doc = _trocar(doc, "contato", _contato(d), "        ")
    if doc == antes:
        return False
    with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    return True
