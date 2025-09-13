"""
Exemplo de como usar o sistema modular de NPCs
"""

import pygame
import sys
from npc_manager import NPCManager

def get_frames(sheet, cols, rows, width, height):
    """Função auxiliar para cortar frames do spritesheet"""
    frames = []
    for row in range(rows):
        for col in range(cols):
            rect = pygame.Rect(col * width, row * height, width, height)
            frame = sheet.subsurface(rect)
            frames.append(frame)
    return frames

def main():
    pygame.init()
    
    # Configurações da tela
    LARGURA, ALTURA = 800, 600
    TELA = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Sistema Modular de NPCs")
    
    clock = pygame.time.Clock()
    FPS = 60
    
    # Carregar spritesheet
    spritesheet = pygame.image.load("player/sheet.png").convert_alpha()
    frames = get_frames(spritesheet, 2, 3, 32, 32)
    
    # Criar gerenciador de NPCs
    npc_manager = NPCManager(frames)
    
    # Configurar áreas customizadas
    npc_manager.add_custom_area('centro', 300, 500, 200, 400)
    npc_manager.add_custom_area('canto_superior_esquerdo', 50, 200, 50, 150)
    
    # Spawnar NPCs em diferentes áreas
    npc_manager.spawn_npcs_in_area('superior', count=2, velocidade=1.5)
    npc_manager.spawn_npcs_in_area('inferior', count=3, velocidade=2.5)
    npc_manager.spawn_npcs_in_area('esquerda', count=1, velocidade=1.0)
    npc_manager.spawn_npcs_in_area('direita', count=2, velocidade=3.0)
    npc_manager.spawn_npcs_in_area('centro', count=1, velocidade=2.0)
    npc_manager.spawn_npcs_in_area('canto_superior_esquerdo', count=1, velocidade=1.8)
    
    # Adicionar NPC individual em posição específica
    npc_especial = npc_manager.add_npc(400, 300, 'centro', velocidade=4)
    
    print(f"Total de NPCs spawnados: {npc_manager.get_npc_count()}")
    
    # Loop principal
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Exemplo: adicionar NPC com tecla
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    npc_manager.spawn_npcs_in_area('superior', count=1, velocidade=2)
                    print(f"Novo NPC adicionado! Total: {npc_manager.get_npc_count()}")
                
                # Exemplo: remover todos os NPCs
                if event.key == pygame.K_r:
                    npc_manager.clear_all()
                    print("Todos os NPCs removidos!")
        
        # Atualizar todos os NPCs
        npc_manager.update_all()
        
        # Desenhar
        TELA.fill((255, 255, 255))
        npc_manager.draw_all(TELA)
        
        # Desenhar informações na tela
        font = pygame.font.Font(None, 36)
        text = font.render(f"NPCs: {npc_manager.get_npc_count()}", True, (0, 0, 0))
        TELA.blit(text, (10, 10))
        
        text2 = font.render("SPACE: Adicionar NPC | R: Remover todos", True, (0, 0, 0))
        TELA.blit(text2, (10, 50))
        
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()

