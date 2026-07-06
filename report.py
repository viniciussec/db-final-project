import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import glob
import os

def generate_report():
    # Encontra o último arquivo CSV gerado na pasta results
    list_of_files = glob.glob('results/*.csv')
    if not list_of_files:
        print("Nenhum arquivo de resultado encontrado em 'results/'. Execute o benchmark primeiro.")
        return

    latest_file = max(list_of_files, key=os.path.getctime)
    print(f"Lendo dados de {latest_file}...")
    
    df = pd.read_csv(latest_file)
    
    # Define o estilo geral dos gráficos usando seaborn
    sns.set_theme(style="whitegrid")
    
    # 1. Gráfico de Barras: Tempo Médio por Query por Banco
    plt.figure(figsize=(16, 8))
    ax = sns.barplot(data=df, x='query_num', y='avg_time', hue='db_type', palette='viridis')
    plt.title('Tempo Médio de Execução por Consulta (TPC-H)', fontsize=16)
    plt.xlabel('Número da Consulta', fontsize=12)
    plt.ylabel('Tempo Médio (segundos)', fontsize=12)
    plt.legend(title='Banco de Dados')
    plt.tight_layout()
    plt.savefig('results/avg_time_comparison.png')
    print("Gráfico de tempo médio salvo em 'results/avg_time_comparison.png'")
    
    # 2. Gráfico de Linhas: Mediana vs Tempo Máximo para ver estabilidade
    plt.figure(figsize=(16, 8))
    sns.lineplot(data=df, x='query_num', y='median_time', hue='db_type', marker='o', palette='viridis')
    plt.title('Tempo Mediano de Execução por Consulta', fontsize=16)
    plt.xlabel('Número da Consulta', fontsize=12)
    plt.ylabel('Tempo Mediano (segundos)', fontsize=12)
    plt.xticks(df['query_num'].unique())
    plt.tight_layout()
    plt.savefig('results/median_time_comparison.png')
    print("Gráfico de tempo mediano salvo em 'results/median_time_comparison.png'")

    # 3. Gráfico Boxplot Geral (Resumo da distribuição de tempos médios de todas as queries)
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='db_type', y='avg_time', palette='viridis')
    plt.title('Distribuição Geral dos Tempos Médios de Execução', fontsize=16)
    plt.xlabel('Banco de Dados', fontsize=12)
    plt.ylabel('Tempo Médio (segundos)', fontsize=12)
    plt.tight_layout()
    plt.savefig('results/overall_distribution.png')
    print("Gráfico de distribuição salvo em 'results/overall_distribution.png'")

if __name__ == '__main__':
    generate_report()
