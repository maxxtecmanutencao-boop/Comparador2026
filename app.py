import streamlit as st
import pandas as pd

# Configuração da página com tema Dark/Tecnológico
st.set_page_config(
    page_title="Analisador de Dados Duplicados",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS Personalizado para visual tecnológico
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #4e5d6e;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: transparent;
        color: #555;
        text-align: center;
        padding: 10px;
        font-size: 12px;
        letter-spacing: 1px;
    }
    h1, h2, h3 {
        color: #00d4ff;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    .stButton>button {
        width: 100%;
        background-color: #00d4ff;
        color: black;
        font-weight: bold;
        border-radius: 5px;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #008fb3;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

def clean_data(df):
    return df.astype(str).apply(lambda x: x.str.strip()).replace(['nan', 'None', 'NaN', ''], pd.NA)

def load_file(uploaded_file):
    try:
        if uploaded_file.name.endswith('.xlsx'):
            return pd.read_excel(uploaded_file, dtype=str)
        else:
            return pd.read_csv(uploaded_file, dtype=str)
    except Exception as e:
        st.error(f"Erro ao carregar: {e}")
        return None

# Título Principal
st.title("🚀 Analisador de Dados Duplicados")
st.markdown("---")

# Área de Upload com visual em colunas
with st.container():
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📂 Planilha Origem")
        file1 = st.file_uploader("Arraste ou selecione o arquivo 1", type=['xlsx', 'csv'], key="u1")
    with col2:
        st.markdown("### 📂 Planilha Destino")
        file2 = st.file_uploader("Arraste ou selecione o arquivo 2", type=['xlsx', 'csv'], key="u2")

if file1 and file2:
    df1 = load_file(file1)
    df2 = load_file(file2)

    if df1 is not None and df2 is not None:
        st.markdown("### ⚙️ Configurações de Análise")
        
        c_cfg1, c_cfg2, c_cfg3 = st.columns([1, 1, 2])
        
        with c_cfg1:
            col_choice1 = st.selectbox("Coluna na Planilha 1", df1.columns)
        with c_cfg2:
            col_choice2 = st.selectbox("Coluna na Planilha 2", df2.columns)
        with c_cfg3:
            search_value = st.text_input("🔍 Valor Específico (Opcional)", placeholder="Ex: 9202793806")

        if st.button("INICIAR PROCESSAMENTO"):
            with st.spinner('Analisando dados...'):
                df1_clean = clean_data(df1).dropna(subset=[col_choice1])
                df2_clean = clean_data(df2).dropna(subset=[col_choice2])

                if search_value.strip():
                    # BUSCA ESPECÍFICA
                    count1 = (df1_clean[col_choice1] == search_value).sum()
                    count2 = (df2_clean[col_choice2] == search_value).sum()

                    st.markdown(f"#### 🎯 Resultado para o valor: `{search_value}`")
                    m1, m2 = st.columns(2)
                    m1.metric("Ocorrências na P1", count1)
                    m2.metric("Ocorrências na P2", count2)

                    if count1 > 0 or count2 > 0:
                        tab1, tab2 = st.tabs(["Visualizar na P1", "Visualizar na P2"])
                        with tab1:
                            if count1 > 0: st.dataframe(df1_clean[df1_clean[col_choice1] == search_value], use_container_width=True)
                            else: st.info("Não encontrado na Planilha 1")
                        with tab2:
                            if count2 > 0: st.dataframe(df2_clean[df2_clean[col_choice2] == search_value], use_container_width=True)
                            else: st.info("Não encontrado na Planilha 2")
                    else:
                        st.warning("Valor não encontrado em nenhuma das bases.")

                else:
                    # COMPARAÇÃO GERAL
                    v1 = df1_clean[col_choice1]
                    v2 = df2_clean[col_choice2]
                    matches = set(v1).intersection(set(v2))

                    if matches:
                        st.success(f"✅ Foram identificados {len(matches)} valores duplicados entre as bases.")
                        
                        m1, m2, m3 = st.columns(3)
                        m1.metric("Total Duplicados", len(matches))
                        m2.metric("Total Linhas P1", v1[v1.isin(matches)].count())
                        m3.metric("Total Linhas P2", v2[v2.isin(matches)].count())

                        # Merge para linhas 100% idênticas
                        df2_to_merge = df2_clean.rename(columns={col_choice2: col_choice1})
                        linhas_identicas = pd.merge(df1_clean, df2_to_merge, how='inner')

                        st.markdown("### 📋 Relatório de Linhas 100% Idênticas")
                        if not linhas_identicas.empty:
                            st.dataframe(linhas_identicas, use_container_width=True)
                        else:
                            st.warning("Os valores existem em ambas, mas as informações complementares das linhas divergem.")
                    else:
                        st.error("Nenhuma duplicidade encontrada entre as colunas selecionadas.")

# Rodapé Discreto
st.markdown("""
    <div class="footer">
        Desenvolvido por Djalma A Barbosa. 2026. Direitos Reservados.
    </div>
    """, unsafe_allow_html=True)