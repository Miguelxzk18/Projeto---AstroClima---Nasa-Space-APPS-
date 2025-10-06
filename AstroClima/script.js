document.addEventListener('DOMContentLoaded', () => {
    // --- SELEÇÃO DOS ELEMENTOS DO HTML ---
    const climateForm = document.getElementById('climateForm');
    const dashboard = document.getElementById('dashboard');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const tempSlider = document.getElementById('tempMax');
    const tempValue = document.getElementById('tempValue');
    const precipChoices = document.getElementById('precipMax');
    const windChoices = document.getElementById('windMax');
    const riskScoreEl = document.getElementById('riskScore');
    const textAnalysisEl = document.getElementById('textAnalysis');
    const chartCanvas = document.getElementById('probabilityChart');

    let probabilityChart = null; // Variável para armazenar o gráfico

    // --- FUNÇÕES AUXILIARES ---

    // Função para lidar com a seleção dos botões de escolha (chuva/vento)
    function handleChoiceSelection(container) {
        const buttons = container.querySelectorAll('.choice-btn');
        buttons.forEach(button => {
            button.addEventListener('click', () => {
                buttons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
            });
        });
    }
    
    // Função para renderizar/atualizar o gráfico de probabilidades
    function renderChart(data) {
        // Se já existe um gráfico, destrói para criar um novo
        if (probabilityChart) {
            probabilityChart.destroy();
        }

        probabilityChart = new Chart(chartCanvas, {
            type: 'bar',
            data: {
                labels: [
                    `Calor > ${data.parametros.tempMax}°C`,
                    `Chuva > ${data.parametros.chuvaMax}`,
                    `Vento > ${data.parametros.ventoMax}`
                ],
                datasets: [{
                    label: 'Probabilidade Histórica (%)',
                    data: [
                        data.probabilidades.calor,
                        data.probabilidades.chuva,
                        data.probabilidades.vento
                    ],
                    backgroundColor: [
                        'rgba(255, 159, 64, 0.7)', // Laranja
                        'rgba(54, 162, 235, 0.7)', // Azul
                        'rgba(153, 102, 255, 0.7)' // Roxo
                    ],
                    borderColor: [
                        'rgba(255, 159, 64, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(153, 102, 255, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    // --- EVENT LISTENERS (GATILHOS DE INTERAÇÃO) ---

    // Atualiza o valor da temperatura ao lado do slider
    tempSlider.addEventListener('input', () => {
        tempValue.textContent = `${tempSlider.value}°C`;
    });

    // Adiciona a lógica de clique para os botões de chuva e vento
    handleChoiceSelection(precipChoices);
    handleChoiceSelection(windChoices);
    
    // Gatilho principal: quando o formulário é enviado
    climateForm.addEventListener('submit', async (event) => {
        event.preventDefault(); // Previne o recarregamento da página

        // 1. Mostrar estado de carregamento
        dashboard.classList.remove('hidden');
        results.classList.add('hidden');
        loading.classList.remove('hidden');
        
        // 2. Coletar todos os dados do formulário
        const formData = {
            eventName: document.getElementById('eventName').value,
            location: document.getElementById('location').value,
            date: document.getElementById('date').value,
            tempMax: tempSlider.value,
            precipMax: precipChoices.querySelector('.active').dataset.value,
            windMax: windChoices.querySelector('.active').dataset.value
        };

        // 3. Enviar dados para a API Backend (Python/Flask)
        try {
            const response = await fetch('http://127.0.0.1:5000/api/analisar', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Erro na comunicação com o servidor.');
            }

            const analysisData = await response.json();
            
            // 4. Exibir os resultados
            riskScoreEl.textContent = `${analysisData.score}%`;
            textAnalysisEl.textContent = analysisData.textoAnalise;
            renderChart(analysisData);

            // Mostrar os resultados e esconder o loading
            results.classList.remove('hidden');

        } catch (error) {
            // Em caso de erro, mostrar uma mensagem
            textAnalysisEl.textContent = `Erro ao realizar análise: ${error.message}`;
            riskScoreEl.textContent = "Erro";
            results.classList.remove('hidden');
        } finally {
            // Garantir que o loading seja escondido ao final
            loading.classList.add('hidden');
        }
    });
});