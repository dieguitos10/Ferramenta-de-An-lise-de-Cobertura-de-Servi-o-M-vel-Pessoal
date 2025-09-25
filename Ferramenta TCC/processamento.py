import os
import pandas as pd
import numpy as np
import folium
import glob
import matplotlib.pyplot as plt

# =================== CONFIGURAÇÕES ===================
PASTA = os.path.join(os.path.dirname(__file__), '../dados')
RSRP_LIMITE_PADRAO = -90
LIMIARES = [-91, -92, -93, -96, -100, -110]
# ======================================================

# =================== FUNÇÕES AUXILIARES ===================
def dBm_to_mW(dBm):
    return 10 ** (dBm / 10)

def mW_to_dBm(mW):
    return 10 * np.log10(mW) if mW > 0 else -150

def calcular_media_logaritmica(series_dbm):
    mw = series_dbm.apply(dBm_to_mW)
    mw_media = mw.mean()
    return mW_to_dBm(mw_media)

def ler_xlsx(caminho):
    print(f"📂 Lendo arquivo: {caminho}")
    df_raw = pd.read_excel(caminho, skiprows=384)
    df = pd.DataFrame({
        'Latitude': df_raw.iloc[:, 3],
        'Longitude': df_raw.iloc[:, 4],
        'MNC': df_raw.iloc[:, 13],
        'EARFCN': df_raw.iloc[:, 9],
        'RSRP': df_raw.iloc[:, 22],
        'PCI': df_raw.iloc[:, 11]
    }).dropna()
    df['MNC'] = df['MNC'].astype(int)
    print(f"✅ Arquivo {os.path.basename(caminho)} carregado ({len(df)} registros).")
    return df

def criar_pastas():
    pastas = [
        '../resultados/CSVs/Agregado',
        '../resultados/CSVs/BestServer',
        '../resultados/CSVs/Operadoras',
        '../resultados/Mapas/Operadoras',
        '../resultados/Mapas/BestServer',
        '../resultados/Histogramas/Operadoras',
        '../resultados/Histogramas/BestServer',
        '../resultados/Mapas/Limiares'
    ]
    for pasta in pastas:
        os.makedirs(os.path.join(os.path.dirname(__file__), pasta), exist_ok=True)
    print("📂 Estrutura de pastas criada em /resultados.")

def gerar_mapa_cobertura(dataframe, nome_arquivo, limite=RSRP_LIMITE_PADRAO):
    if dataframe.empty:
        print(f"⚠️ DataFrame vazio para mapa: {nome_arquivo}")
        return
    
    print(f"🗺️ Gerando mapa: {nome_arquivo} ({len(dataframe)} pontos)")
    centro = [dataframe['Latitude'].mean(), dataframe['Longitude'].mean()]
    mapa = folium.Map(location=centro, zoom_start=12, tiles="OpenStreetMap")

    for _, row in dataframe.iterrows():
        cor = 'blue' if row['RSRP_Medio'] >= limite else 'red'
        popup = (f"Lat: {row['Latitude']:.6f}<br>"
                 f"Lon: {row['Longitude']:.6f}<br>"
                 f"MNC: {row['MNC']}<br>"
                 f"EARFCN: {row['EARFCN']}<br>"
                 f"PCI: {row['PCI']}<br>"
                 f"RSRP: {row['RSRP_Medio']:.1f} dBm")
        folium.CircleMarker(
            location=(row['Latitude'], row['Longitude']),
            radius=4, color=cor, fill=True, fill_color=cor, fill_opacity=0.7,
            popup=popup
        ).add_to(mapa)

    mapa.save(nome_arquivo)
    print(f"✅ Mapa salvo em: {nome_arquivo}")

def gerar_histograma(dataframe, nome_arquivo):
    if dataframe.empty:
        print(f"⚠️ DataFrame vazio para histograma: {nome_arquivo}")
        return
    print(f"📊 Gerando histograma: {nome_arquivo}")
    plt.figure(figsize=(8, 6))
    plt.hist(dataframe['RSRP_Medio'], bins=30, color='skyblue', edgecolor='black')
    plt.xlabel('RSRP (dBm)', fontsize=20)
    plt.ylabel('Ocorrências', fontsize=20)
    min_rsrp = int(dataframe['RSRP_Medio'].min())
    max_rsrp = int(dataframe['RSRP_Medio'].max())
    ticks = np.arange(min_rsrp - (min_rsrp % 10), max_rsrp + 10, 10)
    plt.xticks(ticks, fontsize=16)
    plt.yticks(fontsize=16)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(nome_arquivo)
    plt.close()
    print(f"✅ Histograma salvo em: {nome_arquivo}")

