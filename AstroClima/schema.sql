-- Garante que o banco de dados 'astroclima_db' seja criado, se ainda não existir.
CREATE DATABASE IF NOT EXISTS astroclima_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Usa o banco de dados recém-criado para os comandos seguintes.
USE astroclima_db;

-- Tabela para armazenar informações dos usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Tabela para armazenar os eventos e análises criados pelos usuários
CREATE TABLE IF NOT EXISTS eventos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    nome_evento VARCHAR(255) NOT NULL,
    local_texto VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    data_evento DATE NOT NULL,
    
    -- Parâmetros definidos pelo usuário no momento da análise
    param_temperatura_max DECIMAL(5, 2),
    param_chuva_max VARCHAR(50),
    param_vento_max VARCHAR(50),
    
    -- O resultado completo da análise, armazenado em formato JSON para flexibilidade
    resultado_json TEXT, 

    data_analise TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Cria uma chave estrangeira para ligar cada evento a um usuário.
    -- Se um usuário for deletado, todos os seus eventos também serão (ON DELETE CASCADE).
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
) ENGINE=InnoDB;