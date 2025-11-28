import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. Configuração da Página
st.set_page_config(
    page_title="Dashboard de RH",
    page_icon="👥",
    layout="wide"
)

# 2. Função para gerar dados fictícios (para teste)
@st.cache_data
def carregar_dados_ficticios():
    np.random.seed(42)
    tamanho = 200 # Número de funcionários
    departamentos = ['Vendas', 'TI', 'RH', 'Marketing', 'Operações', 'Financeiro']
    cargos = ['Júnior', 'Pleno', 'Sênior', 'Gerente']
    
    dados = {
        'ID': range(1, tamanho + 1),
        'Departamento': np.random.choice(departamentos, tamanho),
        'Cargo': np.random.choice(cargos, tamanho, p=[0.4, 0.3, 0.2, 0.1]),
        'Salario': np.random.randint(3000, 25000, tamanho),
        'Performance': np.random.randint(1, 6, tamanho), # Nota de 1 a 5
        'Tempo_Casa_Anos': np.random.randint(1, 15, tamanho),
        'Satisfacao': np.random.randint(1, 11, tamanho) # eNPS (1-10)
    }
    
    df = pd.DataFrame(dados)
    return df

# Carregar dados
df = carregar_dados_ficticios()

# 3. Sidebar (Barra Lateral) com Filtros
st.sidebar.header("Filtros")
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=100)

depto_filtro = st.sidebar.multiselect(
    "Selecione o Departamento:",
    options=df["Departamento"].unique(),
    default=df["Departamento"].unique()
)

cargo_filtro = st.sidebar.multiselect(
    "Selecione o Nível do Cargo:",
    options=df["Cargo"].unique(),
    default=df["Cargo"].unique()
)

# Aplicar filtros ao DataFrame
df_filtrado = df.query(
    "Departamento == @depto_filtro & Cargo == @cargo_filtro"
)

# 4. Título e KPIs (Indicadores Principais)
st.title("📊 Dashboard de People Analytics")
st.markdown("---")

# Cálculo de métricas
total_colaboradores = len(df_filtrado)
media_salarial = df_filtrado["Salario"].mean()
media_satisfacao = df_filtrado["Satisfacao"].mean()
turnover_risco = len(df_filtrado[df_filtrado['Satisfacao'] < 5]) # Exemplo simples

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Colaboradores", total_colaboradores)

with col2:
    st.metric("Salário Médio", f"R$ {media_salarial:,.2f}")

with col3:
    st.metric("Média Satisfação (eNPS)", f"{media_satisfacao:.1f}/10")

with col4:
    st.metric("Em Risco (Satisfação Baixa)", turnover_risco, delta="- Risco", delta_color="inverse")

st.markdown("---")

# 5. Gráficos (Layout em Colunas)

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Distribuição por Departamento")
    fig_dept = px.pie(df_filtrado, names='Departamento', title='Headcount por Área', hole=0.4)
    st.plotly_chart(fig_dept, use_container_width=True)

with col_graf2:
    st.subheader("Salário Médio por Cargo")
    # Agrupando dados para o gráfico
    df_salario = df_filtrado.groupby('Cargo')['Salario'].mean().reset_index().sort_values('Salario')
    fig_salario = px.bar(df_salario, x='Cargo', y='Salario', text_auto='.2s', color='Salario', title='Média Salarial por Senioridade')
    st.plotly_chart(fig_salario, use_container_width=True)

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    st.subheader("Performance vs Salário")
    fig_scatter = px.scatter(df_filtrado, x='Tempo_Casa_Anos', y='Salario', color='Departamento', size='Performance', hover_data=['Cargo'], title='Dispersão: Tempo de Casa x Salário')
    st.plotly_chart(fig_scatter, use_container_width=True)

with col_graf4:
    st.subheader("Distribuição de Performance")
    fig_hist = px.histogram(df_filtrado, x="Performance", nbins=5, title="Histograma de Avaliação de Desempenho")
    st.plotly_chart(fig_hist, use_container_width=True)

# 6. Tabela de Dados Detalhada
st.markdown("---")
st.subheader("📂 Base de Dados Detalhada")
with st.expander("Visualizar dados brutos"):
    st.dataframe(df_filtrado, use_container_width=True)