import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import os

# 3. Configure o estilo dos gráficos:
plt.style.use('ggplot')
sns.set(style="whitegrid")

# 4. Crie um diretório para armazenar os dados:
if not os.path.exists('dados_cotacoes'):
    os.makedirs('dados_cotacoes')

# Parte 2: Coleta de Dados via API
# 1. Defina o período para consulta (últimos 30 dias):
data_fim = datetime.now().strftime('%m-%d-%Y')
data_inicio = (datetime.now() - timedelta(days=30)).strftime('%m-%d-%Y')

# 2. Defina as moedas a serem consultadas:
moedas = {
    'USD': 'Dólar Americano',
    'EUR': 'Euro',
    'GBP': 'Libra Esterlina',
    'JPY': 'Iene Japonês',
    'ARS': 'Peso Argentino'
}

# 3. Crie um dicionário para armazenar os dados:
dados_cotacoes = {}

# 4. Implemente a consulta à API do Banco Central para cada moeda:
for codigo, nome in moedas.items():
    print(f"Consultando {nome} ({codigo})...")
    # URL da API do Banco Central
    url = f"https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)?@moeda='{codigo}'&@dataInicial='{data_inicio}'&@dataFinalCotacao='{data_fim}'&$top=100&$format=json"
    response = requests.get(url)
    if response.status_code == 200:
        dados = response.json()
        if 'value' in dados and dados['value']:
            # Extrair os dados de cotação
            cotacoes = []
            for item in dados['value']:
                cotacoes.append({
                    'data': item['dataHoraCotacao'],
                    'cotacao_compra': item['cotacaoCompra'],
                    'cotacao_venda': item['cotacaoVenda']
                })
            # Armazenar no dicionário
            dados_cotacoes[codigo] = {
                'nome': nome,
                'cotacoes': cotacoes
            }
            print(f" ✓ Obtidas {len(cotacoes)} cotações.")
        else:
            print(f" ✗ Nenhum dado de cotação encontrado.")
    else:
        print(f" ✗ Erro ao acessar a API. Código: {response.status_code}")

# Parte 3: Processamento e Armazenamento dos Dados
# 1. Crie DataFrames e salve os dados em arquivos CSV:
for codigo, dados in dados_cotacoes.items():
    if dados['cotacoes']:
        df = pd.DataFrame(dados['cotacoes'])
        # Converter a coluna de data
        df['data'] = pd.to_datetime(df['data'])
        # Ordenar por data
        df = df.sort_values('data')
        # Salvar em CSV
        arquivo_csv = f'dados_cotacoes/cotacao_{codigo}.csv'
        df.to_csv(arquivo_csv, index=False, encoding='utf-8-sig')
        print(f" ✓ Arquivo '{arquivo_csv}' criado com sucesso!")

# Parte 4: Visualização dos Dados
# 1. Crie um gráfico comparativo de todas as moedas:
plt.figure(figsize=(14, 8))
for codigo, dados in dados_cotacoes.items():
    if dados['cotacoes']:
        df = pd.DataFrame(dados['cotacoes'])
        df['data'] = pd.to_datetime(df['data'])
        df = df.sort_values('data')
        plt.plot(df['data'], df['cotacao_venda'], label=f"{dados['nome']} ({codigo})")
plt.title('Cotação de Moedas em Relação ao Real (R$) - Últimos 30 dias', fontsize=16)
plt.xlabel('Data', fontsize=12)
plt.ylabel('Valor em R$', fontsize=12)
plt.legend(fontsize=10)
plt.grid(True)
plt.tight_layout()
arquivo_grafico = 'dados_cotacoes/grafico_todas_moedas.png'
plt.savefig(arquivo_grafico, dpi=300)
print(f" ✓ Gráfico '{arquivo_grafico}' criado com sucesso!")

# 2. Crie gráficos individuais para cada moeda:
for codigo, dados in dados_cotacoes.items():
    if dados['cotacoes']:
        plt.figure(figsize=(12, 6))
        df = pd.DataFrame(dados['cotacoes'])
        df['data'] = pd.to_datetime(df['data'])
        df = df.sort_values('data')
        plt.plot(df['data'], df['cotacao_compra'], label='Compra', color='green', linestyle='-')
        plt.plot(df['data'], df['cotacao_venda'], label='Venda', color='red', linestyle='-')
        plt.title(f'Cotação do {dados["nome"]} ({codigo}) em Relação ao Real (R$)', fontsize=16)
        plt.xlabel('Data', fontsize=12)
        plt.ylabel('Valor em R$', fontsize=12)
        plt.legend(fontsize=10)
        plt.grid(True)
        plt.tight_layout()
        arquivo_grafico = f'dados_cotacoes/grafico_{codigo}.png'
        plt.savefig(arquivo_grafico, dpi=300)
        print(f" ✓ Gráfico '{arquivo_grafico}' criado com sucesso!")

# 3. Crie um gráfico de variação percentual:
plt.figure(figsize=(12, 7))
variacoes = []
nomes = []
for codigo, dados in dados_cotacoes.items():
    if dados['cotacoes'] and len(dados['cotacoes']) >= 2:
        df = pd.DataFrame(dados['cotacoes'])
        df['data'] = pd.to_datetime(df['data'])
        df = df.sort_values('data')
        # Calcular variação percentual
        primeiro_valor = df.iloc[0]['cotacao_venda']
        ultimo_valor = df.iloc[-1]['cotacao_venda']
        variacao_pct = ((ultimo_valor - primeiro_valor) / primeiro_valor) * 100
        variacoes.append(variacao_pct)
        nomes.append(f"{dados['nome']} ({codigo})")
# Criar cores baseadas na variação (positiva = verde, negativa = vermelha)
cores = ['green' if var >= 0 else 'red' for var in variacoes]
# Criar gráfico de barras
plt.bar(nomes, variacoes, color=cores)
plt.axhline(y=0, color='black', linestyle='-', alpha=0.3)
# Adicionar rótulos com os valores
for i, v in enumerate(variacoes):
    plt.text(i, v + (0.5 if v >= 0 else -1.5), f"{v:.2f}%",
             ha='center', va='bottom' if v >= 0 else 'top', fontweight='bold')
plt.title('Variação Percentual das Moedas em Relação ao Real (R$)', fontsize=16)
plt.ylabel('Variação (%)', fontsize=12)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
arquivo_grafico = 'dados_cotacoes/grafico_variacao_percentual.png'
plt.savefig(arquivo_grafico, dpi=300)
print(f" ✓ Gráfico '{arquivo_grafico}' criado com sucesso!")

# Parte 5: Atividades Complementares
# 1. Imprima um resumo dos dados coletados:
print("\nResumo dos dados coletados:")
for codigo, dados in dados_cotacoes.items():
    if dados["cotacoes"]:
        df = pd.DataFrame(dados["cotacoes"])
        df["data"] = pd.to_datetime(df["data"])
        print(f"\n{dados['nome']} ({codigo}):")
        print(f" - Período: {df['data'].min().strftime('%d/%m/%Y')} a {df['data'].max().strftime('%d/%m/%Y')}")
        print(f" - Cotação mínima: R$ {df['cotacao_venda'].min():.4f}")
        print(f" - Cotação máxima: R$ {df['cotacao_venda'].max():.4f}")
        print(f" - Cotação média: R$ {df['cotacao_venda'].mean():.4f}")