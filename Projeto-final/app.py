"""
Interface da fila priorizada (Projeto 05 · Green Belt)

Como rodar (na pasta do projeto, com o .venv ativado):
    pip install streamlit
    streamlit run app.py

O app usa as funções do Projeto05.py sem alterar nada nele:
calculaScore() monta a fila e geraMotivo() escreve a frase com o Gemini.
"""

import csv
import html
import io
import json

import streamlit as st

st.set_page_config(
    page_title="Fila priorizada · Escola New Tech",
    page_icon="📋",
    layout="wide",
)

# Projeto05 encerra o programa (sys.exit) se não achar a GEMINI_API_KEY.
# Aqui a mensagem aparece na tela em vez de derrubar o app.
try:
    import Projeto05 as P
except SystemExit as erro:
    st.error(str(erro))
    st.stop()


# Nota máxima possível: "lead novo" e "aguardando retorno" nunca pontuam juntos
# (um exige nunca ter sido contatado, o outro exige contato), então entra só o maior.
NOTA_MAXIMA = (
    P.CRITERIO_01
    + max(P.CRITERIO_02, P.CRITERIO_03)
    + P.CRITERIO_04
    + max(P.CRITERIO_05, P.CRITERIO_06, P.CRITERIO_07, P.CRITERIO_08)
)



def mostra(trecho_html):
    # junta as linhas sem recuo: no Markdown, linha em branco ou recuo de 4 espaços
    # dentro do HTML faria o resto do bloco aparecer como código
    st.markdown("".join(linha.strip() for linha in trecho_html.splitlines()), unsafe_allow_html=True)


