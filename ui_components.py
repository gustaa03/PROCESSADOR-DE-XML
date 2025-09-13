"""
Módulo de Componentes de Interface
Componentes reutilizáveis para a interface gráfica
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from typing import Dict, List, Callable, Any

class FieldSelector:
    """Componente para seleção de campos"""
    
    def __init__(self, parent, title: str, fields: List[str], field_names: Dict[str, str]):
        self.parent = parent
        self.title = title
        self.fields = fields
        self.field_names = field_names
        self.selected_fields = []
        self.checkboxes = {}
        
        self.create_widget()
    
    def create_widget(self):
        """Cria o widget de seleção"""
        # Frame principal
        self.frame = ctk.CTkFrame(self.parent)
        
        # Título
        title_label = ctk.CTkLabel(
            self.frame,
            text=self.title,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=10)
        
        # Frame com scroll para os checkboxes
        self.scroll_frame = ctk.CTkScrollableFrame(self.frame)
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Cria checkboxes para cada campo
        for field in self.fields:
            var = tk.BooleanVar()
            display_name = self.field_names.get(field, field.replace('_', ' ').title())
            
            checkbox = ctk.CTkCheckBox(
                self.scroll_frame,
                text=display_name,
                variable=var,
                command=lambda f=field, v=var: self.on_field_toggle(f, v)
            )
            checkbox.pack(anchor="w", padx=20, pady=5)
            self.checkboxes[field] = var
    
    def on_field_toggle(self, field: str, var: tk.BooleanVar):
        """Callback quando um campo é marcado/desmarcado"""
        if var.get():
            if field not in self.selected_fields:
                self.selected_fields.append(field)
        else:
            if field in self.selected_fields:
                self.selected_fields.remove(field)
    
    def select_all(self):
        """Seleciona todos os campos"""
        self.selected_fields = self.fields.copy()
        for field, var in self.checkboxes.items():
            var.set(True)
    
    def clear_all(self):
        """Limpa seleção de todos os campos"""
        self.selected_fields = []
        for var in self.checkboxes.values():
            var.set(False)
    
    def get_selected_fields(self) -> List[str]:
        """Retorna campos selecionados"""
        return self.selected_fields.copy()

class DataTable:
    """Componente de tabela de dados"""
    
    def __init__(self, parent, columns: List[str]):
        self.parent = parent
        self.columns = columns
        self.data = []
        
        self.create_widget()
    
    def create_widget(self):
        """Cria o widget da tabela"""
        # Frame principal
        self.frame = ctk.CTkFrame(self.parent)
        
        # Frame para Treeview com scrollbars
        self.tree_frame = ctk.CTkFrame(self.frame)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview
        self.tree = ttk.Treeview(self.tree_frame, show="headings", columns=self.columns)
        
        # Scrollbars
        self.v_scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.h_scrollbar = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        
        # Configura scrollbars
        self.tree.configure(yscrollcommand=self.v_scrollbar.set, xscrollcommand=self.h_scrollbar.set)
        
        # Posiciona elementos
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.v_scrollbar.grid(row=0, column=1, sticky="ns")
        self.h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        # Configura grid
        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)
        
        # Configura colunas
        for col in self.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, minwidth=100)
        
        # Configura estilo da tabela
        style = ttk.Style()
        style.theme_use('default')
        
        # Configura cores do Treeview
        style.configure(
            "Treeview",
            background="#ffffff",
            foreground="black",
            rowheight=25,
            fieldbackground="#ffffff"
        )
        
        # Configura cores do cabeçalho
        style.configure(
            "Treeview.Heading",
            background="#2b2b2b",  # Cinza escuro para combinar com o tema dark
            foreground="white",
            relief="flat",
            font=("Arial", 10, "bold")
        )
        
        # Configura hover do cabeçalho
        style.map(
            "Treeview.Heading",
            background=[("active", "#404040")],  # Cinza mais claro no hover
            foreground=[("active", "white")]
        )
        
        # Configura cores de seleção
        style.map(
            "Treeview",
            background=[("selected", "#0078d7")],
            foreground=[("selected", "white")]
        )
    
    def update_data(self, data: List[Dict[str, Any]]):
        """Atualiza dados da tabela"""
        # Limpa dados existentes
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Adiciona novos dados com cores alternadas
        for i, row in enumerate(data):
            values = [row.get(col, '') for col in self.columns]
            item = self.tree.insert('', 'end', values=values)
            
            # Aplica cores alternadas (zebra striping)
            if i % 2 == 0:
                # Linha par - fundo branco
                self.tree.tag_configure(f'row_{i}', background='white', foreground='black')
            else:
                # Linha ímpar - fundo cinza claro
                self.tree.tag_configure(f'row_{i}', background='#f0f0f0', foreground='black')
            
            # Aplica a tag à linha
            self.tree.item(item, tags=(f'row_{i}',))
        
        self.data = data
    
    def bind_double_click(self, callback: Callable):
        """Vincula callback para duplo clique"""
        self.tree.bind("<Double-1>", callback)
    
    def get_selected_item(self) -> Dict[str, Any]:
        """Retorna item selecionado"""
        selection = self.tree.selection()
        if not selection:
            return {}
        
        item = selection[0]
        values = self.tree.item(item, 'values')
        
        return dict(zip(self.columns, values))

class StatusBar:
    """Barra de status"""
    
    def __init__(self, parent):
        self.parent = parent
        self.create_widget()
    
    def create_widget(self):
        """Cria o widget da barra de status"""
        self.frame = ctk.CTkFrame(self.parent)
        
        self.status_label = ctk.CTkLabel(
            self.frame,
            text="Pronto",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="left", padx=10, pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(self.frame)
        self.progress_bar.pack(side="right", padx=10, pady=5)
        self.progress_bar.set(0)
        self.progress_bar.pack_forget()  # Esconde inicialmente
    
    def set_status(self, message: str):
        """Define mensagem de status"""
        self.status_label.configure(text=message)
    
    def show_progress(self, value: float = 0):
        """Mostra barra de progresso"""
        self.progress_bar.pack(side="right", padx=10, pady=5)
        self.progress_bar.set(value)
    
    def hide_progress(self):
        """Esconde barra de progresso"""
        self.progress_bar.pack_forget()

class ActionButtons:
    """Conjunto de botões de ação"""
    
    def __init__(self, parent, actions: Dict[str, Callable]):
        self.parent = parent
        self.actions = actions
        self.buttons = {}
        
        self.create_widget()
    
    def create_widget(self):
        """Cria o widget dos botões"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Cria botões para cada ação
        for i, (text, callback) in enumerate(self.actions.items()):
            button = ctk.CTkButton(
                self.frame,
                text=text,
                command=callback,
                height=40,
                font=ctk.CTkFont(size=14)
            )
            button.pack(side="left", padx=10, pady=10)
            self.buttons[text] = button
    
    def enable_button(self, button_text: str):
        """Habilita um botão"""
        if button_text in self.buttons:
            self.buttons[button_text].configure(state="normal")
    
    def disable_button(self, button_text: str):
        """Desabilita um botão"""
        if button_text in self.buttons:
            self.buttons[button_text].configure(state="disabled")
    
    def update_button_text(self, button_text: str, new_text: str):
        """Atualiza texto de um botão"""
        if button_text in self.buttons:
            self.buttons[button_text].configure(text=new_text)
