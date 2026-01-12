import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_gsheets import GSheetsConnection

# Configuração da Página
st.set_page_config(page_title="Gerente de Rua - Ordem de Serviço", page_icon="🔧")

st.title("🔧 Nova Ordem de Serviço (OS)")
st.markdown("Preencha os dados abaixo para registrar o serviço realizado.")

# 1. Estabelecer Conexão com o Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# Ler dados existentes (para garantir que não vamos sobrescrever tudo, apenas adicionar)
data_existente = conn.read(worksheet="Dados", usecols=list(range(7)), ttl=5)
# ttl=5 garante que os dados não fiquem velhos no cache (atualiza a cada 5s)

# 2. O Formulário de Entrada (st.form)
with st.form(key="form_os"):
    col1, col2 = st.columns(2)
    
    with col1:
        data_servico = st.date_input("Data do Serviço", datetime.now())
        cliente = st.text_input("Nome do Cliente")
        tecnico = st.selectbox("Técnico Responsável", ["João", "Maria", "Carlos", "Ana"])
    
    with col2:
        tipo_servico = st.selectbox("Tipo de Serviço", ["Instalação", "Manutenção", "Visita Técnica", "Orçamento"])
        valor = st.number_input("Valor do Serviço (R$)", min_value=0.0, format="%.2f")
        pagamento = st.selectbox("Forma de Pagamento", ["Pix", "Cartão Crédito", "Dinheiro", "Boleto"])
    
    status = st.radio("Status do Serviço", ["Concluído", "Pendente", "Cancelado"], horizontal=True)
    
    # Botão de Envio
    submit_button = st.form_submit_button(label="✅ Finalizar e Salvar OS")

# 3. Lógica de Salvamento
if submit_button:
    # Verificação básica se preencheu o nome
    if not cliente:
        st.warning("Por favor, preencha o nome do cliente.")
        st.stop()
    
    # Criar um novo DataFrame com a linha nova
    nova_os = pd.DataFrame(
        [
            {
                "Data": data_servico.strftime("%Y-%m-%d"),
                "Cliente": cliente,
                "Tipo de Serviço": tipo_servico,
                "Valor": valor,
                "Forma Pagamento": pagamento,
                "Status": status,
                "Técnico": tecnico,
            }
        ]
    )
    
    # Juntar o antigo com o novo
    df_atualizado = pd.concat([data_existente, nova_os], ignore_index=True)
    
    # Atualizar a planilha no Google
    try:
        conn.update(worksheet="Dados", data=df_atualizado)
        st.success("Ordem de Serviço salva com sucesso no Google Sheets!")
        st.balloons() # Um efeito visual para dar satisfação ao usuário
        
    except Exception as e:
        st.error(f"Erro ao salvar: {e}")

# 4. (Opcional) Mostrar as últimas OS lançadas para conferência
st.divider()
st.subheader("📋 Histórico Recente")
st.dataframe(data_existente.tail(5)) # Mostra as últimas 5 linhas