# =================== PROCESSAMENTO ===================
print("🚀 Iniciando processamento...")
criar_pastas()

# --- Leitura de todos os arquivos XLSX ---
arquivos = glob.glob(os.path.join(PASTA, '*.xlsx'))
print(f"📑 {len(arquivos)} arquivos encontrados na pasta {PASTA}")
lista_df = [ler_xlsx(arq) for arq in arquivos]
df_total = pd.concat(lista_df, ignore_index=True)
print(f"📊 Total de registros carregados: {len(df_total)}")

# --- Agregação e Best Server ---
agrupado = df_total.groupby(['Latitude','Longitude','MNC','EARFCN','PCI']).agg(
    RSRP_Medio=('RSRP', calcular_media_logaritmica)
).reset_index()
agrupado.to_csv(os.path.join(os.path.dirname(__file__), '../resultados/CSVs/Agregado/RSRP_Medio_Agrupado.csv'), index=False)

best_por_mnc = agrupado.groupby(['Latitude','Longitude','MNC']).apply(
    lambda g: g.loc[g['RSRP_Medio'].idxmax()]
).reset_index(drop=True)

# Separação por operadora
mnc99 = best_por_mnc[best_por_mnc['MNC'] == 99].copy()
tim = best_por_mnc[best_por_mnc['MNC'] == 4].copy()
vivo = best_por_mnc[best_por_mnc['MNC'] == 6].copy()
outras = best_por_mnc[~best_por_mnc['MNC'].isin([4,6,99])].copy()

# Aplicar RAN Sharing
if not mnc99.empty:
    for df_op in [tim, vivo]:
        df_merge = pd.merge(
            df_op, mnc99[['Latitude','Longitude','RSRP_Medio']],
            on=['Latitude','Longitude'], how='left', suffixes=('', '_MNC99')
        )
        df_merge['RSRP_Medio_Final'] = df_merge[['RSRP_Medio','RSRP_Medio_MNC99']].max(axis=1)
        df_op.update(df_merge[['RSRP_Medio_Final']])
        df_op.rename(columns={'RSRP_Medio_Final':'RSRP_Medio'}, inplace=True)

best_final_por_op = pd.concat([tim,vivo,outras,mnc99], ignore_index=True)
best_server_geral = best_final_por_op.groupby(['Latitude','Longitude']).apply(
    lambda g: g.loc[g['RSRP_Medio'].idxmax()]
).reset_index(drop=True)

# --- Histogramas ---
operadoras_para_mapear = {'TIM': tim, 'VIVO': vivo, 'BestServer_Geral': best_server_geral}
for mnc in outras['MNC'].unique():
    operadoras_para_mapear[f'MNC_{mnc}'] = outras[outras['MNC']==mnc]

for nome, df in operadoras_para_mapear.items():
    gerar_histograma(df, os.path.join(os.path.dirname(__file__), f'../resultados/Histogramas/Operadoras/Histograma_{nome}.png'))

# --- Mapas por limiar ---
for limiar in LIMIARES:
    for nome, df in operadoras_para_mapear.items():
        caminho_mapa = os.path.join(os.path.dirname(__file__), f'../resultados/Mapas/Limiares/Mapa_{nome}_{limiar}dBm.html')
        gerar_mapa_cobertura(df, caminho_mapa, limite=limiar)

# --- CSV final ---
best_server_por_ponto = best_final_por_op.groupby(['Latitude','Longitude']).apply(
    lambda g: g.loc[g['RSRP_Medio'].idxmax(), ['MNC','RSRP_Medio']]
).reset_index().rename(columns={'MNC':'BestServer_MNC','RSRP_Medio':'RSRP_Best'})

df_final = pd.merge(best_final_por_op, best_server_por_ponto, on=['Latitude','Longitude'], how='left')
df_final.to_csv(os.path.join(os.path.dirname(__file__), '../resultados/CSVs/BestServer/BestServer_PorPonto_ComTodasMNCs.csv'), index=False)

print("🏁 Processamento concluído!")
