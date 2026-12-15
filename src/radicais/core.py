"""Núcleo do ARA 587 Esportes Radicais — organização, 100% local.

Organiza aventuras planejadas, equipamentos (revisão calculada apenas
pela data e pelo intervalo INFORMADOS pelo usuário) e um checklist de
itens essenciais por modalidade, com % concluído e bloqueios
organizacionais (item essencial não confirmado).

RESSALVA: isto é organização, não instrução. Não substitui instrução
profissional, não avalia risco real, condições do local ou do tempo,
nem a aptidão de pessoas ou equipamentos. Um checklist 100% marcado
significa apenas "itens confirmados na lista" — nunca "é seguro ir".
"""
import json
from datetime import date, timedelta

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)
RESSALVA = ("Organização apenas: não substitui instrução profissional, "
            "não avalia risco real, condições do local/tempo nem aptidão "
            "de pessoas ou equipamentos. Checklist completo não é "
            "autorização nem garantia de segurança.")


class ErroRadicais(ValueError):
    pass


# Itens essenciais ORGANIZACIONAIS por modalidade (lista de conferência,
# não é instrução de técnica nem de segurança).
MODALIDADES = {
    "trilha": {"nome": "Trilha / trekking", "itens": [
        ("agua", "Água"), ("comida", "Comida"),
        ("lanterna", "Lanterna"), ("primeiros_socorros", "Kit de primeiros socorros"),
        ("mapa_offline", "Mapa/roteiro offline"), ("roupa_chuva", "Roupa de chuva"),
        ("calcado", "Calçado adequado"), ("aviso_contato", "Avisar um contato do roteiro"),
    ]},
    "escalada": {"nome": "Escalada", "itens": [
        ("capacete", "Capacete"), ("cadeirinha", "Cadeirinha"),
        ("mosquetoes", "Mosquetões"), ("corda", "Corda"),
        ("freio", "Freio/assegurador"), ("sapatilha", "Sapatilha"),
        ("acompanhamento", "Acompanhamento/instrução combinados"),
    ]},
    "rapel": {"nome": "Rapel", "itens": [
        ("capacete", "Capacete"), ("cadeirinha", "Cadeirinha"),
        ("mosquetoes", "Mosquetões"), ("corda", "Corda"),
        ("freio", "Freio/descensor"), ("luvas", "Luvas"),
        ("acompanhamento", "Acompanhamento/instrução combinados"),
    ]},
    "rafting": {"nome": "Rafting", "itens": [
        ("colete", "Colete salva-vidas"), ("capacete", "Capacete"),
        ("remo", "Remo"), ("calcado_aquatico", "Calçado aquático"),
        ("roupa_adequada", "Roupa adequada à água"),
        ("saco_estanque", "Saco estanque"),
        ("acompanhamento", "Acompanhamento/instrução combinados"),
    ]},
    "mountain_bike": {"nome": "Mountain bike", "itens": [
        ("capacete", "Capacete"), ("luvas", "Luvas"),
        ("agua", "Água"), ("camara_reserva", "Câmara de ar reserva"),
        ("bomba", "Bomba"), ("multichave", "Multichave"),
        ("lanterna", "Lanterna/sinalização"),
    ]},
}
_ALIASES = {"mtb": "mountain_bike", "mountain-bike": "mountain_bike",
            "trekking": "trilha", "caminhada": "trilha"}


def _data(valor, campo="data"):
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroRadicais(f"{campo} inválida (esperado AAAA-MM-DD): {valor!r}")


def _inteiro(valor, campo, minimo=None):
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ErroRadicais(f"{campo} precisa ser um inteiro: {valor!r}")
    if minimo is not None and valor < minimo:
        raise ErroRadicais(f"{campo} precisa ser >= {minimo}: {valor}")
    return valor


def normalizar_modalidade(modalidade):
    chave = str(modalidade).strip().lower().replace(" ", "_")
    chave = _ALIASES.get(chave, chave)
    if chave not in MODALIDADES:
        raise ErroRadicais(
            f"modalidade desconhecida: {modalidade!r} "
            f"(conhecidas: {', '.join(sorted(MODALIDADES))})")
    return chave


