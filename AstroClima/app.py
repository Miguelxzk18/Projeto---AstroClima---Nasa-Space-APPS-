import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from dotenv import load_dotenv
from datetime import datetime
from urllib.parse import quote_plus

# Carrega as variáveis de ambiente (ex: API Keys) de um arquivo .env
load_dotenv()

app = Flask(__name__)
# Habilita o CORS para permitir que o frontend acesse esta API
CORS(app)

# --- CONFIGURAÇÕES E CONSTANTES ---
# Suas chaves de API devem estar em um arquivo .env para segurança
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
NASA_API_KEY = os.getenv("NASA_API_KEY")

# Mapeia as escolhas do usuário para valores numéricos para a análise
CHUVA_THRESHOLDS = {
    "Chuva fraca": 5.0,   # mm/dia
    "Chuva media": 15.0,
    "Chuva forte": 50.0
}
VENTO_THRESHOLDS = {
    "Vento fraco": 10.0,  # m/s a 10m
    "Vento medio": 20.0,
    "Vento forte": 30.0
}

# --- ROTA PRINCIPAL DA API ---
@app.route('/api/analisar', methods=['POST'])
def analisar_clima():
    """
    Endpoint principal que orquestra a análise climática.
    """
    try:
        # 1. Obter dados da requisição do frontend
        data = request.json
        endereco = data['location']
        data_evento_str = data['date']
        temp_max = float(data['tempMax'])
        chuva_max_str = data['precipMax']
        vento_max_str = data['windMax']

        # --- 2. ORQUESTRAÇÃO DE APIs ---
        # 2.1. Nominatim (OpenStreetMap) API: Converter endereço em coordenadas
        nominatim_url = (
            f"https://nominatim.openstreetmap.org/search?"
            f"q={quote_plus(endereco)}&format=json&limit=1"
        )
        headers = {"User-Agent": "AstroClima/1.0 (contact@example.com)"}
        nominatim_response = requests.get(nominatim_url, headers=headers)
        nominatim_data = nominatim_response.json()

        if not nominatim_data:
            # Log detalhado para depuração
            print("[Nominatim] URL consultada:", nominatim_url)
            print("[Nominatim] Resposta recebida:", nominatim_data)
            return jsonify({"error": "Não foi possível encontrar as coordenadas para o local informado."}), 400

        lat = float(nominatim_data[0]['lat'])
        lon = float(nominatim_data[0]['lon'])

        # 2.2. NASA POWER API: Obter dados históricos
        # Formata a data para a API da NASA
        data_evento = datetime.strptime(data_evento_str, '%Y-%m-%d')
        month = data_evento.month
        day = data_evento.day

        # Parâmetros para a consulta à NASA POWER
        params = "T2M_MAX,PRECTOTCORR,WS10M" # Temp. Máxima, Precipitação, Velocidade do Vento a 10m
        nasa_url = (
            f"https://power.larc.nasa.gov/api/temporal/daily/point?"
            f"parameters={params}&community=RE&longitude={lon}&latitude={lat}"
            f"&start=19910101&end=20231231&format=JSON"
            f"&month={month}&day={day}" # Filtra para o dia e mês específicos em todos os anos
        )
        nasa_response = requests.get(nasa_url)
        nasa_data = nasa_response.json()

        # --- 3. ANÁLISE E PROCESSAMENTO DOS DADOS ---
        temperaturas = nasa_data['properties']['parameter']['T2M_MAX']
        precipitacoes = nasa_data['properties']['parameter']['PRECTOTCORR']
        ventos = nasa_data['properties']['parameter']['WS10M']
        
        anos_validos = [data for data in temperaturas if temperaturas[data] > -900]
        total_anos = len(anos_validos)
        # Conta anos únicos para exibir na mensagem (corrige 12053 -> 33)
        anos_unicos = len({data[:4] for data in anos_validos})

        # Converte a escolha do usuário para um número
        limite_chuva = CHUVA_THRESHOLDS.get(chuva_max_str, 999)
        limite_vento = VENTO_THRESHOLDS.get(vento_max_str, 999)

        # Contagem de dias adversos
        dias_muito_quentes = sum(1 for ano in anos_validos if temperaturas[ano] > temp_max)
        dias_muito_chuvosos = sum(1 for ano in anos_validos if precipitacoes[ano] > limite_chuva)
        dias_com_muito_vento = sum(1 for ano in anos_validos if ventos[ano] > limite_vento)
        
        # Cálculo das probabilidades
        prob_calor = (dias_muito_quentes / total_anos) * 100
        prob_chuva = (dias_muito_chuvosos / total_anos) * 100
        prob_vento = (dias_com_muito_vento / total_anos) * 100
        
        # Calcula um "Score de Sucesso" simples
        maior_prob_risco = max(prob_calor, prob_chuva, prob_vento)
        score_sucesso = 100 - maior_prob_risco
        
        # Cria a análise em texto
        texto_analise = (
            f"Análise para {anos_unicos} anos de dados históricos. "
            f"A chance de a temperatura exceder {temp_max}°C é de {prob_calor:.1f}%. "
            f"A chance de chuva acima do seu limite ('{chuva_max_str}') é de {prob_chuva:.1f}%. "
            f"A chance de ventos mais fortes que '{vento_max_str}' é de {prob_vento:.1f}%."
        )

        # 4. Enviar a resposta final para o frontend
        resultado = {
            "score": round(score_sucesso),
            "textoAnalise": texto_analise,
            "probabilidades": {
                "calor": round(prob_calor, 1),
                "chuva": round(prob_chuva, 1),
                "vento": round(prob_vento, 1)
            },
            "parametros": {
                "tempMax": temp_max,
                "chuvaMax": chuva_max_str,
                "ventoMax": vento_max_str
            }
        }

        # Aqui você adicionaria a lógica para salvar 'resultado' no banco de dados
        # associado ao ID do usuário logado.

        return jsonify(resultado)

    except Exception as e:
        # Em caso de erro, retorna uma mensagem clara
        return jsonify({"error": "Ocorreu um erro interno ao processar a análise.", "details": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)