import streamlit as st

st.set_page_config(
    page_title="Calculadora de Estoque Diário",
    page_icon="🌾",
    layout="centered"
)

st.title("🌾 Calculadora de Estoque Diário")
st.write("Preencha os dados do silo para calcular o estoque.")

SILOS = [
    "Silos KW 01-08",
    "Silos KW 09-12",
    "Silos Pagé",
    "Silos Expurgos",
    "Silos Pulmão 01-04",
    "Silos Pulmão 05",
    "Silos Pulmão Pagé"
]

def ajuste_interno(tipo, valor, grupo):
    if tipo == "Cupim inteiro":
        return -2.2 if grupo == "KW" else (-2.5 if grupo == "Pagé" else -1.0)
    if tipo == "Funil inteiro":
        return 2.4 if grupo == "KW" else (2.8 if grupo == "Pagé" else 1.0)
    if tipo == "Cupim quebrado":
        return -abs(valor)
    if tipo == "Funil quebrado":
        return abs(valor)
    return 0.0

def calcular(d):
    silo = d["silo"]

    if silo in ("Silos KW 01-08", "Silos KW 09-12"):
        if d["situacao"] == "Paleada":
            chapas = 20 - d["chapas_paleadas"]
            sacos = chapas * 500
            return chapas, sacos, "Sacos"

        if d["situacao"] == "Bocas furadas":
            sacos = 18000 - ((d["bocas"] - 1) * 1200)
            return None, sacos, "Sacos"

        media = sum(d["cantos"]) / 4
        ajuste = ajuste_interno(d["ajuste"], d["valor_ajuste"], "KW")
        referencia = 22 if silo == "Silos KW 01-08" else 23
        chapas = abs(media + ajuste - referencia)
        return chapas, chapas * 3014, "Sacos"

    if silo == "Silos Pagé":
        if d["situacao"] == "Paleada":
            chapas = 24 - d["chapas_paleadas"]
            return chapas, chapas * 680, "Sacos"

        if d["situacao"] == "Bocas furadas":
            sacos = 30000 - ((d["bocas"] - 1) * 1500)
            return None, sacos, "Sacos"

        media = sum(d["cantos"]) / 4
        ajuste = ajuste_interno(d["ajuste"], d["valor_ajuste"], "Pagé")
        chapas = abs(media + ajuste - 22)
        return chapas, chapas * 4351, "Sacos"

    configuracoes = {
        "Silos Expurgos": (12, 478, 575),
        "Silos Pulmão 01-04": (8, 249, 248),
        "Silos Pulmão 05": (7, 269, 268),
        "Silos Pulmão Pagé": (12, 482, 632)
    }

    referencia, fator, adicional = configuracoes[silo]
    media = sum(d["cantos"]) / 2
    ajuste = ajuste_interno(d["ajuste"], d["valor_ajuste"], "Outros")
    chapas = abs(media + ajuste - referencia)
    base = chapas * fator + adicional

    multiplicadores = {
        "Arroz em casca": 1.0,
        "Arroz esbramado": 1.3,
        "Arroz beneficiado": 1.333
    }
    sacos = base * multiplicadores[d["tipo_arroz"]]
    return chapas, sacos, "Sacos"

if "historico" not in st.session_state:
    st.session_state.historico = []

if "ultimo_resultado" not in st.session_state:
    st.session_state.ultimo_resultado = None

silo = st.selectbox("1. Selecione o tipo de silo", SILOS)

dados = {"silo": silo}

if silo.startswith("Silos KW") or silo == "Silos Pagé":
    st.subheader("2. Situação do silo")
    situacao = st.radio(
        "Como está o silo?",
        ["Paleada", "Bocas furadas", "Nenhuma das opções"],
        horizontal=False
    )
    dados["situacao"] = situacao

    if situacao == "Paleada":
        limite = 24 if silo == "Silos Pagé" else 20
        chapas = st.number_input(
            f"Quantidade de chapas paleadas (de 0 a {limite})",
            min_value=0,
            max_value=limite,
            step=1
        )
        dados["chapas_paleadas"] = chapas

    elif situacao == "Bocas furadas":
        bocas = st.number_input(
            "Quantidade de bocas furadas",
            min_value=1,
            step=1,
            value=1
        )
        dados["bocas"] = bocas

    else:
        st.subheader("3. Medições dos quatro cantos")
        cantos = []
        for i in range(4):
            cantos.append(
                st.number_input(
                    f"Canto {i + 1}",
                    min_value=0.0,
                    step=0.1,
                    key=f"canto_{i}"
                )
            )
        dados["cantos"] = cantos

        grupo = "Pagé" if silo == "Silos Pagé" else "KW"
        opcoes = [
            "Nenhuma",
            "Cupim inteiro",
            "Cupim quebrado",
            "Funil quebrado",
            "Funil inteiro"
        ]
        ajuste = st.selectbox("Ajuste interno", opcoes)
        dados["ajuste"] = ajuste
        dados["valor_ajuste"] = 0.0

        if ajuste in ("Cupim quebrado", "Funil quebrado"):
            dados["valor_ajuste"] = st.number_input(
                "Valor do ajuste em chapas",
                min_value=0.0,
                step=0.1
            )

else:
    st.subheader("2. Medições dos dois cantos")
    cantos = []
    for i in range(2):
        cantos.append(
            st.number_input(
                f"Canto {i + 1}",
                min_value=0.0,
                step=0.1,
                key=f"canto_{i}"
            )
        )
    dados["cantos"] = cantos

    ajuste = st.selectbox(
        "Ajuste interno",
        [
            "Nenhuma",
            "Cupim inteiro",
            "Cupim quebrado",
            "Funil quebrado",
            "Funil inteiro"
        ]
    )
    dados["ajuste"] = ajuste
    dados["valor_ajuste"] = 0.0

    if ajuste in ("Cupim quebrado", "Funil quebrado"):
        dados["valor_ajuste"] = st.number_input(
            "Valor do ajuste em chapas",
            min_value=0.0,
            step=0.1
        )

    dados["tipo_arroz"] = st.selectbox(
        "Tipo de arroz",
        [
            "Arroz em casca",
            "Arroz esbramado",
            "Arroz beneficiado"
        ]
    )

st.divider()

if st.button("🧮 CALCULAR ESTOQUE", type="primary", use_container_width=True):
    chapas, sacos, unidade = calcular(dados)

    resultado = {
        "Silo": silo,
        "Chapas": chapas,
        "Estoque": sacos
    }

    st.session_state.ultimo_resultado = resultado
    st.session_state.historico.append(resultado)

if st.session_state.ultimo_resultado:
    resultado = st.session_state.ultimo_resultado

    st.subheader("📊 Resultado do cálculo")
    st.success(f"Silo: {resultado['Silo']}")

    if resultado["Chapas"] is not None:
        st.metric("Chapas com arroz", f"{resultado['Chapas']:.2f}")

    st.metric("Estoque estimado", f"{resultado['Estoque']:,.2f} sacos")

if st.session_state.historico:
    st.divider()
    st.subheader("📋 Histórico de cálculos")
    st.dataframe(
        st.session_state.historico,
        use_container_width=True
    )

    if st.button("Limpar histórico"):
        st.session_state.historico = []
        st.session_state.ultimo_resultado = None
        st.rerun()
