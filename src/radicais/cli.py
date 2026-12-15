"""CLI do ARA 587 Esportes Radicais."""
import argparse
import json
import sys
from datetime import date

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara587",
        description="ARA 587 · Esportes Radicais — aventuras, equipamentos "
                    "e segurança na prática (família ARA 5xx). Organização "
                    "local: não substitui instrução profissional nem "
                    "avalia risco real.")
    p.add_argument("--version", action="version",
                   version=f"ara587 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")

    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG do checklist por aventura")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a interface web local (127.0.0.1:5870)")
    s.add_argument("--porta", type=int, default=server.PORTA)

    a = sub.add_parser("analisar",
                       help="analisa aventuras+equipamentos de um JSON")
    a.add_argument("arquivo", help="JSON {aventuras, equipamentos}")
    a.add_argument("--hoje", default=None, help="AAAA-MM-DD (padrão: hoje)")

    c = sub.add_parser("checklist",
                       help="avalia o checklist de uma modalidade")
    c.add_argument("arquivo", nargs="?", default=None,
                   help="JSON {modalidade, marcados} (opcional)")
    c.add_argument("--modalidade", default=None,
                   help="trilha, escalada, rapel, rafting ou mountain_bike")
    c.add_argument("--marcados", default="",
                   help="ids separados por vírgula, ex.: agua,comida,lanterna")

    args = p.parse_args(argv)
    hoje = getattr(args, "hoje", None) or date.today().isoformat()
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "analisar":
            _imprimir(core.analisar(core.carregar_json(args.arquivo), hoje))
        elif args.comando == "checklist":
            if args.arquivo:
                dados = core.carregar_json(args.arquivo)
                modalidade = dados["modalidade"]
                marcados = dados.get("marcados") or []
            elif args.modalidade:
                modalidade = args.modalidade
                marcados = [m.strip() for m in args.marcados.split(",")
                            if m.strip()]
            else:
                raise core.ErroRadicais(
                    "informe um arquivo JSON ou --modalidade com --marcados")
            _imprimir(core.avaliar_checklist(modalidade, marcados))
    except (core.ErroRadicais, OSError, KeyError, TypeError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
