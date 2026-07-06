#!/bin/bash
set -e

# Verifica se o diretório tpch-dbgen já existe
if [ ! -d "tpch-dbgen" ]; then
    echo "Clonando repositório tpch-dbgen..."
    git clone https://github.com/electrum/tpch-dbgen.git
fi

cd tpch-dbgen

# Compilar dbgen
echo "Compilando dbgen..."
make

# Gerar os dados com Scale Factor 1 (~1GB)
echo "Gerando dados do TPC-H (Scale Factor 1) - isso pode levar alguns minutos..."
./dbgen -s 1

echo "Geração de dados concluída. Arquivos .tbl estão no diretório tpch-dbgen/"
cd ..