def avaliar_checklist(modalidade, marcados):
    """% concluído e bloqueios (itens essenciais não confirmados)."""
    chave = normalizar_modalidade(modalidade)
    itens = MODALIDADES[chave]["itens"]
    conhecidos = {i for i, _ in itens}
    if not isinstance(marcados, (list, tuple)):
        raise ErroRadicais("marcados precisa ser uma lista de ids de itens")
    marcados_set = set()
    for m in marcados:
        m = str(m).strip()
        if m not in conhecidos:
            raise ErroRadicais(
                f"item desconhecido para {chave}: {m!r} "
                f"(válidos: {', '.join(sorted(conhecidos))})")
        marcados_set.add(m)  # duplicados contam uma vez só
    faltando = [{"id": i, "rotulo": r} for i, r in itens
                if i not in marcados_set]
    total = len(itens)
    concluidos = total - len(faltando)
    return {
        "modalidade": chave,
        "modalidade_nome": MODALIDADES[chave]["nome"],
        "itens": [{"id": i, "rotulo": r, "marcado": i in marcados_set}
                  for i, r in itens],
        "total_itens": total,
        "concluidos": concluidos,
        "pct": round(100 * concluidos / total, 1),
        "faltando": faltando,
        # Bloqueio ORGANIZACIONAL: item essencial ainda não confirmado.
        "bloqueios": [f["rotulo"] for f in faltando],
        "checklist_completo": not faltando,
        "ressalva": RESSALVA,
    }


def avaliar_equipamento(equipamento, hoje=HOJE_DEMO):
    """Próxima revisão = última revisão informada + intervalo informado.

    O cálculo usa só o que foi informado; ele NÃO diz se o equipamento
    está apto ou seguro — isso é decisão de quem inspeciona/instrui.
    """
    hoje = _data(hoje, "hoje")
    nome = str(equipamento.get("nome", "")).strip()
    if not nome:
        raise ErroRadicais("equipamento precisa de nome")
    ultima = _data(equipamento.get("ultima_revisao"), "ultima_revisao")
    intervalo = _inteiro(equipamento.get("intervalo_revisao_dias"),
                         "intervalo_revisao_dias", minimo=1)
    proxima = ultima + timedelta(days=intervalo)
    dias = (proxima - hoje).days
    if dias < 0:
        status = "vencida"
    elif dias <= 30:
        status = "vence_em_ate_30_dias"
    else:
        status = "em_dia"
    return {
        "nome": nome,
        "categoria": str(equipamento.get("categoria", "geral")).strip() or "geral",
        "ultima_revisao_informada": ultima.isoformat(),
        "intervalo_revisao_dias_informado": intervalo,
        "proxima_revisao_calculada": proxima.isoformat(),
        "dias_ate_revisao": dias,
        "status_revisao_informada": status,
    }


def avaliar_aventura(aventura, hoje=HOJE_DEMO):
    hoje = _data(hoje, "hoje")
    nome = str(aventura.get("nome", "")).strip()
    if not nome:
        raise ErroRadicais("aventura precisa de nome")
    modalidade = normalizar_modalidade(aventura.get("modalidade", ""))
    data = _data(aventura.get("data"))
    dias = (data - hoje).days
    if dias < 0:
        status = "passada"
    elif dias == 0:
        status = "hoje"
    elif dias <= 30:
        status = "proxima_30_dias"
    else:
        status = "futura"
    participantes = aventura.get("participantes")
    if participantes is not None:
        participantes = _inteiro(participantes, "participantes", minimo=1)
    checklist = avaliar_checklist(
        modalidade, aventura.get("checklist_marcados") or [])
    return {
        "nome": nome,
        "modalidade": modalidade,
        "modalidade_nome": MODALIDADES[modalidade]["nome"],
        "data": data.isoformat(),
        "local_informado": str(aventura.get("local", "")).strip(),
        "participantes": participantes,
        "dias_ate": dias,
        "status": status,
        "checklist": checklist,
    }


