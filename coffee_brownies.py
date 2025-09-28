import pgzrun
from pygame import Rect
from pgzero.actor import Actor
import random   

# tamanho da telinha do jogo
WIDTH = 800
HEIGHT = 600

# blocos do chão e plataformas
TILE_W = 64
TILE_H = 64
TILE_OVERLAP = 1

# aqui ficam os modos: menu, jogando, ganhando, perdendo, controle do som também, desligar e ligar
game_state = "menu"
sound_enabled = True
current_music = None  

# posição do mouse (para hover)
mouse_pos = (0, 0)

## controle das animações (se o boneco tá virado pra direita ou esquerda e tal)
current_frame = 0
frame_timer = 0
facing_right = True 

# botão de som dentro do jogo (canto superior direito)
INGAME_SOUND_RECT = Rect((WIDTH - 160, 20), (140, 40))

# botão de voltar no select
SELECT_BACK_RECT = Rect((20, HEIGHT - 70), (120, 40))

# botão de sair dentro do jogo
INGAME_EXIT_RECT = Rect((WIDTH - 160, 70), (140, 40))

# botoes do menu principal (start, som, sair)
button_w, button_h = 250, 60
buttons = {
    "start": Rect((WIDTH//2 - button_w//2, 200), (button_w, button_h)),
    "sound": Rect((WIDTH//2 - button_w//2, 300), (button_w, button_h)),
    "exit": Rect((WIDTH//2 - button_w//2, 400), (button_w, button_h)),
}

# # imagens do menu (fundo e personagens parados só de enfeite)
menu_bg = Actor("menu_game", (WIDTH//2, HEIGHT//2))
menu_char_left = Actor("ritha_persona", (120, HEIGHT//2 + 50))
menu_char_right = Actor("ramon_persona", (WIDTH - 120, HEIGHT//2 + 50))

# aqui eu coloco os bonecos principais (ramon e ritha), eles começam no meio da tela cada um de um lado (sprits e actors)
ramon = Actor("ramon_idle_0")
ramon.name = "ramon"

ritha = Actor("ritha_idle_0")
ritha.name = "ritha"

ramon.pos = (WIDTH//2 - 200, HEIGHT//2)
ritha.pos = (WIDTH//2 + 200, HEIGHT//2)

map_width = 3000  # largura do nosso mapa (muito maior que a tela)
background = Actor("background_level1", (WIDTH//2, HEIGHT//2))
selected_character = None
camera_x = 0

ramon_image = "ramon_idle_0"
ritha_image = "ritha_idle_0"

# gravidade, pulo e posição do pezinho 
gravity = 0.6
jump_strength = -15
# distância do centro do actor até a sola do pé
foot_offset = 80


STOMP_MIN_OVERLAP = 6  # pixels mínimos
STOMP_MIN_FALL_SPEED = 0.5  # velocidade mínima de queda para considerar stomp

# classe do jogador (move, pula, animação e etc)
class Player:
    def __init__(self, name, x, y):
        self.name = name
        self.actor = Actor(f"{name}_idle_0")
        self.actor.pos = (x, y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing_right = True
        self.frame_timer = 0
        self.speed = 3
        self.speed_boost = 0

    def update(self):
        global lives, score, selected_character, game_state

        
        self.vx = 0
        boost_amount = 2 if self.speed_boost > 0 else 0
        current_speed = self.speed + boost_amount

        if keyboard.left or keyboard.a:
            self.vx = -current_speed
        elif keyboard.right or keyboard.d:
            self.vx = current_speed
        self.actor.x += self.vx

        if self.speed_boost > 0:
            self.speed_boost -= 1

        
        half_w = self.actor.width / 2
        if self.actor.x < half_w:
            self.actor.x = half_w
        if self.actor.x > map_width - half_w:
            self.actor.x = map_width - half_w

        
        self.vy += gravity
        self.actor.y += self.vy

        
        prev_bottom = self.actor.y + foot_offset - self.vy
        self.on_ground = False
        for plat in platforms:
            plat_rect = plat._rect
            actor_left = self.actor.x - self.actor.width / 2
            actor_right = self.actor.x + self.actor.width / 2
            actor_bottom = self.actor.y + foot_offset

            if (actor_right > plat_rect.left) and (actor_left < plat_rect.right):
                
                if prev_bottom <= plat_rect.top and actor_bottom >= plat_rect.top and self.vy >= 0:
                    self.actor.y = int(plat_rect.top - foot_offset)
                    self.vy = 0
                    self.on_ground = True
                    break

        # jump
        if self.on_ground and (keyboard.space or keyboard.up):
            self.vy = jump_strength
            self.on_ground = False
            try:
                if sound_enabled:
                    sounds.jump.play()
            except Exception:
                pass

        # aqui escolhe a sprite certa dependendo se tá correndo ou pulando
        self._update_animation()

        # Se o jogador cair do mapa, ele perde uma vida.( fiz isso mas não deixei espaço para ele cair, só futuramente kkk)
        if self.actor.y > HEIGHT + 200:
            lives -= 1
            if lives > 0:
                ground_top = platforms[0]._rect.top
                self.actor.pos = (100, ground_top - foot_offset)
                self.vy = 0
            else:
                game_state = "defeat"
                selected_character = None
                try:
                    if sound_enabled:
                        sounds.defeat.play()
                        music.stop()
                except Exception:
                    pass

    def _update_animation(self):
        if not self.on_ground:
            # Pulo
            sprite_name = f"{self.name}_jump1" if self.facing_right else f"{self.name}_jump2"
        else:
            if self.vx == 0:
                self.frame_timer += 1
                cycle = (self.frame_timer // 30) % 5
                if self.facing_right:
                    if cycle == 0:
                        sprite_name = f"{self.name}_stopped2"
                    elif cycle == 1:
                        sprite_name = f"{self.name}_eyesbreathingright1"
                    elif cycle == 2:
                        sprite_name = f"{self.name}_eyesbreathingright2"
                    elif cycle == 3:
                        sprite_name = f"{self.name}_eyesbreathingright3"
                    else:
                        sprite_name = f"{self.name}_stopped2"
                else:
                    if cycle == 0:
                        sprite_name = f"{self.name}_stopped1"
                    elif cycle == 1:
                        sprite_name = f"{self.name}_eyesbreathingleft1"
                    elif cycle == 2:
                        sprite_name = f"{self.name}_eyesbreathingleft2"
                    elif cycle == 3:
                        sprite_name = f"{self.name}_eyesbreathingleft3"
                    else:
                        sprite_name = f"{self.name}_stopped1"
            elif self.vx > 0:
                self.facing_right = True
                self.frame_timer += 1
                sprite_name = f"{self.name}_rund1" if self.frame_timer % 20 < 10 else f"{self.name}_rund2"
            else:
                self.facing_right = False
                self.frame_timer += 1
                sprite_name = f"{self.name}_runl1" if self.frame_timer % 20 < 10 else f"{self.name}_runl2"

        self.actor.image = sprite_name
    def draw(self):
        screen.blit(
            self.actor.image,
            (self.actor.x - camera_x - self.actor.width // 2,
             self.actor.y - self.actor.height // 2)
        )

# inimigo basico que só anda de um lado pro outro
class Enemy:
    def __init__(self, name, x, y, patrol_distance=100, speed=2):
        self.base = name
        self.actor = Actor(f"{self.base}_right")
        self.actor.pos = (x, y)
        self.start_x = x
        self.patrol_distance = patrol_distance
        self.speed = speed
        self.direction = 1
        self.alive = True
        self.death_timer = 0

    def update(self):
        if not self.alive:
            if self.death_timer > 0:
                self.death_timer -= 1
            return

        # inimigo patrulhando na horizontal
        self.actor.x += self.speed * self.direction

        if self.actor.x > self.start_x + self.patrol_distance:
            self.direction = -1
        elif self.actor.x < self.start_x - self.patrol_distance:
            self.direction = 1

        self.actor.image = f"{self.base}_right" if self.direction == 1 else f"{self.base}_left"

    def draw(self):
        if self.alive or self.death_timer > 0:
            screen.blit(
                self.actor.image,
                (self.actor.x - camera_x - self.actor.width // 2,
                 self.actor.y - self.actor.height // 2)
            )


    def die(self):
        self.alive = False
        self.death_timer = 30
        try:
            self.actor.image = f"{self.base}_dead"
        except:
            pass
# chefão do jogo (tem vida e fica mudando de estado)
class Boss:
    def __init__(self, x, y, hp=5, speed=2):
        self.actor = Actor("boss1")
        self.actor.pos = (x, y)
        self.vy = 0.0
        self.hp = hp
        self.hp_max = hp
        self.alive = True
        self.speed = speed
        self.direction = 1  # 1 = direita, -1 = esquerda

        # estados: "walk", "stop", "attack"
        self.state = "walk"
        self.state_timer = 60  # frames até trocar de estado (~1s se update roda a 60fps)

        # controle de dano
        self.damage_timer = 0  

    def update(self):
        if not self.alive:
            return

        
        self.vy += gravity
        self.actor.y += self.vy
        for plat in platforms:
            plat_rect = plat._rect
            boss_bottom = self.actor.y + (self.actor.height / 2)
            prev_bottom = boss_bottom - self.vy
            if (self.actor.x + self.actor.width/2 > plat_rect.left) and (self.actor.x - self.actor.width/2 < plat_rect.right):
                if prev_bottom <= plat_rect.top and boss_bottom >= plat_rect.top and self.vy >= 0:
                    self.actor.y = int(plat_rect.top - self.actor.height / 2)
                    self.vy = 0
                    break

        
        if self.damage_timer > 0:
            self.damage_timer -= 1
            return

        # timer para trocar de estado
        self.state_timer -= 1
        if self.state_timer <= 0:
            if self.state == "walk":
                self.state = "stop"
                self.state_timer = 40
            elif self.state == "stop":
                self.state = "attack"
                self.state_timer = 40
            elif self.state == "attack":
                self.state = "walk"
                self.state_timer = random.randint(90, 150)

        # comportamento por estado
        if self.state == "walk":
            self.actor.x += self.speed * self.direction
            left_limit = 200
            right_limit = map_width - 200
            if self.actor.x < left_limit:
                self.direction = 1
                self.actor.x = left_limit
            elif self.actor.x > right_limit:
                self.direction = -1
                self.actor.x = right_limit

            if self.direction == 1:
                self.actor.image = "boss2_right" if (self.state_timer % 20 < 10) else "boss2_right2"
            else:
                self.actor.image = "boss1_left" if (self.state_timer % 20 < 10) else "boss1_left2"

        elif self.state == "stop":
            self.actor.image = "boss2" if self.direction == 1 else "boss1"

        elif self.state == "attack":
            self.actor.image = "boss2_attack" if self.direction == 1 else "boss1_attack"

    def draw(self):
        if self.alive:
            screen.blit(
                self.actor.image,
                (self.actor.x - camera_x - self.actor.width // 2,
                 self.actor.y - self.actor.height // 2)
            )

    def hit(self):
        self.hp -= 1
        # troca imagem para “tookdamage” e trava alguns frames
        if self.direction == 1:
            self.actor.image = "boss2_righttookdamage"
        else:
            self.actor.image = "boss1_righttookdamage"
        self.damage_timer = 15  # fica 15 frames piscando antes de voltar ao normal
        if self.hp <= 0:
            self.alive = False





# função que cria plataformas (repeti bloco várias vezes)
# reset do mundo, toda vez que começa ou reinicia
def create_platform(x_left, y_center, length):
    new_platform = []
    step = TILE_W - TILE_OVERLAP
    for i in range(length):
        cx = x_left + i * step + TILE_W / 2
        new_platform.append(Actor("platform_block", (cx, y_center)))
    return new_platform


platforms = []
items = []
powerups = []
enemies = []
boss = None
score = 0
lives = 3


def reset_game_world():
    global platforms, items, powerups, enemies, boss, score, lives

    # reset básicos
    score = 0
    lives = 3
    boss = None

    # plataformas base (chão contínuo)
    platforms = []
    step = TILE_W - TILE_OVERLAP
    for x in range(0, map_width + TILE_W, step):
        cx = x + TILE_W / 2
        cy = HEIGHT - TILE_H / 2
        platforms.append(Actor("ground_block", (cx, cy)))

    # plataformas adicionais
    platforms += create_platform(200, 400, 4)
    platforms += create_platform(500, 300, 3)
    platforms += create_platform(900, 380, 3)
    platforms += create_platform(1200, 320, 4)
    platforms += create_platform(1600, 420, 2)
    platforms += create_platform(2000, 400, 3)
    platforms += create_platform(2300, 350, 4)
    platforms += create_platform(2600, 300, 5)

    # itens
    items = [
        Actor("brownie_coin", (250, 360)),
        Actor("marshmallow_coin", (550, 260)),
        Actor("coffee_coin", (700, 460)),
        Actor("brownie_coin", (950, 340)),
        Actor("marshmallow_coin", (1250, 280)),
        Actor("coffee_coin", (1650, 380)),
        Actor("brownie_coin", (2050, 360)),
        Actor("marshmallow_coin", (2350, 310)),
        Actor("coffee_coin", (2650, 260))
    ]

    
    powerups = [
        Actor("golden_marshmallow", (1500, 260)),
    ]

    
    enemies = []
    positions = [600, 900, 1200, 1500, 1800, 2100, 2400, 2700]
    for i, x in enumerate(positions):
        y = HEIGHT - TILE_H - 40
        if i % 2 == 0:
            enemies.append(Enemy("enemy1", x, y, patrol_distance=120, speed=2))
        else:
            enemies.append(Enemy("enemy2", x, y, patrol_distance=100, speed=2))

    # boss fica None até todos inimigos morrerem
    boss = None

    return platforms, items, powerups, enemies, boss


platforms, items, powerups, enemies, boss = reset_game_world()

# aqui toca as musicas dependendo do estado do jogo (menu ou fase)
# função pra ligar e desligar o som (bem simples)
def start_music_for_state():
    global current_music
    if not sound_enabled:
        try:
            music.stop()
        except:
            pass
        current_music = None
        return

    if game_state in ("menu", "select"):
        track = "preview-5"
    elif game_state == "game":
        track = "level1"
    else:
        track = None

    if track is None:
        try:
            music.stop()
        except:
            pass
        current_music = None
    elif track != current_music:
        try:
            music.stop()
            music.play(track)
        except:
            pass
        current_music = track


def toggle_sound():
    global sound_enabled, current_music
    sound_enabled = not sound_enabled
    if not sound_enabled:
        try:
            music.stop()
        except Exception:
            pass
        current_music = None
    else:
        start_music_for_state()
        
start_music_for_state()
# desenha o menu
def draw_menu():
    screen.clear()
    menu_bg.draw()
    screen.draw.text("COFFEE & BROWNIES ADVENTURE",
                     center=(WIDTH//2, 100), fontsize=60,
                     color="white", owidth=2, ocolor="black")
    menu_char_left.draw()
    menu_char_right.draw()

    for name, rect in buttons.items():
        screen.draw.filled_rect(rect, (255, 230, 180))
        screen.draw.rect(rect, "black")
        label = "Start Game" if name == "start" else ("Sound: ON" if sound_enabled else "Sound: OFF") if name == "sound" else "Exit"
        screen.draw.text(label, center=rect.center, fontsize=40, color="black")
# desenha a tela de escolha de personagem
def draw_select():
    screen.clear()
    screen.fill((150, 200, 250))

    screen.draw.text("Select your character",
                     center=(WIDTH//2, 100),
                     fontsize=44, color="black")

    ramon_actor = Actor(ramon_image)
    ramon_actor.pos = ramon.pos
    ritha_actor = Actor(ritha_image)
    ritha_actor.pos = ritha.pos

    ramon_actor.draw()
    ritha_actor.draw()

    name_offset = 10
    ramon_name_y = ramon_actor.y + ramon_actor.height / 2 + name_offset
    ritha_name_y = ritha_actor.y + ritha_actor.height / 2 + name_offset

    screen.draw.text("Ramon",
                     center=(ramon_actor.x, ramon_name_y),
                     fontsize=28, color="black", owidth=1, ocolor="white")
    screen.draw.text("Ritha",
                     center=(ritha_actor.x, ritha_name_y),
                     fontsize=28, color="black", owidth=1, ocolor="white")

    screen.draw.filled_rect(INGAME_SOUND_RECT, (255, 230, 180))
    screen.draw.rect(INGAME_SOUND_RECT, "black")
    screen.draw.text(f"Sound: {'ON' if sound_enabled else 'OFF'}",
                     center=INGAME_SOUND_RECT.center, fontsize=20, color="black")
        # botão voltar
    screen.draw.filled_rect(SELECT_BACK_RECT, (255, 180, 180))
    screen.draw.rect(SELECT_BACK_RECT, "black")
    screen.draw.text("Back", center=SELECT_BACK_RECT.center, fontsize=22, color="black")

# desenha o jogo (fundo, plataformas, inimigos, jogador, UI)
def draw_game():
    screen.clear()

    bg_w = background.width
    bg_h = background.height
    x = 0
    while x < map_width:
        screen.blit(background.image, (x - camera_x, background.y - bg_h // 2))
        x += bg_w

    for p in platforms:
        screen.blit(p.image, (p.x - camera_x - p.width // 2, p.y - p.height // 2))

    for it in items:
        screen.blit(it.image, (it.x - camera_x - it.width // 2, it.y - it.height // 2))

    for pu in powerups:
        screen.blit(pu.image, (pu.x - camera_x - pu.width // 2, pu.y - pu.height // 2))

    for e in enemies:
        e.draw()

    
    if boss and boss.alive:
        boss.draw()

    if selected_character:
        selected_character.draw()

    # botão de som (fixo na tela)
    screen.draw.filled_rect(INGAME_SOUND_RECT, (255, 230, 180))
    screen.draw.rect(INGAME_SOUND_RECT, "black")
    screen.draw.text(f"Sound: {'ON' if sound_enabled else 'OFF'}",
                     center=INGAME_SOUND_RECT.center, fontsize=20, color="black")

    
    screen.draw.text(f"Score: {score}", topleft=(10, 10),
                     fontsize=40, color="white", owidth=1, ocolor="black")

    # corações logo abaixo do score
    heart_spacing = 70
    for i in range(lives):
        heart_x = 10 + i * heart_spacing
        heart_y = 60
        screen.blit("heart", (heart_x, heart_y))

    # barra de vida do boss
    if boss and boss.alive:
        bar_width = 300
        bar_height = 25
        bar_x = WIDTH // 2 - bar_width // 2
        bar_y = 20

        screen.draw.filled_rect(Rect((bar_x, bar_y), (bar_width, bar_height)), (100, 0, 0))

        hp_ratio = max(0.0, boss.hp / boss.hp_max)
        current_width = int(bar_width * hp_ratio)
        screen.draw.filled_rect(Rect((bar_x, bar_y), (current_width, bar_height)), (255, 0, 0))
        screen.draw.rect(Rect((bar_x, bar_y), (bar_width, bar_height)), "white")
        
            # botão sair (fixo na tela do jogo)
    screen.draw.filled_rect(INGAME_EXIT_RECT, (255, 180, 180))
    screen.draw.rect(INGAME_EXIT_RECT, "black")
    screen.draw.text("Exit", center=INGAME_EXIT_RECT.center, fontsize=20, color="black")


def draw():
    if game_state == "menu":
        draw_menu()
    elif game_state == "select":
        draw_select()
    elif game_state == "victory":
        screen.clear()
        screen.draw.text("YOU WON!", center=(WIDTH//2, HEIGHT//2),
                         fontsize=80, color="yellow", owidth=2, ocolor="black")
    elif game_state == "defeat":
        screen.clear()
        screen.draw.text("YOU LOST!", center=(WIDTH//2, HEIGHT//2),
                         fontsize=80, color="red", owidth=2, ocolor="black")
    else:
        draw_game()

# controles do mouse (clicar e passar por cima das coisas)
def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

def on_mouse_down(pos):
    global platforms, items, powerups
    global game_state, sound_enabled, selected_character, current_music, lives, score, enemies, boss

    if game_state == "menu":
        if buttons["start"].collidepoint(pos):
            game_state = "select"
            start_music_for_state()
            return
        if buttons["sound"].collidepoint(pos):
            toggle_sound()
            return
        if buttons["exit"].collidepoint(pos):
            exit()

    elif game_state == "select":
        if SELECT_BACK_RECT.collidepoint(pos):
            game_state = "menu"
            start_music_for_state()
            return
        
        if INGAME_SOUND_RECT.collidepoint(pos):
            toggle_sound()
            return
        # seleção de personagem (usa os Actors do menu)
        if ramon.collidepoint(pos):
            platforms, items, powerups, enemies, boss = reset_game_world()
            selected_character = Player("ramon", 100, 100)
        elif ritha.collidepoint(pos):
            platforms, items, powerups, enemies, boss = reset_game_world()
            selected_character = Player("ritha", 100, 100)

        if selected_character:
            ground_top = platforms[0]._rect.top
            selected_character.actor.pos = (100, ground_top - foot_offset)
            selected_character.vy = 0
            game_state = "game"
            start_music_for_state()
            return

    elif game_state in ("victory", "defeat"):
        # qualquer clique → volta ao menu e reseta o mundo
        game_state = "menu"
        lives = 3
        score = 0
        selected_character = None
        platforms, items, powerups, enemies, boss = reset_game_world()
        start_music_for_state()
        return

    elif game_state == "game":
        if INGAME_EXIT_RECT.collidepoint(pos):
            game_state = "menu"
            lives = 3
            score = 0
            selected_character = None
            platforms, items, powerups, enemies, boss = reset_game_world()
            start_music_for_state()
            return
        
        if INGAME_SOUND_RECT.collidepoint(pos):
            toggle_sound()
            return



# funções que verificam se o jogador bateu no inimigo ou no boss
def player_hits_enemy_top(player, enemy,):
    
    player_bottom = player.actor.y + foot_offset
    prev_bottom = player.actor.y + foot_offset - player.vy

    enemy_top = enemy.actor.y - enemy.actor.height / 2

    
    player_left = player.actor.x - player.actor.width / 2
    player_right = player.actor.x + player.actor.width / 2
    enemy_left = enemy.actor.x - enemy.actor.width / 2
    enemy_right = enemy.actor.x + enemy.actor.width / 2
    horizontal_overlap = min(player_right, enemy_right) - max(player_left, enemy_left)

    min_overlap = STOMP_MIN_OVERLAP

    if player.vy > STOMP_MIN_FALL_SPEED and prev_bottom <= enemy_top and player_bottom >= enemy_top and horizontal_overlap >= min_overlap:
        return True
    return False

def player_hits_enemy_side(player, enemy):
    #Retorna True se o jogador colidiu de lado com o inimigo (não stomp).
    player_left = player.actor.x - player.actor.width / 2
    player_right = player.actor.x + player.actor.width / 2
    enemy_left = enemy.actor.x - enemy.actor.width / 2
    enemy_right = enemy.actor.x + enemy.actor.width / 2

    enemy_top = enemy.actor.y - enemy.actor.height / 2
    player_bottom = player.actor.y + foot_offset

    # colisão lateral simples (considera direção de movimento)
    if player.vx > 0 and player_right >= enemy_left and player_left < enemy_left:
        if player_bottom > enemy_top:
            return True
    if player.vx < 0 and player_left <= enemy_right and player_right > enemy_right:
        if player_bottom > enemy_top:
            return True
    return False

def player_hits_boss_top(player, boss):
    player_bottom = player.actor.y + foot_offset
    prev_bottom = player.actor.y + foot_offset - player.vy
    boss_top = boss.actor.y - boss.actor.height / 2

    player_left = player.actor.x - player.actor.width / 2
    player_right = player.actor.x + player.actor.width / 2
    boss_left = boss.actor.x - boss.actor.width / 2
    boss_right = boss.actor.x + boss.actor.width / 2
    horizontal_overlap = min(player_right, boss_right) - max(player_left, boss_left)

    return (
        player.vy > STOMP_MIN_FALL_SPEED
        and prev_bottom <= boss_top
        and player_bottom >= boss_top
        and horizontal_overlap >= STOMP_MIN_OVERLAP
    )

def player_hits_boss_side(player, boss):
    #Retorna True se o jogador colidiu de lado com o boss.
    player_left = player.actor.x - player.actor.width / 2
    player_right = player.actor.x + player.actor.width / 2
    boss_left = boss.actor.x - boss.actor.width / 2
    boss_right = boss.actor.x + boss.actor.width / 2

    boss_top = boss.actor.y - boss.actor.height / 2
    player_bottom = player.actor.y + foot_offset

    if player.vx > 0 and player_right >= boss_left and player_left < boss_left:
        if player_bottom > boss_top:
            return True
    if player.vx < 0 and player_left <= boss_right and player_right > boss_right:
        if player_bottom > boss_top:
            return True
    return False

# função que roda todo frame e atualiza o jogo inteiro
def update():
    global score, ramon_image, ritha_image, camera_x, lives, game_state, selected_character, boss, enemies

    # seleção
    if game_state == "select":
        if ramon.collidepoint(mouse_pos):
            ramon_image = "ramon_idle_1"
        else:
            ramon_image = "ramon_idle_0"

        if ritha.collidepoint(mouse_pos):
            ritha_image = "ritha_idle_1"
        else:
            ritha_image = "ritha_idle_0"
        return

    # se não está no jogo, não atualiza lógica do world
    if game_state != "game" or not selected_character:
        return

   # aqui atualiza o jogador
    selected_character.update()

    # camera seguindo o boneco
    camera_x = int(selected_character.actor.x - WIDTH // 2)
    max_camera = max(0, map_width - WIDTH)
    camera_x = max(0, min(camera_x, max_camera))

    # coleta de itens e aumenta o score
    for item in items[:]:
        if selected_character.actor.colliderect(item):
            if "brownie" in item.image:
                score += 3
            elif "marshmallow" in item.image:
                score += 5
            elif "coffee" in item.image:
                score += 7
            else:
                score += 1
            items.remove(item)
            try:
                if sound_enabled:
                    sounds.coin.play()
            except Exception:
                pass

    # coleta de powerups
    for pu in powerups[:]:
        if selected_character.actor.colliderect(pu):
            powerups.remove(pu)
            score += 10
            selected_character.speed_boost = 900  # boost por 15 segundos (900 frames a 60fps)
            try:
                if sound_enabled:
                    sounds.powerup.play()
            except Exception:
                pass

    # atualiza inimigos e colisões
    for enemy in enemies[:]:
        enemy.update()

        if enemy.alive and selected_character.actor.colliderect(enemy.actor):
            if player_hits_enemy_top(selected_character, enemy):
                enemy.die()
                selected_character.vy = jump_strength
                score += 5
            elif player_hits_enemy_side(selected_character, enemy):
                lives -= 1
                if lives > 0:
                    ground_top = platforms[0]._rect.top
                    selected_character.actor.pos = (100, ground_top - foot_offset)
                    selected_character.vy = 0
                else:
                    game_state = "defeat"
                    selected_character = None
                    try:
                        if sound_enabled:
                            sounds.defeat.play()
                            music.stop()
                    except Exception:
                        pass
                break

    # limpeza de inimigos mortos
    for enemy in enemies[:]:
        if not enemy.alive and enemy.death_timer <= 0:
            enemies.remove(enemy)

    # spawna o boss apenas se estiver no estado game E lista de inimigos vazia E boss é None
    if game_state == "game" and not enemies and boss is None:
        # posicione o boss sobre o chão (procura plataforma mais próxima no x)
        spawn_x = map_width - 400
        # encontra plataforma sob spawn_x
        spawn_y = HEIGHT - TILE_H - 40
        for plat in platforms:
            if abs(plat.x - spawn_x) < TILE_W * 2:
                spawn_y = plat.y - plat.height / 2 - (Actor("boss1").height / 2)
                break
        boss = Boss(spawn_x, spawn_y, hp=6, speed=2)

    # atualiza o boss
    if boss and boss.alive:
        boss.update()
        if selected_character and selected_character.actor.colliderect(boss.actor):
            # usa mesmas checagens de stomp/lado
            if player_hits_boss_top(selected_character, boss):
                boss.hit()
                try:
                    if sound_enabled:
                        sounds.enemy_die.play()
                except Exception:
                    pass
                selected_character.vy = jump_strength
                score += 20

            elif player_hits_boss_side(selected_character, boss):
                lives -= 1
                if lives > 0:
                    ground_top = platforms[0]._rect.top
                    selected_character.actor.pos = (100, ground_top - foot_offset)
                    selected_character.vy = 0
                else:
                    game_state = "defeat"
                    selected_character = None
                    try:
                        if sound_enabled:
                            sounds.defeat.play()
                            music.stop()
                    except Exception:
                        pass

    if boss and not boss.alive:
        game_state = "victory"
        try:
            if sound_enabled:
                sounds.victory.play()
                music.stop()

        except Exception:
            pass
# começa o jogo (tão pequeno e tão importante kkk)
pgzrun.go()
