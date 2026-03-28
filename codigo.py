import pdfplumber
import zipfile
import os
import csv
import re

ABREVIACOES = {
    "AMB" : "Ambulatorial",
    "HCO" : "Hospitalar com Obstetricia",
    "HSO" : "Hospitalar sem Obstetricia",
    "REF" : "Plano Referencia",
    "OD" : "Odontologica",
    "PAC" : "Procedimento de Alta Complexidade",
    "DUT" : "Diretriz de Utilizacao"
}
    
def extrair_tabelas(pasta_auxiliar, total_paginas):
    try:
        with pdfplumber.open(pasta_auxiliar) as pdf:
            if not pdf.pages:
                print("O arquivo escolhido não possui páginas.")
                return None
        
            lista_tabelas = []
            
            for numero in range(min(total_paginas, len(pdf.pages))):
                pagina = pdf.pages[numero]
                tabela = pagina.extract_table()
                
                if tabela:
                    lista_tabelas.append((numero + 1, tabela))
            
            if not lista_tabelas:
                print("Não foi possivel encontrar nenhuma tabela no arquivo acessado.")
                return None
            
            return lista_tabelas
    except Exception as e:
        print(f"Não foi possivel acessar o arquivo: {e}")
        return None
 
 
def formatacao_de_texto(texto):
    if texto is None:
        return ""
    
    texto_formatado = re.sub(r'\r\n|\n|\r', ' ', str(texto))
    texto_formatado = re.sub(r'\s+', ' ', texto_formatado)
    return texto_formatado.strip()


def alterar_abreviacoes(texto):
    if not texto:
        return ""
    
    texto_formatado = formatacao_de_texto(texto)
    
    for abreviacao, expansao in ABREVIACOES.items():
        padrao = r'\b' + re.escape(abreviacao) + r'\b'
        texto_formatado = re.sub(padrao, expansao, texto_formatado, flags=re.IGNORECASE)
    
    return texto_formatado


def salvar_arquivo_csv(tabelas, numero_de_colunas):
    nome_arquivo_csv = "TabelasCSV.csv"
    
    try:
        with open(nome_arquivo_csv, mode = "w", newline = "", encoding="utf-8") as arquivo_csv:
            writer = csv.writer(arquivo_csv, quoting=csv.QUOTE_ALL)
            
            cabecalho = ["Pagina", "Coluna", "Procedimento", "RN","Vigencia", "OD", "AMB", "HCO", "HSO", "REF", "PAC", "DUT", "SUBGRUPO", "GRUPO", "CAPITULO" ]
            writer.writerow(cabecalho)
            
            for numero_pag, tabela in tabelas:
                for i, linha in enumerate(tabela):
                    linha_limpa = [alterar_abreviacoes(campo) for campo in linha]
                    form_linha = linha_limpa + [""] * (numero_de_colunas - len(linha_limpa))
                    writer.writerow([numero_pag, i + 1] + form_linha)
        
        print("Arquivo criado e tabelas salvas com sucesso.")
        return nome_arquivo_csv
    except Exception as e:
        print(f"Erro ao salvar as tabelas no arquivo: {e}")
        return None


def criar_pasta_zip(nome_arquivo_csv):
    nome_arquivo_zip = "Teste.zip"
    try:
        with zipfile.ZipFile(nome_arquivo_zip, "w", zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.write(nome_arquivo_csv, os.path.basename(nome_arquivo_csv))
    except Exception as e:
        print(f"erro ao criar arquivo zip, nao foi possivel salvar: {e}")
       
def main():
    pasta_auxiliar = "pasta_auxiliar"
    nome_arquivo = "anexo1.pdf"
    paginas_arquivo = 181
    
    try:
        with zipfile.ZipFile("anexosROL.zip", "r") as zip_ref:
            zip_ref.extractall(pasta_auxiliar)
            
            
        local = os.path.join(pasta_auxiliar, nome_arquivo)
        if not os.path.exists(local):
            print("erro no arquivo")
            return
        
        tabelas = extrair_tabelas(local, paginas_arquivo)
        
        if tabelas: 
            nome_arquivo_csv = salvar_arquivo_csv(tabelas, 13)
            if nome_arquivo_csv:
                criar_pasta_zip(nome_arquivo_csv)
            
        
             
    except FileNotFoundError:
        print("O arquivo ZIP não foi encontrado.")


if __name__ == "__main__":
    main()
