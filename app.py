import streamlit as st
from datetime import date, datetime
import hashlib
import re # Usado para validação de formato de e-mail
import pandas as pd # Necessário para o Dashboard

# --- CAMADA DE SERVIÇOS E DADOS (AuthService) ---

class AuthService:
    """Gerencia a autenticação e o banco de dados de usuários (simulado)."""
    
    def __init__(self):
        '''
        Função Autentica e controla a navegação.
        '''
        # Inicializa o estado de sessão para controlar a autenticação e navegação
        if 'logged_in' not in st.session_state:
            st.session_state.logged_in = False
        if 'username' not in st.session_state:
            st.session_state.username = None
        if 'page' not in st.session_state:
            st.session_state.page = 'login'
        # SIMULAÇÃO DE BANCO DE DADOS: {email: {'name': nome, 'password_hash': hash}}
        if 'user_db' not in st.session_state:
            st.session_state.user_db = {} 
        # SIMULAÇÃO DE BANCO DE DADOS DE RECLAMAÇÕES (Para o Dashboard)
        if 'reclamacoes_db' not in st.session_state:
            st.session_state.reclamacoes_db = [] 


    def hash_password(self, password):
        """Gera um hash simples da senha para simulação de segurança."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_email(self, email):
        """Valida o formato do e-mail usando regex."""
        return re.match(r"[^@]+@[^@]+\.[^@]+", email)

    def signup(self, name, email, password):
        """Cadastra um novo usuário."""
        if not self.validate_email(email):
            st.error("Por favor, insira um e-mail válido.")
            return False
            
        if email in st.session_state.user_db:
            st.error("Este e-mail já está cadastrado.")
            return False
        
        st.session_state.user_db[email] = {
            'name': name,
            'password_hash': self.hash_password(password)
        }
        st.success("Cadastro realizado com sucesso! Faça o login.")
        st.session_state.page = 'login'
        st.rerun()
        return True

    def login(self, email, password):
        """Autentica um usuário."""
        if email not in st.session_state.user_db:
            st.error("E-mail não encontrado ou não cadastrado.")
            return False
        
        stored_hash = st.session_state.user_db.get(email, {}).get('password_hash')
        input_hash = self.hash_password(password)
        
        if stored_hash == input_hash:
            st.session_state.logged_in = True
            st.session_state.username = st.session_state.user_db[email]['name']
            st.session_state.page = 'app'
            st.success(f"Bem-vindo(a), {st.session_state.username}!")
            st.rerun()
        else:
            st.error("Senha incorreta.")
            st.session_state.logged_in = False

    def logout(self):
        """Desconecta o usuário."""
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.page = 'login'
        st.rerun()

# Inicializa o serviço de autenticação
AUTH_SERVICE = AuthService()


# --- CAMADA DE VISUALIZAÇÃO (VIEWS) ---

def show_login_signup():
    """Exibe a tela de Login ou Cadastro."""
    # Título estilizado para autenticação
    st.markdown("<h1 style='text-align: center; color: #0077B6;'>🚌 ReclameBus | Autenticação</h1>", unsafe_allow_html=True)
    
    if st.session_state.page == 'login':
        st.subheader("Fazer Login")
        with st.form("login_form"):
            login_email = st.text_input("E-mail", key="login_email")
            login_password = st.text_input("Senha", type="password", key="login_password")
            login_submitted = st.form_submit_button("Entrar")
            
            if login_submitted and login_email and login_password:
                AUTH_SERVICE.login(login_email, login_password)
                
        if st.button("Não tem conta? Cadastre-se"):
            st.session_state.page = 'signup'
            st.rerun()

    elif st.session_state.page == 'signup':
        st.subheader("Criar Nova Conta")
        with st.form("signup_form"):
            signup_name = st.text_input("Nome Completo", key="signup_name")
            signup_email = st.text_input("E-mail", key="signup_email")
            signup_password = st.text_input("Definir Senha", type="password", key="signup_password")
            signup_submitted = st.form_submit_button("Cadastrar")
            
            if signup_submitted and signup_name and signup_email and signup_password:
                AUTH_SERVICE.signup(signup_name, signup_email, signup_password)

        if st.button("Já tenho conta? Fazer Login"):
            st.session_state.page = 'login'
            st.rerun()


def show_main_app():
    """Exibe a tela principal do formulário de reclamação."""
    
    st.sidebar.title("Opções")
    
    username = st.session_state.username if st.session_state.username else "Erro de Usuário"
    st.sidebar.info(f"Usuário: **{username}**")
    
    if st.sidebar.button("Ver Reputação das Empresas", key="dashboard_button"):
        st.session_state.page = 'dashboard'
        st.rerun()

    if st.sidebar.button("Sair", key="logout_button"):
        AUTH_SERVICE.logout()

    # Título estilizado para a aplicação principal
    st.markdown("<h1 style='color: #0077B6; border-bottom: 2px solid #0077B6; padding-bottom: 5px;'>👋 ReclameBus</h1>", unsafe_allow_html=True)
    st.markdown('## 📝 Formulário de Ocorrência')

    # Utilizando um FORMULARIO Streamlit para submissão de dados
    with st.form("reclamebus_form"):
        
        # Usando st.container nativo para o agrupamento visual
        with st.container(border=True): 
            st.subheader("1. Contato e Tipo")
            
            # Uso de colunas para contato e tipo
            col_contact, col_type = st.columns(2)
            
            with col_contact:
                call_cadastrado = st.text_input("Qual telefone ou WhatsApp para receber retorno?", 
                                                placeholder="(81) 9XXXX-XXXX")
            
            with col_type:
                reclamacao = st.radio(
                    "Tipo de Ocorrência:",
                    [":red[Reclamação]", ":green[Sugestão]"],
                    captions=[
                        "Denúncia sobre linhas, veículos, dentre outros",
                        "Sugestões de horários e itinerários dentre outros"
                    ],
                    index=0
                )

        st.markdown("<br>", unsafe_allow_html=True) # Espaçamento

        st.subheader("2. Detalhes do Ônibus e Linha")
        
        # Colunas para Empresa e Veículo
        col_empresa, col_veiculo = st.columns(2)
        with col_empresa:
             option = st.selectbox(
                "Selecione a Empresa: ",
                ("Borborema", "Caxangá", "Consórcio CONORTE", "Consórcio RECIFE", "Metropolitana", 
                 "Mobibrasil", "Globo", "Viação Mirim"),
            )
        with col_veiculo:
            number = st.number_input(
                "Digite a numeração do veículo", 
                min_value=1, 
                max_value=3000, 
                placeholder="Ex: 0134",
                step=1
            )
        
        # Colunas para Código e Nome da Linha
        col_code, col_name = st.columns(2)
        with col_code:
            line_code = st.text_input(
                "Código da Linha (Ex: 640)",
                placeholder="Ex: 640 ou 1971",
                max_chars=10
            )
        with col_name:
            line_name = st.text_input(
                "Nome/Destino da Linha",
                placeholder="Ex: TI Macaxeira / Rio Doce",
                max_chars=50
            )

        
        st.subheader("3. Data e Descrição")

        # Configuração de Data e Hora em colunas
        col1, col2 = st.columns(2)
        with col1:
            d = st.date_input(
                "Data do ocorrido", 
                value=date.today(),
                max_value=date.today()
            )
        with col2:
            t = st.time_input(
                "Hora do ocorrido", 
                value=datetime.now().time()
            )

        descricao_reclamacao = st.text_area(
            "Descreva detalhadamente o ocorrido",
            max_chars=500,
            placeholder="Ex: O motorista passou direto no meu ponto às 18:35h. O ônibus estava lotado."
        )

        # Adicionado ícone ao botão
        confirmar = st.form_submit_button('Registrar Ocorrência 🚨')

    # Lógica de submissão (Controle)
    if confirmar:
        submit_form_data(call_cadastrado, reclamacao, option, number, line_code, line_name, d, t, descricao_reclamacao)

# --- CAMADA DE CONTROLE/SERVIÇO (PROCESSAMENTO) ---

def submit_form_data(call_cadastrado, reclamacao, option, number, line_code, line_name, d, t, descricao_reclamacao):
    """Processa e (simula) o salvamento dos dados do formulário."""
    
    if not call_cadastrado:
        st.error("Por favor, preencha o campo de telefone/WhatsApp.")
        return
        
    if len(descricao_reclamacao) < 20:
        st.error("A descrição da ocorrência está muito curta. Por favor, detalhe com pelo menos 20 caracteres.")
        return
        
    if not line_code:
        st.error("Por favor, preencha o Código da Linha.")
        return
        
    if not line_name:
        st.error("Por favor, preencha o Nome da Linha.")
        return
        
    # Extração robusta do tipo de ocorrência usando regex para obter o texto dentro dos colchetes.
    match = re.search(r'\[(.*?)\]', reclamacao)
    if match:
        tipo_ocorrencia = match.group(1)
    else:
        tipo_ocorrencia = reclamacao
    
    # SIMULAÇÃO DE PERSISTÊNCIA (Dados a serem salvos publicamente, como no Firestore)
    reclamacao_data = {
        "usuario": st.session_state.username,
        "tipo": tipo_ocorrencia,
        "empresa": option,
        "veiculo_numero": number,
        "codigo_linha": line_code,
        "nome_linha": line_name,
        "data_ocorrido": str(d),
        "hora_ocorrido": str(t),
        "descricao": descricao_reclamacao,
        "contato": call_cadastrado,
        "timestamp": datetime.now().isoformat(),
        "status_resposta": "Pendente", # Campo simulado para rastreio
    }
    
    # Armazenamento SIMULADO no session_state para o Dashboard
    st.session_state.reclamacoes_db.append(reclamacao_data)
    
    # SIMULAÇÃO DE PROTOCOLO
    st.success("Ocorrência registrada com sucesso! Seu protocolo é GRB-987.")
    st.markdown(f"""
        **Resumo da sua submissão (Protocolo: GRB-987):**
        * **Usuário:** {st.session_state.username}
        * **Tipo:** {tipo_ocorrencia}
        * **Empresa:** {option}
        * **Veículo:** {number}
        * **Linha:** {line_code} - {line_name}
        * **Data/Hora:** {d} às {t}
        * **Descrição:** {descricao_reclamacao}
        * **Contato:** {call_cadastrado}
    """)
    st.balloons()


# --- NOVO: CAMADA DE VISUALIZAÇÃO (DASHBOARD) ---

def show_dashboard():
    """Exibe o Dashboard de Reputação das Empresas e as reclamações públicas."""
    
    st.sidebar.title("Opções")
    if st.sidebar.button("Voltar ao Formulário", key="back_to_app_button"):
        st.session_state.page = 'app'
        st.rerun()
    if st.sidebar.button("Sair", key="logout_button_dash"):
        AUTH_SERVICE.logout()
        
    # Título estilizado para o Dashboard
    st.markdown("<h1 style='color: #0077B6;'>📈 Dashboard de Reputação</h1>", unsafe_allow_html=True)
    st.markdown("Veja como as empresas estão se saindo com base nas ocorrências registradas.")

    # --- MÉTRICAS GERAIS ---
    df_reclamacoes = pd.DataFrame(st.session_state.reclamacoes_db)
    total_reclamacoes = len(df_reclamacoes)
    
    col_metric_1, col_metric_2, col_metric_3 = st.columns(3)
    
    with col_metric_1:
        st.metric(label="Total de Ocorrências Registradas", value=total_reclamacoes)
        
    with col_metric_2:
        st.metric(label="Nota Média da Plataforma", value="3.8 / 5", delta="↑ 0.1")
        
    with col_metric_3:
        st.metric(label="Média de Respostas (Sim.)", value="15 horas")
        
    st.markdown("---")


    # --- Reputação Simulada e Tempo de Resposta ---
    
    st.subheader("🎯 Desempenho por Empresa (Simulado)")
    st.info("Nota Média e Tempo de Resposta são dados simulados para demonstração.")
    
    # Simulando dados de reputação
    reputacao_data = [
        {"Empresa": "Borborema", "Nota Média (0-5)": 4.1, "Ocorrências (30d)": 150, "Tempo Médio Resposta": "12h"},
        {"Empresa": "Caxangá", "Nota Média (0-5)": 3.5, "Ocorrências (30d)": 210, "Tempo Médio Resposta": "24h"},
        {"Empresa": "Consórcio CONORTE", "Nota Média (0-5)": 3.9, "Ocorrências (30d)": 90, "Tempo Médio Resposta": "8h"},
        {"Empresa": "Mobibrasil", "Nota Média (0-5)": 4.5, "Ocorrências (30d)": 75, "Tempo Médio Resposta": "6h"},
        {"Empresa": "Consórcio RECIFE", "Nota Média (0-5)": 3.2, "Ocorrências (30d)": 300, "Tempo Médio Resposta": "36h"},
    ]
    
    df_reputacao = pd.DataFrame(reputacao_data)
    
    # CORREÇÃO: Removendo o .style.background_gradient para evitar a dependência do matplotlib.
    st.dataframe(
        df_reputacao,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Nota Média (0-5)": st.column_config.ProgressColumn(
                "Nota Média (0-5)",
                format="%.1f",
                min_value=0,
                max_value=5,
            ),
        }
    )
    
    st.markdown("---")
    
    # --- Visualização de Ocorrências Enviadas (Sessão Atual) ---
    
    if st.session_state.reclamacoes_db:
        
        st.subheader("Ocorrências Registradas por Usuários (Sessão Atual)")
        
        # Agrupando por tipo de ocorrência
        ocorrencias_por_tipo = df_reclamacoes['tipo'].value_counts()
        st.markdown("##### 📊 Distribuição de Reclamações vs. Sugestões")
        
        # Container para o gráfico
        with st.container(border=True):
            st.bar_chart(ocorrencias_por_tipo, color="#0077B6")
        
        # Exibindo as últimas ocorrências
        st.markdown("##### 📜 Últimas Ocorrências Registradas")
        st.dataframe(
            df_reclamacoes[[
                'empresa', 'codigo_linha', 'nome_linha', 'tipo', 'data_ocorrido', 'status_resposta'
            ]].sort_values(by='data_ocorrido', ascending=False),
            hide_index=True, 
            use_container_width=True
        )
    else:
        st.info("Nenhuma ocorrência foi registrada ainda nesta sessão pelos usuários logados.")


# --- CAMADA DE CONTROLE (MAIN APPLICATION LOOP) ---

if __name__ == '__main__':
    # Configuração global com layout centralizado
    st.set_page_config(page_title="ReclameBus | Sistema de Ocorrências", 
                    layout="centered",
                    initial_sidebar_state="expanded") # Sidebar sempre aberta

    if st.session_state.logged_in:
        if st.session_state.page == 'app':
            show_main_app()
        elif st.session_state.page == 'dashboard':
            show_dashboard()
        else: # Fallback
            show_login_signup() 
    else:
        show_login_signup()