def analisar(dados, hoje=HOJE_DEMO):
    """Análise completa: aventuras, equipamentos, bloqueios e alertas."""
    hoje = _data(hoje, "hoje")
    if not isinstance(dados, dict):
        raise ErroRadicais("dados precisam ser um objeto {aventuras, equipamentos}")
    aventuras_brutas = dados.get("aventuras") or []
    equipamentos_brutos = dados.get("equipamentos") or []
    if not isinstance(aventuras_brutas, list) or not isinstance(equipamentos_brutos, list):
        raise ErroRadicais("aventuras e equipamentos precisam ser listas")
    if not aventuras_brutas and not equipamentos_brutos:
        raise ErroRadicais("nada para analisar: informe aventuras e/ou equipamentos")

    aventuras = sorted((avaliar_aventura(a, hoje) for a in aventuras_brutas),
                       key=lambda a: (a["data"], a["nome"]))
    equipamentos = sorted(
        (avaliar_equipamento(e, hoje) for e in equipamentos_brutos),
        key=lambda e: (e["proxima_revisao_calculada"], e["nome"]))

    por_modalidade = {}
    for a in aventuras:
        por_modalidade[a["modalidade"]] = por_modalidade.get(a["modalidade"], 0) + 1

    alertas, bloqueios = [], []
    for a in aventuras:
        if a["status"] != "passada" and not a["checklist"]["checklist_completo"]:
            faltam = ", ".join(a["checklist"]["bloqueios"])
            msg = (f"Checklist de '{a['nome']}' em {a['checklist']['pct']}% — "
                   f"itens essenciais não confirmados: {faltam}.")
            alertas.append(msg)
            bloqueios.append({"aventura": a["nome"], "data": a["data"],
                              "itens": a["checklist"]["bloqueios"]})
    for e in equipamentos:
        if e["status_revisao_informada"] == "vencida":
            alertas.append(
                f"Revisão informada vencida: {e['nome']} "
                f"(calculada para {e['proxima_revisao_calculada']}, "
                f"há {-e['dias_ate_revisao']} dia(s)).")
        elif e["status_revisao_informada"] == "vence_em_ate_30_dias":
            alertas.append(
                f"Revisão informada vence em {e['dias_ate_revisao']} dia(s): "
                f"{e['nome']} ({e['proxima_revisao_calculada']}).")

    futuras = [a for a in aventuras if a["status"] != "passada"]
    return {
        "hoje": hoje.isoformat(),
        "ressalva": RESSALVA,
        "aventuras": {
            "total": len(aventuras),
            "proximas_30_dias": sum(1 for a in aventuras
                                    if a["status"] in ("hoje", "proxima_30_dias")),
            "por_modalidade": dict(sorted(por_modalidade.items())),
            "checklists_completos": sum(
                1 for a in futuras if a["checklist"]["checklist_completo"]),
            "lista": aventuras,
        },
        "equipamentos": {
            "total": len(equipamentos),
            "revisoes_vencidas": sum(
                1 for e in equipamentos
                if e["status_revisao_informada"] == "vencida"),
            "revisoes_vencendo_30_dias": sum(
                1 for e in equipamentos
                if e["status_revisao_informada"] == "vence_em_ate_30_dias"),
            "em_dia": sum(1 for e in equipamentos
                          if e["status_revisao_informada"] == "em_dia"),
            "lista": equipamentos,
        },
        "bloqueios": bloqueios,
        "alertas_organizacionais": alertas,
    }


