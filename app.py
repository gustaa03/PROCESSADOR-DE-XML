"""
Aplicação Principal - Processador de XMLs NFe/CTe
Ponto de entrada da aplicação
"""

import sys
from PySide6.QtWidgets import QApplication
from main_window import MainWindow, apply_light_soft_palette, THEME


def main():
    """Função principal da aplicação"""
    app = QApplication(sys.argv)
    
    # Aplica tema
    apply_light_soft_palette(app, THEME)
    
    # Cria e mostra a janela principal
    win = MainWindow()
    win.show()
    
    # Executa o loop de eventos
    sys.exit(app.exec())


if __name__ == "__main__":
    main()



    