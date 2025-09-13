#!/usr/bin/env python3
"""
Script para configurar automaticamente o Git e fazer push para o GitHub
Processador de XMLs NFe/CTe
"""

import subprocess
import sys
import os

def executar_comando(comando, descricao):
    """Executa um comando e retorna o resultado"""
    print(f"🔄 {descricao}...")
    try:
        resultado = subprocess.run(comando, shell=True, capture_output=True, text=True)
        if resultado.returncode == 0:
            print(f"✅ {descricao} - Sucesso!")
            return True
        else:
            print(f"❌ {descricao} - Erro:")
            print(resultado.stderr)
            return False
    except Exception as e:
        print(f"❌ {descricao} - Exceção: {e}")
        return False

def verificar_git():
    """Verifica se o Git está instalado"""
    print("🔍 Verificando se o Git está instalado...")
    resultado = subprocess.run("git --version", shell=True, capture_output=True, text=True)
    if resultado.returncode == 0:
        print(f"✅ Git encontrado: {resultado.stdout.strip()}")
        return True
    else:
        print("❌ Git não encontrado!")
        print("\n📥 Para instalar o Git:")
        print("1. Acesse: https://git-scm.com/download/win")
        print("2. Baixe e instale o Git para Windows")
        print("3. Reinicie o terminal e execute este script novamente")
        return False

def configurar_git():
    """Configura o Git com informações padrão"""
    print("\n⚙️ Configurando Git...")
    
    # Usar configurações padrão para o repositório
    nome = "Processador XML"
    email = "processador-xml@system.local"
    
    print(f"📝 Usando configurações padrão:")
    print(f"   Nome: {nome}")
    print(f"   Email: {email}")
    
    # Configurar nome
    if not executar_comando(f'git config --global user.name "{nome}"', "Configurando nome do usuário"):
        return False
    
    # Configurar email
    if not executar_comando(f'git config --global user.email "{email}"', "Configurando email do usuário"):
        return False
    
    return True

def inicializar_repositorio():
    """Inicializa o repositório Git local"""
    print("\n📁 Inicializando repositório Git...")
    
    # Verificar se já é um repositório Git
    if os.path.exists('.git'):
        print("ℹ️ Repositório Git já existe!")
        return True
    
    # Inicializar repositório
    if not executar_comando("git init", "Inicializando repositório Git"):
        return False
    
    # Adicionar todos os arquivos
    if not executar_comando("git add .", "Adicionando arquivos ao Git"):
        return False
    
    # Fazer commit inicial
    if not executar_comando('git commit -m "Initial commit: Processador de XMLs NFe/CTe"', "Fazendo commit inicial"):
        return False
    
    return True

def conectar_github():
    """Conecta ao repositório GitHub"""
    print("\n🌐 Conectando ao GitHub...")
    
    # Verificar se já existe remote
    resultado = subprocess.run("git remote -v", shell=True, capture_output=True, text=True)
    if "origin" in resultado.stdout:
        print("ℹ️ Remote 'origin' já configurado!")
        return True
    
    # Adicionar remote
    if not executar_comando("git remote add origin https://github.com/gustaa03/PROCESSADOR-DE-XML.git", "Adicionando repositório remoto"):
        return False
    
    # Renomear branch para main
    if not executar_comando("git branch -M main", "Renomeando branch para main"):
        return False
    
    return True

def fazer_push():
    """Faz push para o GitHub"""
    print("\n🚀 Fazendo push para o GitHub...")
    
    # Fazer push
    if not executar_comando("git push -u origin main", "Fazendo push para o GitHub"):
        return False
    
    return True

def main():
    """Função principal"""
    print("🚀 CONFIGURAÇÃO AUTOMÁTICA DO GIT PARA PROCESSADOR DE XMLs")
    print("=" * 60)
    
    # Verificar Git
    if not verificar_git():
        return
    
    # Configurar Git
    if not configurar_git():
        return
    
    # Inicializar repositório
    if not inicializar_repositorio():
        return
    
    # Conectar GitHub
    if not conectar_github():
        return
    
    # Fazer push
    if not fazer_push():
        return
    
    print("\n🎉 CONFIGURAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 60)
    print("✅ Seu código foi enviado para: https://github.com/gustaa03/PROCESSADOR-DE-XML.git")
    print("✅ Você pode acessar o repositório no GitHub")
    print("✅ Para futuras atualizações, use: git add . && git commit -m 'mensagem' && git push")

if __name__ == "__main__":
    main()