def dados_demo():
    """Dados fictícios fixos da demo (espelhados em exemplo/aventura.json)."""
    return {
        "aventuras": [
            {"nome": "Trilha do Pico Fictício", "modalidade": "trilha",
             "data": "2026-12-20", "local": "Serra fictícia (exemplo)",
             "participantes": 4,
             "checklist_marcados": ["agua", "comida", "primeiros_socorros",
                                     "mapa_offline", "roupa_chuva", "calcado"]},
            {"nome": "Escalada esportiva fictícia", "modalidade": "escalada",
             "data": "2026-12-27", "local": "Parede fictícia (exemplo)",
             "participantes": 2,
             "checklist_marcados": ["capacete", "cadeirinha", "mosquetoes",
                                     "corda", "freio", "sapatilha",
                                     "acompanhamento"]},
            {"nome": "Rafting no Rio Fictício", "modalidade": "rafting",
             "data": "2027-01-10", "local": "Rio fictício (exemplo)",
             "participantes": 6,
             "checklist_marcados": ["colete", "capacete", "remo",
                                     "acompanhamento"]},
            {"nome": "Pedal de MTB fictício", "modalidade": "mountain_bike",
             "data": "2026-12-13", "local": "Trilha fictícia (exemplo)",
             "participantes": 3,
             "checklist_marcados": ["capacete", "luvas", "agua",
                                     "camara_reserva", "bomba", "multichave",
                                     "lanterna"]},
        ],
        "equipamentos": [
            {"nome": "Corda de escalada (exemplo)", "categoria": "escalada",
             "ultima_revisao": "2026-06-15", "intervalo_revisao_dias": 180},
            {"nome": "Capacete de escalada (exemplo)", "categoria": "escalada",
             "ultima_revisao": "2026-09-20", "intervalo_revisao_dias": 90},
            {"nome": "Colete de rafting (exemplo)", "categoria": "rafting",
             "ultima_revisao": "2026-11-01", "intervalo_revisao_dias": 180},
            {"nome": "Mosquetões (exemplo)", "categoria": "escalada",
             "ultima_revisao": "2026-12-01", "intervalo_revisao_dias": 90},
            {"nome": "Lanterna de trilha (exemplo)", "categoria": "trilha",
             "ultima_revisao": "2026-08-10", "intervalo_revisao_dias": 120},
            {"nome": "Bike — revisão geral (exemplo)", "categoria": "mountain_bike",
             "ultima_revisao": "2026-10-15", "intervalo_revisao_dias": 90},
        ],
    }


def demo():
    resultado = analisar(dados_demo(), HOJE_DEMO)
    resultado["modalidades_disponiveis"] = [
        {"id": chave, "nome": m["nome"], "itens_essenciais": len(m["itens"])}
        for chave, m in sorted(MODALIDADES.items())]
    return resultado


def grafico_svg():
    """Barras do % de checklist das aventuras da demo. Determinístico."""
    aventuras = [a for a in analisar(dados_demo(), HOJE_DEMO)["aventuras"]["lista"]
                 if a["status"] != "passada"]
    largura, altura = 820, 380
    x0, x1 = 250, 730
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#f2ead8"/>',
        '<text x="410" y="36" text-anchor="middle" '
        'font-family="Verdana,sans-serif" font-size="21" font-weight="bold" '
        'fill="#2e4634">ARA 587 Esportes Radicais — checklist por aventura</text>',
        '<text x="410" y="58" text-anchor="middle" '
        'font-family="Verdana,sans-serif" font-size="13" fill="#5c6b57">'
        '% de itens essenciais confirmados (demo, referência 2026-12-15)</text>',
    ]
    y = 96
    for a in aventuras:
        pct = a["checklist"]["pct"]
        cor = "#2e7d4f" if pct == 100 else "#c46a1b"
        largura_barra = (x1 - x0) * pct / 100
        rotulo = a["nome"].replace(" fictícia", "").replace(" fictício", "")
        partes.append(
            f'<text x="{x0 - 12}" y="{y + 17}" text-anchor="end" '
            f'font-family="Verdana,sans-serif" font-size="13" '
            f'fill="#2e4634">{rotulo} ({a["data"][8:]}/{a["data"][5:7]})</text>')
        partes.append(
            f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="24" rx="6" '
            'fill="#ddd2b8"/>')
        partes.append(
            f'<rect x="{x0}" y="{y}" width="{largura_barra:.1f}" height="24" '
            f'rx="6" fill="{cor}"/>')
        partes.append(
            f'<text x="{x1 + 10}" y="{y + 17}" font-family="Verdana,sans-serif" '
            f'font-size="14" font-weight="bold" fill="#2e4634">'
            f'{str(pct).replace(".", ",")}%</text>')
        faltam = ", ".join(a["checklist"]["bloqueios"]) or "nenhum item faltando"
        partes.append(
            f'<text x="{x0}" y="{y + 42}" font-family="Verdana,sans-serif" '
            f'font-size="11.5" fill="#7a4a12">não confirmado: {faltam}</text>')
        y += 72
    partes.append(
        '<text x="410" y="352" text-anchor="middle" '
        'font-family="Verdana,sans-serif" font-size="11.5" fill="#5c6b57">'
        'organização apenas — não avalia risco real nem substitui instrução '
        'profissional · gerado pelo próprio código</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)