# ---------------------------------------------------------------- estilo
st.markdown(
    """
<style>
  .block-container {padding-top: 2rem; max-width: 1200px;}

  .hero {
    background: linear-gradient(120deg, #0f2a44 0%, #1d4e6e 60%, #23708a 100%);
    border-radius: 18px; padding: 28px 32px; color: #ffffff; margin-bottom: 22px;
  }
  .hero h1 {font-size: 1.9rem; margin: 0 0 6px 0; color: #ffffff; font-weight: 700;}
  .hero p {margin: 0; color: #cfe3ef; font-size: 0.98rem;}
  .hero .ref {
    display: inline-block; margin-top: 14px; padding: 5px 12px; border-radius: 999px;
    background: rgba(255,255,255,0.14); color: #ffffff; font-size: 0.85rem;
  }

  .metricas {display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 22px;}
  .metrica {
    background: #ffffff; border: 1px solid #e3e8ef; border-radius: 14px; padding: 16px 18px;
  }
  .metrica .rotulo {font-size: 0.8rem; color: #5b6b7d; text-transform: uppercase; letter-spacing: .04em;}
  .metrica .valor {font-size: 1.9rem; font-weight: 700; color: #0f2a44; line-height: 1.2;}
  .metrica.alerta .valor {color: #b45309;}
  .metrica.fora .valor {color: #9f1239;}

  .card {
    display: flex; gap: 18px; background: #ffffff; border: 1px solid #e3e8ef;
    border-left: 6px solid #23708a; border-radius: 14px; padding: 16px 20px; margin-bottom: 12px;
  }
  .card.recuperar {border-left-color: #d97706;}
  .pos {
    min-width: 46px; height: 46px; border-radius: 12px; background: #eef5f9; color: #0f2a44;
    display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.05rem;
  }
  .corpo {flex: 1; min-width: 0;}
  .topo {display: flex; align-items: center; gap: 10px; flex-wrap: wrap;}
  .lead {font-weight: 700; font-size: 1.05rem; color: #0f2a44;}
  .selo {
    font-size: 0.75rem; padding: 3px 9px; border-radius: 999px; font-weight: 600;
    background: #fef3c7; color: #92400e; border: 1px solid #fcd34d;
  }
  .dias {font-size: 0.82rem; color: #5b6b7d;}
  .nota {margin-left: auto; font-weight: 700; color: #0f2a44; font-size: 1.05rem;}
  .nota small {color: #5b6b7d; font-weight: 500;}
  .barra {height: 7px; background: #eef1f5; border-radius: 999px; margin: 10px 0 12px 0; overflow: hidden;}
  .barra div {height: 100%; background: linear-gradient(90deg, #23708a, #3aa3b5); border-radius: 999px;}
  .card.recuperar .barra div {background: linear-gradient(90deg, #d97706, #f59e0b);}
  .motivo {color: #1f2d3d; font-size: 0.97rem; line-height: 1.5;}
  .motivo.indisponivel {color: #9f1239; font-style: italic;}
  .motivo.desligado {color: #8a97a6; font-style: italic;}
  .chips {display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px;}
  .chip {
    font-size: 0.78rem; padding: 4px 10px; border-radius: 999px;
    background: #f1f5f9; color: #334155; border: 1px solid #e2e8f0;
  }
  .chip b {color: #0f2a44;}

  .fora-item {
    display: flex; justify-content: space-between; align-items: center;
    background: #fff1f2; border: 1px solid #fecdd3; border-radius: 12px;
    padding: 12px 18px; margin-bottom: 10px; color: #881337;
  }
  .fora-item b {color: #4c0519;}

  .vazio {
    text-align: center; padding: 60px 20px; border: 2px dashed #d5dde6;
    border-radius: 18px; color: #5b6b7d; background: #fafcfd;
  }
  .vazio h3 {color: #0f2a44; margin-bottom: 6px;}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- barra lateral
with st.sidebar:
    st.header("Configuração")

    data_ref = st.date_input(
        "Data de referência",
        value=P.DATA_REFERENCIA,
        format="DD/MM/YYYY",
        help="O golden set usa 14/12/2026.",
    )

    usar_gemini = st.toggle(
        "Gerar motivo com o Gemini",
        value=True,
        help="Desligado, a fila é montada sem chamar a API (não gasta cota).",
    )

    st.divider()
    montar = st.button("Montar fila", type="primary", use_container_width=True)

    st.caption(f"Modelo: `{P.MODELO}`")
    st.caption(f"Nota máxima possível: {NOTA_MAXIMA} pts")


# ---------------------------------------------------------------- cabeçalho
mostra(
    f"""
<div class="hero">
  <h1>Fila priorizada de leads</h1>
  <p>Escola New Tech · A nota e a ordem vêm do cálculo em Python; o Gemini só escreve o motivo.</p>
  <span class="ref">Data de referência: {data_ref.strftime("%d/%m/%Y")}</span>
</div>
""",
)


# ---------------------------------------------------------------- montar a fila
if "cache_motivos" not in st.session_state:
    # guarda os motivos já gerados para não chamar a API de novo sem necessidade
    st.session_state["cache_motivos"] = {}

if montar:
    # o calculaScore lê DATA_REFERENCIA do módulo na hora em que roda
    P.DATA_REFERENCIA = data_ref

    catalogo = P.criaCatalogo()
    leads = P.normalizaDados()
    notas, nao_consentidos = P.calculaScore(leads, catalogo)

    if usar_gemini:
        progresso = st.progress(0.0, text="Gerando motivos com o Gemini...")
        for i, nota in enumerate(notas, start=1):
            chave = json.dumps([nota["lead_id"], nota["criterios"]], ensure_ascii=False)
            if chave not in st.session_state["cache_motivos"]:
                st.session_state["cache_motivos"][chave] = P.geraMotivo(nota)
            nota["motivo"] = st.session_state["cache_motivos"][chave]
            progresso.progress(i / len(notas), text=f"Gerando motivos... {i}/{len(notas)} ({nota['lead_id']})")
        progresso.empty()
    else:
        for nota in notas:
            nota["motivo"] = None

    st.session_state["resultado"] = {
        "notas": notas,
        "fora": nao_consentidos,
        "data_ref": data_ref,
    }


# ---------------------------------------------------------------- tela vazia
resultado = st.session_state.get("resultado")

if resultado is None:
    mostra(
        """
<div class="vazio">
  <h3>Nenhuma fila montada ainda</h3>
  <p>Escolha as opções na barra lateral e clique em <b>Montar fila</b>.</p>
</div>
""",
    )
    st.stop()

notas = resultado["notas"]
fora = resultado["fora"]

if resultado["data_ref"] != data_ref:
    st.info("A data de referência mudou. Clique em **Montar fila** para recalcular.")


# ---------------------------------------------------------------- métricas
qtd_recuperar = sum(1 for n in notas if n["recuperar-flag"])
maior_nota = max((n["nota"] for n in notas), default=0)

mostra(
    f"""
<div class="metricas">
  <div class="metrica"><div class="rotulo">Na fila</div><div class="valor">{len(notas)}</div></div>
  <div class="metrica alerta"><div class="rotulo">Marcados recuperar</div><div class="valor">{qtd_recuperar}</div></div>
  <div class="metrica fora"><div class="rotulo">Fora da fila</div><div class="valor">{len(fora)}</div></div>
  <div class="metrica"><div class="rotulo">Maior nota</div><div class="valor">{maior_nota}</div></div>
</div>
""",
)


# ---------------------------------------------------------------- abas
aba_fila, aba_fora = st.tabs([f"Fila ({len(notas)})", f"Fora da fila ({len(fora)})"])

with aba_fila:
    col_busca, col_filtro, col_baixar = st.columns([2, 1.2, 1])
    with col_busca:
        busca = st.text_input("Buscar lead", placeholder="Ex.: L018", label_visibility="collapsed")
    with col_filtro:
        so_recuperar = st.checkbox("Só marcados recuperar")

    # CSV para baixar a fila inteira
    buffer = io.StringIO()
    escritor = csv.writer(buffer)
    escritor.writerow(["posicao", "lead_id", "nota", "recuperar", "dias_sem_contato", "motivo"])
    for posicao, n in enumerate(notas, start=1):
        escritor.writerow([posicao, n["lead_id"], n["nota"], n["recuperar-flag"], n["dias_sem_contato"], n["motivo"] or ""])
    with col_baixar:
        st.download_button(
            "Baixar CSV",
            data=buffer.getvalue().encode("utf-8-sig"),
            file_name="fila_priorizada.csv",
            mime="text/csv",
            use_container_width=True,
        )

    mostrados = 0
    for posicao, n in enumerate(notas, start=1):
        if busca and busca.strip().upper() not in n["lead_id"].upper():
            continue
        if so_recuperar and not n["recuperar-flag"]:
            continue
        mostrados += 1

        classe_card = "card recuperar" if n["recuperar-flag"] else "card"
        selo = '<span class="selo">recuperar</span>' if n["recuperar-flag"] else ""
        largura = round(100 * n["nota"] / NOTA_MAXIMA) if NOTA_MAXIMA else 0

        # html.escape: o texto do modelo é dado, nunca vira código na página
        if n["motivo"] is None:
            motivo_html = '<div class="motivo desligado">Motivo não gerado (Gemini desligado).</div>'
        elif n["motivo"] == "Motivo indisponível":
            motivo_html = '<div class="motivo indisponivel">Motivo indisponível: a chamada ao Gemini falhou.</div>'
        else:
            motivo_html = f'<div class="motivo">{html.escape(n["motivo"])}</div>'

        chips = "".join(
            f'<span class="chip">{html.escape(c["criterio"])} · <b>{c["pontos"]}</b></span>'
            for c in n["criterios"]
        ) or '<span class="chip">nenhum critério pontuou</span>'

        mostra(
            f"""
<div class="{classe_card}">
  <div class="pos">{posicao}</div>
  <div class="corpo">
    <div class="topo">
      <span class="lead">{html.escape(n["lead_id"])}</span>
      {selo}
      <span class="dias">{n["dias_sem_contato"]} dias sem contato</span>
      <span class="nota">{n["nota"]} <small>pts</small></span>
    </div>
    <div class="barra"><div style="width:{largura}%"></div></div>
    {motivo_html}
    <div class="chips">{chips}</div>
  </div>
</div>
""",
        )

    if mostrados == 0:
        st.info("Nenhum lead com esse filtro.")

with aba_fora:
    if not fora:
        st.success("Todos os leads têm consentimento para contato.")
    for item in fora:
        mostra(
            f"""
<div class="fora-item">
  <span><b>{html.escape(item["lead_id"])}</b></span>
  <span>sem consentimento para contato</span>
</div>
""",
        )
