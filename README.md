# ARA 587 — Esportes Radicais

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo do ARA 587: mochila de trilha com mosquetões">

**A mochila que organiza a aventura antes de sair de casa.**

> ARA 587 · Esportes Radicais — aventuras, equipamentos e segurança na prática (família ARA 5xx)

Agente de domínio da família ARA para quem pratica trilha, escalada,
rapel, rafting e mountain bike: ele organiza as **aventuras planejadas**,
acompanha a **revisão dos equipamentos** pelas datas que você informa e
mantém um **checklist de itens essenciais por modalidade**, com
percentual concluído e bloqueios (item essencial ainda não confirmado).
Tudo rodando na sua máquina, sem conta, sem nuvem e sem IA fingida: seus
dados são arquivos JSON seus, editáveis em qualquer editor.

> ⚠️ **Ressalva honesta:** isto é **organização**, não instrução. O
> ARA 587 **não substitui instrução profissional**, **não avalia risco
> real**, condições do local ou do tempo, nem a aptidão de pessoas ou
> equipamentos. Um checklist 100% marcado significa apenas "itens
> confirmados na lista" — nunca "é seguro ir". A revisão de um
> equipamento é calculada só da data e do intervalo que **você**
> informar; quem decide se algo está apto é quem inspeciona e instrui.

![print da interface](assets/print.png)

## O que ele faz

- **Aventuras planejadas**: nome, modalidade, data, local informado e
  participantes. O agente conta os dias até cada uma, separa passadas,
  de hoje, próximas em 30 dias e futuras, e resume por modalidade.
- **Equipamentos e revisão informada**: para cada item, você informa a
  última revisão e o intervalo (em dias) que quer acompanhar. A próxima
  data é `última revisão + intervalo`, classificada como **vencida**,
  **vence em até 30 dias** ou **em dia** — sempre rotulada como
  "revisão informada", porque o cálculo não inspeciona nada.
- **Checklist por modalidade**: itens essenciais de conferência para
  trilha (8 itens), escalada (7), rapel (7), rafting (7) e mountain
  bike (7). Você marca o que já conferiu e recebe o **% concluído** e
  os **bloqueios organizacionais** — os itens essenciais que ainda
  faltam confirmar naquela aventura.
- **Alertas organizacionais**: junta, numa lista só, checklists
  incompletos de aventuras futuras e revisões informadas vencidas ou
  vencendo, para nada ficar esquecido no fundo da mochila.

## Exemplo real (demo determinística, 2026-12-15)

Com os dados fictícios de `exemplo/aventura.json`, a demo encontra
**4 aventuras** (3 nos próximos 30 dias) e **6 equipamentos**:

| aventura | data | em | checklist | falta confirmar |
|---|---|---|---|---|
| Trilha do Pico Fictício | 2026-12-20 | 5 dias | 6/8 · 75,0% | Lanterna, Avisar um contato do roteiro |
| Escalada esportiva fictícia | 2026-12-27 | 12 dias | 7/7 · 100% | — |
| Rafting no Rio Fictício | 2027-01-10 | 26 dias | 4/7 · 57,1% | Calçado aquático, Roupa adequada à água, Saco estanque |
| Pedal de MTB fictício | 2026-12-13 | passada | 7/7 · 100% | — |

Nos equipamentos, pela data + intervalo informados: **2 revisões
vencidas** (lanterna de trilha, calculada para 2026-12-08, há 7 dias;
corda de escalada, para 2026-12-12, há 3 dias), **2 vencendo em até
30 dias** (capacete de escalada em 4 dias; revisão geral da bike em
29 dias) e **2 em dia** (mosquetões e colete). Ao todo são
**2 bloqueios** de checklist e **6 alertas organizacionais**.

![checklist por aventura](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código do agente
(`./bin/ara587 grafico`) e conferido byte a byte no CI.

## Como rodar

Só Python 3.10+ da biblioteca padrão — nada para instalar.

```bash
./bin/ara587 demo                                        # demonstração offline
./bin/ara587 serve                                       # interface web local
./bin/ara587 analisar exemplo/aventura.json --hoje 2026-12-15
./bin/ara587 checklist exemplo/checklist-trilha.json
./bin/ara587 checklist --modalidade escalada --marcados capacete,cadeirinha,corda
./bin/ara587 grafico assets/grafico.svg
./bin/ara587 --version
make test                                                # 25 testes, 100% offline
```

## Interface web

`./bin/ara587 serve` sobe uma **mochila de trilha** em
<http://127.0.0.1:5870> (só localhost): tampa com etiqueta costurada,
fitas com fivelas e zíper; as aventuras moram no bolso frontal, as
etiquetas de revisão informada no bolso de baixo, os **mosquetões**
laterais trocam a modalidade e o **checklist plastificado** — brilhante,
com furos e argola — fica pendurado ao lado para marcar item a item,
com a barra de % e os bloqueios atualizados pela API local a cada marca.

## API JSON (local)

| rota | o que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara587", "porta": 5870}` |
| `GET /api/demo` | demo completa: aventuras, equipamentos, bloqueios, alertas |
| `GET /api/modalidades` | modalidades e seus itens essenciais |
| `POST /api/analisar` | `{dados: {aventuras, equipamentos}, hoje}` → análise completa |
| `POST /api/checklist` | `{modalidade, marcados}` → % concluído e bloqueios |

## Formato dos seus dados

Um JSON com `aventuras` e `equipamentos` — veja
`exemplo/aventura.json` (e `exemplo/checklist-trilha.json` para o
comando `checklist`). Cada equipamento leva `ultima_revisao` e
`intervalo_revisao_dias` **informados por você**; cada aventura leva
`checklist_marcados` com os ids dos itens já conferidos. Copie, troque
pelos seus dados reais e aponte a CLI para o seu arquivo.

## Privacidade

Tudo local e privado: o servidor escuta só em `127.0.0.1`, não há rede
externa, telemetria nem dependências além da biblioteca padrão do
Python. Nenhuma aventura, equipamento ou checklist sai da sua máquina.

## Testes

```bash
make test    # unittest: checklist, revisão informada, análise, servidor
make check   # testes + demo + exemplo + gráfico conferido byte a byte
```

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
