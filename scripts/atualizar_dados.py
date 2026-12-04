"""Lê as avaliações do board FOR-5S-001 (monday) e grava data.json para o painel 5S.

Uso no GitHub Actions: o token fica no segredo MONDAY_TOKEN do repositório.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import requests

BOARD_ID = 18417522923
API = "https://api.monday.com/v2"
SAIDA = os.environ.get("SAIDA", "data.json")

# Itens do check list: (coluna de status, coluna de observação, rótulo)
ITENS = [
    ("single_selectr16zyun", "short_textltlt3de0", "1.1 Limpeza e organização"),
    ("single_selectuw1je89", "short_textw4y1uccc", "1.2 Sem resíduos soltos"),
    ("single_selectj6tfmwv", "short_text0mao181d", "1.3 Máquinas no local certo"),
    ("single_selecteu1h5mr", "short_textrurf4arz", "1.4 Pallets alinhados"),
    ("single_selecton30cph", "short_textfn4mrxah", "1.5 Fluxo sem obstrução"),
    ("single_selecto1nys61", "short_textf7dny0c2", "1.6 Endereço x produto"),
    ("single_selectqj8rb6x", "short_textwbfhdz6f", "1.7 Materiais sem avarias"),
    ("single_select5t1qa1f", "short_textmlg4gx3l", "1.8 Dentro da validade"),
    ("single_selectdcc2chp", "short_textulszdho2", "1.9 Padrões de armazenagem"),
    ("single_selectb1lu8ke", "short_text3gg9nxq7", "1.10 Sem véu de noiva"),
    ("single_select84pg397", "short_textbh990xjj", "1.11 Materiais identificados"),
    ("single_selects795zf4", "short_textmtqmrzhm", "1.12 Pallets estáveis"),
    ("single_selectg5czp8q", "short_textzh75khz4", "1.13 Empilhamento máximo"),
    ("single_select77eg2wo", "short_textrqpcwl68", "1.14 Equipamentos aptos"),
    ("single_select1cxwpcz", "short_textv0f5f0l9", "1.15 Iluminação adequada"),
    ("single_selectncas1mn", "short_text5zjgi84c", "1.16 Estruturas conservadas"),
    ("single_selectmyaxvmy", "short_text46tsfdmh", "1.17 Pallets sem danos"),
    ("single_selectxmd6rd6", "short_textvpijcvod", "1.18 Sem vazamentos"),
    ("single_selectu07dk8i", "short_texty5urc5jw", "1.19 Sem indícios de pragas"),
    ("single_selectelyu5rg", "short_textbmx86x3z", "1.20 Sem riscos de acidente"),
]
COL_AVALIADOR = "short_text"
COL_DATA = "datentdol7ba"
COL_AREA = "single_selectqljsr7q"
COL_OBS_GERAL = "short_textna3vmk0s"
COL_FOTOS = "filezjpc600m"

COLS = [COL_AVALIADOR, COL_DATA, COL_AREA, COL_OBS_GERAL, COL_FOTOS]
for s, o, _ in ITENS:
    COLS += [s, o]

QUERY_ITENS = """
query ($board: [ID!], $cols: [String!], $cursor: String) {
  boards(ids: $board) {
    items_page(limit: 200, cursor: $cursor) {
      cursor
      items {
        id
        created_at
        column_values(ids: $cols) { id text }
        subitems {
          id name
          column_values(ids: ["color_mm4bdvs9","color_mm4ba8ra","color_mm4bnyy1","date0"]) { id text }
        }
      }
    }
  }
}
"""
QUERY_NEXT = """
query ($cursor: String!, $cols: [String!]) {
  next_items_page(limit: 200, cursor: $cursor) {
    cursor
    items {
      id
      created_at
      column_values(ids: $cols) { id text }
      subitems {
        id name
        column_values(ids: ["color_mm4bdvs9","color_mm4ba8ra","color_mm4bnyy1","date0"]) { id text }
      }
    }
  }
}
"""


def gql(query, variables):
    headers = {"API-Version": "2024-10"}
    token = os.environ.get("MONDAY_TOKEN")
    if token:
        headers["Authorization"] = token
    r = requests.post(API, json={"query": query, "variables": variables}, headers=headers, timeout=60)
    r.raise_for_status()
    body = r.json()
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]


def codigo(texto):
    t = (texto or "").lower()
    if "não atende" in t or "nao atende" in t:
        return "N"
    if "atende" in t:
        return "A"
    if "aplic" in t:
        return "X"
    return "-"


def converter(item):
    cv = {c["id"]: (c["text"] or "").strip() for c in item["column_values"]}
    data = cv.get(COL_DATA, "")
    if not data:  # sem data no formulário: usa a criação, em horário de Brasília
        criado = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
        data = (criado - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M")
    respostas = "".join(codigo(cv.get(s)) for s, _, _ in ITENS)
    obs = {}
    for i, (_, o, _) in enumerate(ITENS):
        if cv.get(o):
            obs[str(i)] = cv[o]
    fotos = [u for u in cv.get(COL_FOTOS, "").split(",") if u.strip()]
    nc = []
    for s in item.get("subitems") or []:
        sv = {c["id"]: (c["text"] or "") for c in s["column_values"]}
        nc.append({
            "n": s["name"],
            "item": sv.get("color_mm4bdvs9", ""),
            "grav": sv.get("color_mm4ba8ra", ""),
            "sit": sv.get("color_mm4bnyy1", ""),
            "prazo": sv.get("date0", ""),
        })
    reg = {
        "id": item["id"],
        "d": data[:16],
        "a": cv.get(COL_AVALIADOR, "") or "Sem nome",
        "z": cv.get(COL_AREA, "") or "Sem área",
        "r": respostas,
    }
    if obs:
        reg["o"] = obs
    if cv.get(COL_OBS_GERAL):
        reg["g"] = cv[COL_OBS_GERAL]
    if fotos:
        reg["f"] = len(fotos)
    if nc:
        reg["nc"] = nc
    return reg


def main():
    itens = []
    data = gql(QUERY_ITENS, {"board": [BOARD_ID], "cols": COLS})
    page = data["boards"][0]["items_page"]
    itens += page["items"]
    cursor = page["cursor"]
    while cursor:
        page = gql(QUERY_NEXT, {"cursor": cursor, "cols": COLS})["next_items_page"]
        itens += page["items"]
        cursor = page["cursor"]
    avaliacoes = sorted((converter(i) for i in itens), key=lambda r: r["d"])
    saida = {
        "atualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "board": BOARD_ID,
        "itens": [rot for _, _, rot in ITENS],
        "avaliacoes": avaliacoes,
    }
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(avaliacoes)} avaliações gravadas em {SAIDA}", file=sys.stderr)


if __name__ == "__main__":
    main()
