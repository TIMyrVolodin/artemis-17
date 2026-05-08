import pygame
import sys
import math

# ---------------- НАЛАШТУВАННЯ ----------------
FPS = 60
INTRO_HOLD_TIME = 2000

# ---------------- ГЛОБАЛЬНІ ЗМІННІ ----------------
music_volume = 0.5
text_size = 40
typing_speed = 40
FORCE_LOBBY = False
SKIP_TO_SCENE = None                # для продовження після завантаження

# збереження
saves = [None] * 8
current_scene_name = ""
current_phrases = []                # зберігаємо список фраз поточної сцени
current_phrase_index = 0
current_bg = None                   # поточне тло
current_music = None                # поточний музичний файл

# ---------------- ІНІЦІАЛІЗАЦІЯ ----------------
pygame.init()
pygame.mixer.init()
pygame.mixer.music.set_volume(music_volume)

info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("Artemis 17")
clock = pygame.time.Clock()

# ---------------- ШРИФТИ ----------------
font_huge = pygame.font.SysFont("arial", 72)
font_big = pygame.font.SysFont("arial", 52)
font_mid = pygame.font.SysFont("arial", 40)
font_small = pygame.font.SysFont("arial", 28)
font_very_small = pygame.font.SysFont("arial", 20)
font_tiny = pygame.font.SysFont("arial", 16)

def get_dialog_font():
    return pygame.font.SysFont("arial", text_size)

def load_artemis_font(size, bold=False):
    try:
        return pygame.font.Font("Artemis17.ttf", size)
    except:
        return pygame.font.SysFont("arial", size, bold=bold)

title_font = load_artemis_font(90)
subtitle_font = load_artemis_font(44)

# ---------------- ЗВУКИ ----------------
def play_sound(file, volume=1.0):
    try:
        sound = pygame.mixer.Sound(file)
        sound.set_volume(volume)
        sound.play()
        return sound
    except:
        return None

def play_music(file, fade_ms=1000):
    global current_music
    if file == current_music:
        return                                      # уже грає потрібний трек
    pygame.mixer.music.fadeout(fade_ms)
    pygame.time.delay(fade_ms)
    try:
        pygame.mixer.music.load(file)
        pygame.mixer.music.set_volume(music_volume)
        pygame.mixer.music.play(-1, fade_ms=fade_ms)
        current_music = file
    except:
        current_music = None

def stop_music(fade_ms=500):
    global current_music
    pygame.mixer.music.fadeout(fade_ms)
    current_music = None

def set_scene_music(file_or_none):
    if file_or_none is None:
        stop_music()
    else:
        play_music(file_or_none)

# ---------------- ЛОБІ РЕСУРСИ ----------------
try:
    lobby_bg = pygame.image.load("assets/image/lobby_bg.png").convert()
    lobby_bg = pygame.transform.scale(lobby_bg, (WIDTH, HEIGHT))
except:
    lobby_bg = pygame.Surface((WIDTH, HEIGHT))
    lobby_bg.fill((20, 25, 40))

def crop_transparent(image):
    if image.get_alpha() is None:
        return image
    mask = pygame.mask.from_surface(image)
    if mask.count() == 0:
        return image
    rects = mask.get_bounding_rects()
    if not rects:
        return image
    r = rects[0]
    return image.subsurface(r).copy()

MAX_BUTTON_WIDTH = 480
HOVER_SCALE = 1.05

def load_button_image(path, text):
    try:
        img = pygame.image.load(path).convert_alpha()
        img = crop_transparent(img)
        if img.get_width() > MAX_BUTTON_WIDTH:
            ratio = MAX_BUTTON_WIDTH / img.get_width()
            new_w = MAX_BUTTON_WIDTH
            new_h = int(img.get_height() * ratio)
            img = pygame.transform.smoothscale(img, (new_w, new_h))
        return img
    except:
        w, h = 300, 70
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(surf, (60, 60, 80, 200), surf.get_rect(), border_radius=12)
        pygame.draw.rect(surf, (100, 100, 140, 200), surf.get_rect().inflate(-4, -4), border_radius=10)
        pygame.draw.rect(surf, (200, 200, 220, 200), surf.get_rect(), 3, border_radius=12)
        txt = font_mid.render(text, True, (255, 255, 255))
        txt_rect = txt.get_rect(center=(w//2, h//2))
        surf.blit(txt, txt_rect)
        return surf

btn_new_game_img = load_button_image("assets/image/btn_new_game.png", "НОВА ГРА")
btn_load_img = load_button_image("assets/image/btn_load.png", "ЗБЕРЕЖЕННЯ ЗАВАНТАЖЕНЬ")
btn_settings_img = load_button_image("assets/image/btn_settings.png", "НАЛАШТУВАННЯ")
btn_exit_img = load_button_image("assets/image/btn_exit.png", "ВИХІД")

BTN_W = btn_new_game_img.get_width()
BTN_H = btn_new_game_img.get_height()
BTN_GAP = 16
start_y = HEIGHT//2 - 60

new_game_rect = pygame.Rect(WIDTH//2 - BTN_W//2, start_y, BTN_W, BTN_H)
load_rect = pygame.Rect(WIDTH//2 - BTN_W//2, start_y + BTN_H + BTN_GAP, BTN_W, BTN_H)
settings_rect = pygame.Rect(WIDTH//2 - BTN_W//2, start_y + 2*(BTN_H + BTN_GAP), BTN_W, BTN_H)
exit_rect = pygame.Rect(WIDTH//2 - BTN_W//2, start_y + 3*(BTN_H + BTN_GAP), BTN_W, BTN_H)

hover_state = {"new_game": False, "load": False, "settings": False, "exit": False}

def draw_lobby(button_alpha=255):
    screen.blit(lobby_bg, (0, 0))
    mouse_x, mouse_y = pygame.mouse.get_pos()
    ui_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ui_surf.fill((0, 0, 0, 0))

    title = title_font.render("Artemis 17", True, (255, 215, 0))
    title_shadow = title_font.render("Artemis 17", True, (80, 70, 0))
    title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 250))
    shadow_rect = title_rect.move(5, 5)
    ui_surf.blit(title_shadow, shadow_rect)
    ui_surf.blit(title, title_rect)

    subtitle = subtitle_font.render("escape from myself", True, (180, 180, 220))
    sub_rect = subtitle.get_rect(center=(WIDTH//2, HEIGHT//2 - 180))
    ui_surf.blit(subtitle, sub_rect)

    def draw_hover_button(img, rect, hover_key):
        nonlocal mouse_x, mouse_y
        is_hover = rect.collidepoint(mouse_x, mouse_y)
        if is_hover and not hover_state[hover_key]:
            play_sound("assets/sound/esc.mp3", 0.3)
            hover_state[hover_key] = True
        elif not is_hover:
            hover_state[hover_key] = False
        if is_hover:
            scaled_w = int(rect.w * HOVER_SCALE)
            scaled_h = int(rect.h * HOVER_SCALE)
            scaled_img = pygame.transform.smoothscale(img, (scaled_w, scaled_h))
            scaled_rect = scaled_img.get_rect(center=rect.center)
            ui_surf.blit(scaled_img, scaled_rect)
        else:
            ui_surf.blit(img, rect)

    draw_hover_button(btn_new_game_img, new_game_rect, "new_game")
    draw_hover_button(btn_load_img, load_rect, "load")
    draw_hover_button(btn_settings_img, settings_rect, "settings")
    draw_hover_button(btn_exit_img, exit_rect, "exit")

    hint = font_small.render("ESC - налаштування", True, (150, 150, 180))
    hint_rect = hint.get_rect(center=(WIDTH//2, 40))
    ui_surf.blit(hint, hint_rect)
    ui_surf.set_alpha(button_alpha)
    screen.blit(ui_surf, (0, 0))

# ---------------- НАЛАШТУВАННЯ (з кнопкою збереження) ----------------
def settings_menu(in_lobby=True):
    global music_volume, text_size, typing_speed, FORCE_LOBBY
    vol_slider_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 120, 500, 10)
    vol_knob_rect = pygame.Rect(vol_slider_rect.x + int(vol_slider_rect.width * music_volume) - 10, vol_slider_rect.y - 10, 20, 30)

    min_text_size = 20
    max_text_size = 60
    text_slider_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 20, 500, 10)
    text_ratio = (text_size - min_text_size) / (max_text_size - min_text_size)
    text_knob_rect = pygame.Rect(text_slider_rect.x + int(text_slider_rect.width * text_ratio) - 10, text_slider_rect.y - 10, 20, 30)

    min_speed = 10
    max_speed = 100
    speed_slider_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 + 80, 500, 10)
    speed_ratio = (typing_speed - min_speed) / (max_speed - min_speed)
    speed_knob_rect = pygame.Rect(speed_slider_rect.x + int(speed_slider_rect.width * speed_ratio) - 10, speed_slider_rect.y - 10, 20, 30)

    dragging_vol = False
    dragging_text = False
    dragging_speed = False

    back_btn_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT - 280, 300, 60)
    main_menu_btn_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT - 210, 300, 60)
    save_btn_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT - 140, 300, 60)
    exit_btn_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT - 70, 300, 60)

    while True:
        clock.tick(FPS)
        screen.fill((0, 0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    play_sound("assets/sound/esc.mp3", 0.5)
                    return "back"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if vol_knob_rect.collidepoint(event.pos): dragging_vol = True
                elif text_knob_rect.collidepoint(event.pos): dragging_text = True
                elif speed_knob_rect.collidepoint(event.pos): dragging_speed = True
                elif back_btn_rect.collidepoint(event.pos):
                    play_sound("assets/sound/esc.mp3", 0.5)
                    return "back"
                elif not in_lobby and main_menu_btn_rect.collidepoint(event.pos):
                    FORCE_LOBBY = True
                    return "back"
                elif not in_lobby and save_btn_rect.collidepoint(event.pos):
                    load_game_menu(mode="save")
                elif not in_lobby and exit_btn_rect.collidepoint(event.pos):
                    pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONUP:
                dragging_vol = dragging_text = dragging_speed = False
            if event.type == pygame.MOUSEMOTION:
                if dragging_vol:
                    x = max(vol_slider_rect.x, min(event.pos[0], vol_slider_rect.x + vol_slider_rect.width))
                    vol_knob_rect.centerx = x
                    music_volume = (vol_knob_rect.centerx - vol_slider_rect.x) / vol_slider_rect.width
                    pygame.mixer.music.set_volume(music_volume)
                elif dragging_text:
                    x = max(text_slider_rect.x, min(event.pos[0], text_slider_rect.x + text_slider_rect.width))
                    text_knob_rect.centerx = x
                    ratio = (text_knob_rect.centerx - text_slider_rect.x) / text_slider_rect.width
                    text_size = int(min_text_size + ratio * (max_text_size - min_text_size))
                elif dragging_speed:
                    x = max(speed_slider_rect.x, min(event.pos[0], speed_slider_rect.x + speed_slider_rect.width))
                    speed_knob_rect.centerx = x
                    ratio = (speed_knob_rect.centerx - speed_slider_rect.x) / speed_slider_rect.width
                    typing_speed = int(min_speed + ratio * (max_speed - min_speed))

        title = font_big.render("Налаштування", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))
        esc_hint = font_small.render("ESC - закрити налаштування", True, (150, 150, 150))
        screen.blit(esc_hint, esc_hint.get_rect(center=(WIDTH // 2, 130)))

        vol_label = font_mid.render("Гучність музики", True, (200, 200, 200))
        screen.blit(vol_label, vol_label.get_rect(center=(WIDTH//2, HEIGHT//2 - 170)))
        pygame.draw.rect(screen, (120, 120, 120), vol_slider_rect)
        pygame.draw.rect(screen, (200, 200, 255), vol_knob_rect)
        vol_percent = int(music_volume * 100)
        vol_txt = font_mid.render(f"{vol_percent}%", True, (255, 255, 255))
        screen.blit(vol_txt, (vol_slider_rect.right + 20, vol_slider_rect.y - 5))

        text_label = font_mid.render("Розмір тексту", True, (200, 200, 200))
        screen.blit(text_label, text_label.get_rect(center=(WIDTH//2, HEIGHT//2 - 70)))
        pygame.draw.rect(screen, (120, 120, 120), text_slider_rect)
        pygame.draw.rect(screen, (200, 200, 255), text_knob_rect)
        text_txt = font_mid.render(f"{text_size}", True, (255, 255, 255))
        screen.blit(text_txt, (text_slider_rect.right + 20, text_slider_rect.y - 5))

        speed_label = font_mid.render("Швидкість тексту", True, (200, 200, 200))
        screen.blit(speed_label, speed_label.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))
        pygame.draw.rect(screen, (120, 120, 120), speed_slider_rect)
        pygame.draw.rect(screen, (200, 200, 255), speed_knob_rect)
        speed_txt = font_mid.render(f"{typing_speed}", True, (255, 255, 255))
        screen.blit(speed_txt, (speed_slider_rect.right + 20, speed_slider_rect.y - 5))

        draw_generic_button(screen, back_btn_rect, "Назад", font_mid)
        if not in_lobby:
            draw_generic_button(screen, main_menu_btn_rect, "Головне меню", font_mid)
            draw_generic_button(screen, save_btn_rect, "Зберегти", font_mid)
            draw_generic_button(screen, exit_btn_rect, "Вийти з гри", font_mid)

        pygame.display.update()

def draw_generic_button(surf, rect, text, font):
    pygame.draw.rect(surf, (60, 60, 80), rect, border_radius=12)
    pygame.draw.rect(surf, (200, 200, 220), rect, 3, border_radius=12)
    txt = font.render(text, True, (255, 255, 255))
    txt_rect = txt.get_rect(center=rect.center)
    surf.blit(txt, txt_rect)

# ---------------- МЕНЮ ЗАВАНТАЖЕННЯ / ЗБЕРЕЖЕННЯ ----------------
def load_game_menu(mode="load"):
    load_bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(80 + 100 * ratio); g = int(20 + 80 * ratio); b = int(10 + 50 * ratio)
        pygame.draw.line(load_bg, (min(r,255), min(g,255), min(b,255)), (0, y), (WIDTH, y))

    slots_per_page = 4
    total_slots = 8
    total_pages = 2
    current_page = 0

    slot_w, slot_h = 320, 240
    margin_x = (WIDTH - slot_w * 2) // 3
    margin_top = 140
    margin_bottom = 120

    page_btn_w = 60
    page_btn_h = 50
    page_btns_y = 70
    page1_rect = pygame.Rect(WIDTH//2 - 70, page_btns_y, page_btn_w, page_btn_h)
    page2_rect = pygame.Rect(WIDTH//2 + 10, page_btns_y, page_btn_w, page_btn_h)
    back_btn = pygame.Rect(WIDTH//2 - 80, HEIGHT - 70, 160, 50)

    slot_hover_state = [False] * slots_per_page
    editing_slot = None
    edit_text = ""

    while True:
        clock.tick(FPS)
        mouse_x, mouse_y = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if editing_slot is not None:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if edit_text:
                            saves[editing_slot]['note'] = edit_text
                        editing_slot = None
                        edit_text = ""
                    elif event.key == pygame.K_BACKSPACE:
                        edit_text = edit_text[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        editing_slot = None
                        edit_text = ""
                    else:
                        if len(edit_text) < 30 and event.unicode.isprintable():
                            edit_text += event.unicode
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if editing_slot is not None:
                        editing_slot = None
                        edit_text = ""
                    else:
                        return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn.collidepoint(event.pos):
                    if editing_slot is not None:
                        editing_slot = None; edit_text = ""
                    else:
                        return
                if page1_rect.collidepoint(event.pos): current_page = 0
                if page2_rect.collidepoint(event.pos): current_page = 1
                for i in range(slots_per_page):
                    slot_index = current_page * slots_per_page + i
                    if slot_index >= total_slots: continue
                    row = i // 2; col = i % 2
                    sx = margin_x + col * (slot_w + margin_x)
                    sy = margin_top + row * (slot_h + margin_bottom//2)
                    slot_rect = pygame.Rect(sx, sy, slot_w, slot_h)
                    if slot_rect.collidepoint(event.pos):
                        if mode == "save":
                            if saves[slot_index] is not None:
                                editing_slot = slot_index
                                edit_text = saves[slot_index].get('note', '')
                            else:
                                save_game(slot_index)
                        else:  # load
                            if saves[slot_index] is not None:
                                load_game(slot_index)
                                return
                    # кнопка видалення (збільшена, внизу справа)
                    if saves[slot_index] is not None:
                        del_rect = pygame.Rect(slot_rect.right - 35, slot_rect.bottom - 35, 30, 30)
                        if del_rect.collidepoint(event.pos):
                            saves[slot_index] = None
                            if editing_slot == slot_index: editing_slot = None

        screen.blit(load_bg, (0, 0))
        draw_page_button(screen, page1_rect, "1", current_page == 0)
        draw_page_button(screen, page2_rect, "2", current_page == 1)

        for i in range(slots_per_page):
            slot_index = current_page * slots_per_page + i
            if slot_index >= total_slots: continue
            row = i // 2; col = i % 2
            sx = margin_x + col * (slot_w + margin_x)
            sy = margin_top + row * (slot_h + margin_bottom//2)
            slot_rect = pygame.Rect(sx, sy, slot_w, slot_h)

            is_hover = slot_rect.collidepoint(mouse_x, mouse_y)
            if is_hover and not slot_hover_state[i]:
                play_sound("assets/sound/esc.mp3", 0.2)
                slot_hover_state[i] = True
            elif not is_hover: slot_hover_state[i] = False

            color = (70, 30, 30) if not is_hover else (100, 50, 50)
            border_color = (180, 100, 100) if not is_hover else (255, 150, 150)
            pygame.draw.rect(screen, color, slot_rect, border_radius=15)
            pygame.draw.rect(screen, border_color, slot_rect, 3, border_radius=15)

            if saves[slot_index] is not None:
                # мініатюра фону (верхня частина)
                thumb_height = int(slot_h * 0.6)
                thumb = pygame.transform.scale(saves[slot_index]['bg'], (slot_w - 20, thumb_height))
                screen.blit(thumb, (slot_rect.x + 10, slot_rect.y + 10))

                # нотатка (нижня частина)
                note_rect = pygame.Rect(slot_rect.x + 10, slot_rect.y + 10 + thumb_height + 5,
                                        slot_w - 20, slot_h - thumb_height - 45)
                if editing_slot == slot_index:
                    txt_surf = font_very_small.render(edit_text if edit_text else " ", True, (255,255,0))
                    screen.blit(txt_surf, (note_rect.x, note_rect.y))
                else:
                    note = saves[slot_index].get('note', '')
                    note_surf = font_very_small.render(note if note else 'ваша нотатка', True, (200,200,200))
                    screen.blit(note_surf, (note_rect.x, note_rect.y))

                # кнопка видалення
                del_rect = pygame.Rect(slot_rect.right - 35, slot_rect.bottom - 35, 30, 30)
                pygame.draw.rect(screen, (200,50,50), del_rect)
                txt = font_small.render("X", True, (255,255,255))
                screen.blit(txt, txt.get_rect(center=del_rect.center))
            else:
                no_save = font_small.render("НЕМАЄ ЗБЕРЕЖЕННЯ", True, (100,100,100))
                screen.blit(no_save, no_save.get_rect(center=slot_rect.center))

        pygame.draw.rect(screen, (80, 40, 40), back_btn, border_radius=10)
        pygame.draw.rect(screen, (200, 120, 120), back_btn, 3, border_radius=10)
        back_txt = font_small.render("Назад", True, (255, 200, 200))
        screen.blit(back_txt, back_txt.get_rect(center=back_btn.center))

        page_text = font_small.render(f"Сторінка {current_page+1} з {total_pages}", True, (255, 220, 150))
        screen.blit(page_text, page_text.get_rect(center=(WIDTH//2, HEIGHT - 110)))
        pygame.display.update()

def draw_page_button(surf, rect, text, active):
    color = (100, 100, 180) if active else (60, 60, 80)
    border = (200, 200, 255) if active else (120, 120, 140)
    txt_col = (255, 255, 255) if active else (160, 160, 160)
    pygame.draw.rect(surf, color, rect, border_radius=10)
    pygame.draw.rect(surf, border, rect, 2, border_radius=10)
    txt = font_mid.render(text, True, txt_col)
    surf.blit(txt, txt.get_rect(center=rect.center))

# ---------------- ЗБЕРЕЖЕННЯ ТА ЗАВАНТАЖЕННЯ ----------------
def save_game(slot_index):
    global saves, current_bg, current_scene_name, current_phrases, current_phrase_index
    if current_bg is None: return
    saves[slot_index] = {
        'bg': current_bg.copy(),
        'scene_name': current_scene_name,
        'phrases': current_phrases.copy(),        # список фраз, що зараз виконуються
        'phrase_index': current_phrase_index,
        'note': ''
    }

def load_game(slot_index):
    global SKIP_TO_SCENE, FORCE_LOBBY
    data = saves[slot_index]
    if data is None: return
    FORCE_LOBBY = False
    # визначаємо, яка сцена буде наступною після завершення завантаженого діалогу
    next_scene = get_next_scene(data['scene_name'])
    SKIP_TO_SCENE = next_scene
    game_opening(load_data=data)

def get_next_scene(scene_name):
    order = [
        "start", "game_bg2_9phrases", "koridorten", "ipadkidinclass", "game_bg2_final6",
        "koridor_12phrases", "sovet_16phrases", "sovet_pervoelicho", "vyluchua",
        "house_15phrases", "stolhouse_5phrases", "common_after_grading", "branch_0_2"
    ]
    if scene_name in order:
        idx = order.index(scene_name)
        if idx + 1 < len(order):
            return order[idx + 1]
    return None

# ---------------- ГЛОБАЛЬНІ АНІМАЦІЇ ВІКНА ----------------
def animate_slide_in(bg, target_y, dialog_img, box_width, box_height):
    rect = pygame.Rect((WIDTH - box_width)//2, HEIGHT + 50, box_width, box_height)
    while rect.y > target_y:
        rect.y -= 8
        if rect.y < target_y: rect.y = target_y
        screen.blit(bg, (0,0))
        dcopy = dialog_img.copy(); dcopy.set_alpha(220)
        screen.blit(dcopy, rect.topleft)
        pygame.display.update()
        clock.tick(FPS)
    return rect

def animate_slide_out(bg, rect, dialog_img):
    while rect.y < HEIGHT + 50:
        rect.y += 8
        if rect.y > HEIGHT + 50: rect.y = HEIGHT + 50
        screen.blit(bg, (0,0))
        dcopy = dialog_img.copy(); dcopy.set_alpha(220)
        screen.blit(dcopy, rect.topleft)
        pygame.display.update()
        clock.tick(FPS)

# ---------------- ПРОЛОГ ----------------
def run_scene(bg, phrases, music_file=None, can_go_back=True, show_status=True):
    global FORCE_LOBBY, current_scene_name, current_phrases, current_phrase_index, current_bg
    current_phrases = phrases
    current_idx = 0
    displayed_text = ""
    char_index = 0
    last_char_time = pygame.time.get_ticks()
    fade_alpha = 0
    fading_in = True
    scene_done = False
    ui_hidden = False

    try:
        dialog_box_img = pygame.image.load("assets/image/dialog_box.png").convert_alpha()
    except:
        dialog_box_img = pygame.Surface((WIDTH - 200, 150), pygame.SRCALPHA)
        for y in range(150):
            ratio = y / 150
            r = int(20 + 15 * ratio); g = int(30 + 30 * ratio); b = int(70 + 50 * ratio)
            pygame.draw.line(dialog_box_img, (min(r,255), min(g,255), min(b,255), 200), (0, y), (dialog_box_img.get_width(), y))

    box_w = min(dialog_box_img.get_width(), WIDTH - 200)
    aspect = dialog_box_img.get_height() / dialog_box_img.get_width()
    box_h = int(box_w * aspect)
    dialog_box_img = pygame.transform.smoothscale(dialog_box_img, (box_w, box_h))

    box_rect = pygame.Rect((WIDTH - box_w)//2, HEIGHT - box_h - 50, box_w, box_h)

    btn_w, btn_h = 40, 30
    btn_x = box_rect.right - 90
    btn_y_start = box_rect.top + 45
    btn_skip_back = pygame.Rect(btn_x, btn_y_start, btn_w, btn_h)
    btn_forward   = pygame.Rect(btn_x, btn_y_start + 40, btn_w, btn_h)
    btn_back      = pygame.Rect(btn_x, btn_y_start + 80, btn_w, btn_h)
    btn_toggle    = pygame.Rect(btn_x, btn_y_start + 120, btn_w, btn_h)

    def draw_nav_button(rect, symbol, active=True):
        color = (60, 80, 120) if active else (40, 50, 70)
        border = (150, 180, 220) if active else (80, 90, 110)
        pygame.draw.rect(screen, color, rect, border_radius=6)
        pygame.draw.rect(screen, border, rect, 2, border_radius=6)
        txt = font_small.render(symbol, True, (220, 220, 255) if active else (150, 150, 170))
        screen.blit(txt, txt.get_rect(center=rect.center))

    if music_file:
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(music_volume)
            pygame.mixer.music.play(-1, fade_ms=1500)
            current_music = music_file
        except: current_music = None

    while not scene_done:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    prev_music = music_file
                    result = settings_menu(in_lobby=False)
                    if FORCE_LOBBY:
                        if music_file: pygame.mixer.music.fadeout(500)
                        return "main_menu"
                    if prev_music:
                        try:
                            pygame.mixer.music.load(prev_music)
                            pygame.mixer.music.set_volume(music_volume)
                            pygame.mixer.music.play(-1)
                        except: pass
                    continue
                elif event.key == pygame.K_SPACE and not ui_hidden:
                    if char_index < len(phrases[current_idx][1]):
                        displayed_text = phrases[current_idx][1]
                        char_index = len(displayed_text)
                    else:
                        if current_idx < len(phrases) - 1:
                            current_idx += 1
                            displayed_text = ""
                            char_index = 0
                            last_char_time = pygame.time.get_ticks()
                        else:
                            scene_done = True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_toggle.collidepoint(event.pos): ui_hidden = not ui_hidden
                if not ui_hidden:
                    if btn_skip_back.collidepoint(event.pos) and current_idx < len(phrases) - 1:
                        current_idx = len(phrases) - 1
                        displayed_text = phrases[current_idx][1]
                        char_index = len(displayed_text)
                    elif btn_forward.collidepoint(event.pos) and current_idx < len(phrases) - 1:
                        if char_index < len(phrases[current_idx][1]):
                            displayed_text = phrases[current_idx][1]
                            char_index = len(displayed_text)
                        else:
                            current_idx += 1
                            displayed_text = ""
                            char_index = 0
                            last_char_time = pygame.time.get_ticks()
                    elif btn_back.collidepoint(event.pos) and current_idx > 0 and can_go_back:
                        current_idx -= 1
                        displayed_text = ""
                        char_index = 0
                        last_char_time = pygame.time.get_ticks()

        current_phrase_index = current_idx

        if fading_in:
            fade_alpha = min(255, fade_alpha + 4)
            if fade_alpha == 255: fading_in = False
        bg_copy = bg.copy()
        bg_copy.set_alpha(fade_alpha)
        screen.fill((0,0,0))
        screen.blit(bg_copy, (0,0))

        if fade_alpha > 100:
            if not ui_hidden and not fading_in and char_index < len(phrases[current_idx][1]):
                now = pygame.time.get_ticks()
                if now - last_char_time > typing_speed:
                    displayed_text += phrases[current_idx][1][char_index]
                    char_index += 1
                    last_char_time = now

            if not ui_hidden:
                name_surf = font_small.render(phrases[current_idx][0], True, (220, 230, 255))
                name_pos = (box_rect.left + 25, box_rect.top - 40)
                screen.blit(name_surf, name_pos)

                if show_status:
                    status_surf = font_very_small.render("", True, (180, 220, 180))
                    status_pos = (box_rect.right - status_surf.get_width() - 25, box_rect.top + 10)
                    screen.blit(status_surf, status_pos)

                t = pygame.time.get_ticks() // 20
                line_y = box_rect.top - 10
                line_start_x = box_rect.left + 25
                line_end_x = box_rect.right - 15
                line_width = line_end_x - line_start_x
                if line_width > 0:
                    line_surf = pygame.Surface((line_width, 5), pygame.SRCALPHA)
                    for x in range(line_width):
                        phase = ((x + t) % 200) / 200.0
                        r = int(80 + 40 * math.sin(phase * 2 * math.pi))
                        g = int(120 + 50 * math.cos(phase * 2 * math.pi))
                        b = int(200 + 30 * math.sin(phase * 3))
                        color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
                        for py in range(5): line_surf.set_at((x, py), color)
                    screen.blit(line_surf, (line_start_x, line_y))

                dialog_copy = dialog_box_img.copy()
                dialog_copy.set_alpha(220)
                screen.blit(dialog_copy, box_rect.topleft)

                dialog_font = get_dialog_font()
                text_x = box_rect.left + 45
                text_area = pygame.Rect(text_x, box_rect.top + 35, box_w - 120, box_h - 40)
                words = displayed_text.split(" ")
                lines = []; cur_line = ""
                for w in words:
                    test = cur_line + w + " "
                    if dialog_font.size(test)[0] < text_area.width:
                        cur_line = test
                    else:
                        lines.append(cur_line); cur_line = w + " "
                lines.append(cur_line)
                y = text_area.top
                for line in lines:
                    line_surf = dialog_font.render(line, True, (230, 230, 250))
                    screen.blit(line_surf, (text_area.left, y))
                    y += dialog_font.get_height() + 4

                draw_nav_button(btn_skip_back, ">>", current_idx < len(phrases) - 1)
                draw_nav_button(btn_forward, ">", current_idx < len(phrases) - 1)
                draw_nav_button(btn_back, "<", current_idx > 0 and can_go_back)

                counter = font_very_small.render(f"{current_idx+1}/{len(phrases)}", True, (180, 200, 220))
                counter_pos = (btn_x + (btn_w - counter.get_width())//2, btn_toggle.bottom + 8)
                screen.blit(counter, counter_pos)

            toggle_symbol = "X" if not ui_hidden else "V"
            draw_nav_button(btn_toggle, toggle_symbol, True)

        pygame.display.update()

    if music_file: pygame.mixer.music.fadeout(800)
    pygame.time.delay(400)

    fade_alpha = 0
    while fade_alpha < 255:
        fade_alpha = min(255, fade_alpha + 10)
        fade_surf = pygame.Surface((WIDTH, HEIGHT))
        fade_surf.fill((0,0,0))
        fade_surf.set_alpha(fade_alpha)
        screen.blit(bg, (0,0))
        screen.blit(fade_surf, (0,0))
        pygame.display.update()
        clock.tick(FPS)

def prologue():
    global FORCE_LOBBY
    try:
        bg1 = pygame.image.load("assets/image/ElonMAks.png").convert()
        bg1 = pygame.transform.scale(bg1, (WIDTH, HEIGHT))
    except:
        bg1 = pygame.Surface((WIDTH, HEIGHT)); bg1.fill((50,50,70))
    try:
        bg2 = pygame.image.load("assets/image/ElonMAks2.png").convert()
        bg2 = pygame.transform.scale(bg2, (WIDTH, HEIGHT))
    except:
        bg2 = pygame.Surface((WIDTH, HEIGHT)); bg2.fill((70,50,50))

    scene1_phrases = [
        ("???", "рівно 101 рік тому ілон макс зі Space x відправили людей на орбіту місяця"),
        ("???", "це стало початком багатолітніх спроб покорити марс"),
        ("???", "Артеміда 17 в 2113 році стала першою вдалою спробою коли перших людей висадили на орбіту нашої нової планети"),
        ("???", "відтоді мій батько не припиняв висадку людей на марс, Артеміда 21 стала фінальною коли майже усе людство переселилося на марс")
    ]
    scene2_phrases = [
        ("хлопець", "-як бачите, я не пішов по стопам свого батька й не став "),
        ("хлопець", "мільярдером й філантропом")
    ]

    res = run_scene(bg1, scene1_phrases, music_file="assets/sound/FirstMusic.mp3", can_go_back=True)
    if res == "main_menu" or FORCE_LOBBY: return
    res = run_scene(bg2, scene2_phrases, music_file="assets/sound/TwoMusic.mp3", can_go_back=False)
    if res == "main_menu" or FORCE_LOBBY: return

# ---------------- ОСНОВНА ГРА (ПОВНА) ----------------
def game_opening(load_data=None):
    global FORCE_LOBBY, current_scene_name, current_phrases, current_phrase_index, current_bg, SKIP_TO_SCENE

    # Завантаження фонів
    try:
        bg_start = pygame.image.load("assets/image/ElonMAks2.png").convert()
        bg_start = pygame.transform.scale(bg_start, (WIDTH, HEIGHT))
    except: bg_start = pygame.Surface((WIDTH, HEIGHT)); bg_start.fill((70,50,50))
    try:
        bg_mid = pygame.image.load("assets/image/game_bg2.png").convert()
        bg_mid = pygame.transform.scale(bg_mid, (WIDTH, HEIGHT))
    except: bg_mid = pygame.Surface((WIDTH, HEIGHT)); bg_mid.fill((40,30,60))
    try:
        bg_koridor = pygame.image.load("assets/image/koridorten.png").convert()
        bg_koridor = pygame.transform.scale(bg_koridor, (WIDTH, HEIGHT))
    except: bg_koridor = pygame.Surface((WIDTH, HEIGHT)); bg_koridor.fill((30,30,30))
    try:
        bg_ipad = pygame.image.load("assets/image/ipadkidinclass.png").convert()
        bg_ipad = pygame.transform.scale(bg_ipad, (WIDTH, HEIGHT))
    except: bg_ipad = pygame.Surface((WIDTH, HEIGHT)); bg_ipad.fill((20,40,60))
    try:
        bg_house = pygame.image.load("assets/image/house.png").convert()
        bg_house = pygame.transform.scale(bg_house, (WIDTH, HEIGHT))
    except: bg_house = pygame.Surface((WIDTH, HEIGHT)); bg_house.fill((60,40,20))

    # Діалогове вікно
    try:
        dialog_box_img = pygame.image.load("assets/image/dialog_box.png").convert_alpha()
    except:
        dialog_box_img = pygame.Surface((WIDTH - 200, 150), pygame.SRCALPHA)
        for y in range(150):
            ratio = y / 150
            r = int(20 + 15 * ratio); g = int(30 + 30 * ratio); b = int(70 + 50 * ratio)
            pygame.draw.line(dialog_box_img, (min(r,255), min(g,255), min(b,255), 200), (0, y), (dialog_box_img.get_width(), y))

    box_w = min(dialog_box_img.get_width(), WIDTH - 200)
    aspect = dialog_box_img.get_height() / dialog_box_img.get_width()
    box_h = int(box_w * aspect)
    dialog_box_img = pygame.transform.smoothscale(dialog_box_img, (box_w, box_h))

    def slide_in(bg, target_y):
        return animate_slide_in(bg, target_y, dialog_box_img, box_w, box_h)
    def slide_out(bg, rect):
        animate_slide_out(bg, rect, dialog_box_img)

    # Зупиняємо музику лобі
    stop_music(500)

    # Якщо є дані для завантаження – показуємо діалог і продовжуємо (без return)
    if load_data is not None:
        bg = load_data['bg']
        phrases = load_data['phrases']
        phrase_index = load_data['phrase_index']
        current_bg = bg
        target_y = HEIGHT - box_h - 50
        box_rect = slide_in(bg, target_y)
        run_multiple_phrases(bg, box_rect, dialog_box_img, phrases, start_index=phrase_index, show_counter=False)
        slide_out(bg, box_rect)
        # Відновлюємо музику відповідно до завантаженої сцени
        # (музика буде встановлена при вході в наступну сцену через SKIP_TO_SCENE)
        # не повертаємося, йдемо далі до сцен

    # Затемнення на початку (тільки якщо не завантаження)
    if load_data is None:
        fade_surf = pygame.Surface((WIDTH, HEIGHT)); fade_surf.fill((0,0,0))
        for alpha in range(0, 255, 10):
            fade_surf.set_alpha(alpha); screen.blit(fade_surf, (0,0))
            pygame.display.update(); clock.tick(FPS)
        play_sound("assets/sound/DZVINOKUOMAUO.mp3", 0.7)

    # --- Сцена 1 ---
    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "start":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "start" else SKIP_TO_SCENE
        current_scene_name = "start"; current_bg = bg_start
        set_scene_music(None)
        box_rect = slide_in(bg_start, HEIGHT - box_h - 50)
        if run_single_phrase(bg_start, box_rect, dialog_box_img, ("хлопець", "діти, перерва")) == "main_menu": return
        slide_out(bg_start, box_rect)

    # --- Сцена 2 ---
    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "game_bg2_9phrases":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "game_bg2_9phrases" else SKIP_TO_SCENE
        current_scene_name = "game_bg2_9phrases"; current_bg = bg_mid
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")
        box_rect = slide_in(bg_mid, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_mid, box_rect, dialog_box_img, [
            ("хлопець", "не думав що так швидко освоюся на ІНШІЙ ПЛАНЕТІ"),
            ("хлопець", "думаю це добре"),
            ("хлопець", "тут навіть краще ніж на землі"),
            ("хлопець", "тут чисте повітря, якщо можна так це назвати"),
            ("хлопець", "тут народилися й ростуть найкращі генії світу"),
            ("хлопець", "чи ми одні в цьому відкритому космосі"),
            ("хлопець", "чи є якась інша інопланетна раса"),
            ("хлопець", "чи міг мій батько мати запасний план на те якщо ми знайдемо іншу расу"),
            ("хлопець", "думаю в нього був план. в нього завжди був план"),
        ], show_counter=False) == "main_menu": return
        slide_out(bg_mid, box_rect)

    # --- Сцена 3 ---
    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "koridorten":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "koridorten" else SKIP_TO_SCENE
        current_scene_name = "koridorten"; current_bg = bg_koridor
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")      # та сама музика, не перезапуститься
        play_sound("assets/sound/dorrr.sound.mp3", 0.5)
        box_rect = slide_in(bg_koridor, HEIGHT - box_h - 50)
        if run_single_phrase(bg_koridor, box_rect, dialog_box_img, ("???", "агов!!")) == "main_menu": return
        if run_single_phrase(bg_koridor, box_rect, dialog_box_img, ("хлопець", "хто там?")) == "main_menu": return
        slide_out(bg_koridor, box_rect)

    # --- Сцена 4 ---
    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "ipadkidinclass":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "ipadkidinclass" else SKIP_TO_SCENE
        current_scene_name = "ipadkidinclass"; current_bg = bg_ipad
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")
        box_rect = slide_in(bg_ipad, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_ipad, box_rect, dialog_box_img, [
            ("хлопець", "а, це ти, щось забув?"),
            ("учень", "та ні, там раду вчителів збирають"),
            ("вчитель", "аа, добре, дякую боб."),
            ("боб", "дозавтра!"),
            ("вчитель", "а точно, забув на уроці сказати, завтра урока 'минулого' та 'мистецтва' не буде, передай усім"),
            ("боб", "ураа (ехо - ура ура ра а_)"),
        ], show_counter=False) == "main_menu": return
        slide_out(bg_ipad, box_rect)

    # Швидка зміна фонів
    play_sound("assets/sound/dorrr.sound.mp3", 0.5)
    screen.blit(bg_koridor, (0,0)); pygame.display.update(); pygame.time.delay(1000)
    play_sound("assets/sound/door_close.mp3", 0.5)
    screen.blit(bg_mid, (0,0)); pygame.display.update(); pygame.time.delay(500)

    # --- Сцена 5 ---
    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "game_bg2_final6":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "game_bg2_final6" else SKIP_TO_SCENE
        current_scene_name = "game_bg2_final6"; current_bg = bg_mid
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")
        box_rect = slide_in(bg_mid, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_mid, box_rect, dialog_box_img, [
            ("вчитель", "як на мене, мій урок - найцікавіший"),
            ("вчитель", "дізнаватися про минуле та мистецтво дуже цікаво"),
            ("вчитель", "чи ні?.."),
            ("вчитель", "..."),
            ("вчитель", "треба йти на нараду, що цікавого там скажуть?"),
            ("вчитель", "і чи скажуть взагалі?"),
        ], show_counter=False) == "main_menu": return
        slide_out(bg_mid, box_rect)

    # === ДОВГИЙ ПЕРЕХІД ===
    play_sound("assets/sound/Hodba.mp3", 0.5)
    slow_fade_to_black(6.0)                  # музика ShkolaAmbiente продовжує грати

    try:
        bg_koridor_new = pygame.image.load("assets/image/Koridor.png").convert()
        bg_koridor_new = pygame.transform.scale(bg_koridor_new, (WIDTH, HEIGHT))
    except: bg_koridor_new = bg_koridor

    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "koridor_12phrases":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "koridor_12phrases" else SKIP_TO_SCENE
        current_bg = bg_koridor_new; current_scene_name = "koridor_12phrases"
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")   # та сама, не перезапуститься
        fade_in_surface(bg_koridor_new)
        box_rect = slide_in(bg_koridor_new, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_koridor_new, box_rect, dialog_box_img, [
            ("вчитель", "дизайн цього коридору прям як в моїй минулій школі"),
            ("вчитель", "пройшло більше 120 років як побудували мою школу на землі"),
            ("вчитель", "і що я бачу зараз"),
            ("вчитель", "ідентичний дизайн"),
            ("вчитель", "за що мій батько горбатився на роботі день і ніч."),
            ("вчитель", "за що працювали люди які працювали на нього"),
            ("вчитель", "нащо було взагалі колонізувати марс"),
            ("вчитель", "я розумію що на землі температура почала рости з максимальною швидкістю"),
            ("вчитель", "но на те й створили температурні компенсатори"),
            ("вчитель", "чому б не запустити глобальний розпродаж усім людям а ні лише головнокомандувачам"),
            ("вчитель", "так, щось я задумався, треба йти"),
        ], show_counter=False) == "main_menu": return
        slide_out(bg_koridor_new, box_rect)

    fade_to_black()

    try:
        bg_sovet = pygame.image.load("assets/image/Sovet.png").convert()
        bg_sovet = pygame.transform.scale(bg_sovet, (WIDTH, HEIGHT))
    except: bg_sovet = pygame.Surface((WIDTH, HEIGHT)); bg_sovet.fill((50,50,80))

    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "sovet_16phrases":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "sovet_16phrases" else SKIP_TO_SCENE
        current_bg = bg_sovet; current_scene_name = "sovet_16phrases"
        set_scene_music("assets/sound/poppi.mp3")                # нова музика
        box_rect = slide_in(bg_sovet, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_sovet, box_rect, dialog_box_img, [
            ("вчитель", "нічого собі зал відбудохали"),
            ("вчитель", "вони працювали цілі 2 дня, все це - завдяки часових компенсаторів"),
            ("вчитель", "раніше на землі потребувалися цілі роки,"),
            ("вчитель", "а зараз завдяки компенсаторів, все будується дуже швидко"),
            ("вчитель", "але будівельники проводять в часовій бульбашці занадто багато часу"),
            ("вчитель", "на те вони й підписують часові контракти"),
            ("вчитель", "от халепа, в боба забув спитати який номер місця"),
            ("вчитель", "хотя.. ні, я знаю куда підходити"),
            ("вчитель", "місце номер 13, проклята дата"),
            ("вчитель", "хтось каже вона дає удачу"),
            ("вчитель", "хоча я думаю, все-таки, дає невдачу"),
            ("вчитель", "цікаво, хто придумав цю прикмету"),
            ("вчитель", "тато казав так завжди, чому люди думають інакше"),
            ("вчитель", "коли буде змога подивитися вікіпедію в моєму сучаснішому айфоні 39 - подивлюсь "),
            ("вчитель", "після 34 немає сенсу купляти нові, при ніку альцгеймерсу була найкраща ера"),
            ("вчитель", "так, де там моє місце.."),
        ], show_counter=False) == "main_menu": return
        slide_out(bg_sovet, box_rect)

    fade_to_black()

    try:
        bg_sovet_1st = pygame.image.load("assets/image/sovet.pervoelicho.png").convert()
        bg_sovet_1st = pygame.transform.scale(bg_sovet_1st, (WIDTH, HEIGHT))
    except: bg_sovet_1st = bg_sovet

    if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "sovet_pervoelicho":
        SKIP_TO_SCENE = None if SKIP_TO_SCENE == "sovet_pervoelicho" else SKIP_TO_SCENE
        current_bg = bg_sovet_1st; current_scene_name = "sovet_pervoelicho"
        set_scene_music("assets/sound/poppi.mp3")
        screen.blit(bg_sovet_1st, (0,0)); pygame.display.update(); pygame.time.delay(300)
        target_y = HEIGHT - box_h - 50
        box_rect = pygame.Rect((WIDTH - box_w)//2, target_y, box_w, box_h)

        if run_multiple_phrases(bg_sovet_1st, box_rect, dialog_box_img, [
            ("вчитель", "блин, холодно й мрячно"),
            ("вчитель", "хотя тут світло 0_0"),
            ("вчитель", "і взагалі я не це мав наувазі."),
            ("вчитель", "і як іноді мене бісить моя привичка розмовляти сам з собою"),
            ("вчитель", "моя фантазія перешла від батька, така ж скажена"),
        ], show_counter=False) == "main_menu": return

        play_sound("assets/sound/DZVINOKUOMAUO.mp3", 0.7)
        slide_out(bg_sovet_1st, box_rect)
        box_rect = slide_in(bg_sovet_1st, target_y)

        if run_multiple_phrases(bg_sovet_1st, box_rect, dialog_box_img, [
            ("зловісний агрегат", "?&-__2@/?>>,<**"),
            ("натовп", "2@/?>>,<**"),
            ("вчитель", "дуже дивна ця міжнародно марсіанська мова"),
            ("вчитель", "а рукопис.."),
            ("вчитель", "це кошмар, мій друг парніанарь був соавтором цієї мови"),
            ("вчитель", "він розказував мені що в офісі працювало дай бог людини 3"),
            ("вчитель", "на ЦІЛИЙ ОФІС, в нього мій батько вклав мільйони, можливо мільярди!"),
            ("вчитель", "корупція."),
            ("вчитель", "це залишається - не зважаючи на час"),
            ("вчитель", "хмм, якаж фамілія була у парніанаря"),
            ("вчитель", "яба?."),
            ("вчитель", "ябу?.."),
            ("вчитель", "ябітрусіжаря!"),
            ("вчитель", "ну і дивне прізвище, хотя стильне"),
            ("зловісний агрегат", "я - найрозумніший штучний інтелект у 2125 році"),
            ("зловісний агрегат", "і я скликав всіх вчителів марсіанської міжнародної республіки на вирішення проблеми про..."),
            ("вчитель", "та не, не буду слухати, кожен тиждень - одне й те саме"),
            ("вчитель", "при створювані цього ШІ не враховували як часто потрібно збирати нараду, я розумію раз на рік, чи півроку"),
            ("вчитель", "АЛЕ Ж НЕ КОЖЕН ТИЖДЕНЬ"),
            ("вчитель", "коли я працював перший місяць, я з радістю ходив на ці збори, а зараз.."),
            ("вчитель", "прихожу лише щоб не звільнили"),
            ("вчитель", "хто в тверезому стані міг придумати що ШІ може звільнати людей з посади"),
            ("вчитель", "як на мене вони не занадто широко мислять щоб приймати настільки серйозні рішення"),
            ("вчитель", "а голос цієї машини, без жодної емоції. Холодний й рівний"),
            ("вчитель", "в минулих версіях таких як GPT 3, було стійки емоцій, хоча як це можливо?"),
            ("вчитель", "імітація, це вирізали з нових версій.."),
            ("вчитель", "цілий зал дорослих й розумних людей слухають цю машину, я один думаю про все це?"),
            ("вчитель", "чи є далі майбутнє в яке вкладав стільки сил мій батько"),
            ("вчитель", "можливо, він знав, що так буде"),
            ("вчитель", "можливо, саме тому він завжди мав 'план'"),
            ("вчитель", "план…"),
            ("вчитель", "а який план у мене?"),
            ("вчитель", "сидіти тут"),
            ("вчитель", "втикати в одну точку "),
        ], show_counter=False) == "main_menu": return

        # Джампскейр
        try:
            bg_strah = pygame.image.load("assets/image/StrahDad.png").convert()
            bg_strah = pygame.transform.scale(bg_strah, (WIDTH, HEIGHT))
        except: bg_strah = pygame.Surface((WIDTH, HEIGHT)); bg_strah.fill((0,0,0))
        strah_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.8)
        fade_in_surface(bg_strah, duration=0.9)
        pygame.time.delay(150)
        if strah_sound: strah_sound.fadeout(300)
        fade_in_surface(bg_sovet_1st, duration=0.6)

        if run_multiple_phrases(bg_sovet_1st, box_rect, dialog_box_img, [
            ("зловісний агрегат", "...вирішення проблеми..."),
            ("вчитель", "якої ще проблеми"),
            ("вчитель", "звучить занадто навіть для найрозумнішого ШІ"),
            ("вчитель", "цікаво, що там за проблема"),
            ("вчитель", "щось про дисципліну?"),
            ("вчитель", "чи якась більш глобальна проблема"),
            ("вчитель", "якщо так - чому про це каже ШІ"),
            ("вчитель", "не якісь там головнокомандувачі."),
            ("вчитель", "не якісь більш головні люди."),
            ("вчитель", "..."),
            ("вчитель", "ха.."),
            ("вчитель", "цікаво, цей ШІ, може звільнити прям зараз 0_0"),
            ("вчитель", "от просто зараз сказати ім'я"),
            ("вчитель", "і звільнити на місці"),
            ("вчитель", "а людина встане"),
            ("вчитель", "і піде."),
            ("вчитель", "без права слова"),
            ("вчитель", "чому інші люди не можуть почати протестувати"),
            ("вчитель", "мій батько б."),
            ("вчитель", "а що він міг би зробити."),
            ("вчитель", "а що можу зробити я"),
            ("вчитель", "закричати на весь зал?"),
            ("вчитель", "мене б прийняли чудіком"),
            ("вчитель", "написати донос?"),
            ("вчитель", "на кого? ШІ навіть немає власної оболочки"),
            ("вчитель", "інновації стали ще глобальніші, тепер ШІ нетреба великих дата-центрів "),
            ("вчитель", "зараз на замовлення тобі доставляють маленьку ДАТА-СУМОЧКУ, де зберігаються усі потреби людини"),
            ("вчитель", "а також.."),
        ], show_counter=False) == "main_menu": return

        # Останні 9 фраз: перші 3
        if run_multiple_phrases(bg_sovet_1st, box_rect, dialog_box_img, [
            ("зловісний агрегат", "ось нарада підійшла к кінцю "),
            ("зловісний агрегат", "надіюсь усі зрозуміли тему наради"),
            ("зловісний агрегат", "і я - кажу УСІ!"),
        ], show_counter=False) == "main_menu": return

        fade_to_black()
        try:
            bg_koridor_last = pygame.image.load("assets/image/Koridor.png").convert()
            bg_koridor_last = pygame.transform.scale(bg_koridor_last, (WIDTH, HEIGHT))
        except: bg_koridor_last = bg_koridor_new
        current_bg = bg_koridor_last
        set_scene_music("assets/sound/ShkolaAmbiente.mp3")   # повертаємось до шкільної музики
        screen.blit(bg_koridor_last, (0,0)); pygame.display.update(); pygame.time.delay(200)
        box_rect = slide_in(bg_koridor_last, HEIGHT - box_h - 50)

        # 6 останніх фраз зі звуком страху
        last_six = [
            ("вчитель(думки)", "авжеж "),
            ("зловісний агрегат", "до зустрічі товариші"),
            ("вчитель(думки)", "ну звісно"),
            ("зловісний агрегат", "на НАСТУПНОМУ ТИЖНІ ЩОБ бачив усіх"),
            ("вчитель", "ТА добре, лідер хрінов"),
            ("вчитель(думки)", "я це сказав в слух?..."),
        ]
        current_phrases = last_six
        fear_sound = None
        current_idx = 0
        displayed_text = ""
        char_index = 0
        last_char_time = pygame.time.get_ticks()
        done = False
        ui_hidden = False

        btn_w, btn_h = 40, 30
        btn_x = box_rect.right - 90
        btn_y_start = box_rect.top + 45
        btn_skip_back = pygame.Rect(btn_x, btn_y_start, btn_w, btn_h)
        btn_forward   = pygame.Rect(btn_x, btn_y_start + 40, btn_w, btn_h)
        btn_back      = pygame.Rect(btn_x, btn_y_start + 80, btn_w, btn_h)
        btn_toggle    = pygame.Rect(btn_x, btn_y_start + 120, btn_w, btn_h)

        def draw_nav_button(rect, symbol, active=True):
            color = (60, 80, 120) if active else (40, 50, 70)
            border = (150, 180, 220) if active else (80, 90, 110)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            pygame.draw.rect(screen, border, rect, 2, border_radius=6)
            txt = font_small.render(symbol, True, (220, 220, 255) if active else (150, 150, 170))
            screen.blit(txt, txt.get_rect(center=rect.center))

        while not done:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        result = settings_menu(in_lobby=False)
                        if FORCE_LOBBY: return
                        continue
                    elif event.key == pygame.K_SPACE and not ui_hidden:
                        if char_index < len(last_six[current_idx][1]):
                            displayed_text = last_six[current_idx][1]
                            char_index = len(displayed_text)
                            if current_idx == len(last_six)-1 and not fear_sound:
                                fear_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.6)
                                if fear_sound: fear_sound.play(-1)
                        else:
                            if current_idx < len(last_six) - 1:
                                current_idx += 1
                                displayed_text = ""
                                char_index = 0
                                last_char_time = pygame.time.get_ticks()
                            else:
                                if not fear_sound:
                                    fear_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.6)
                                    if fear_sound: fear_sound.play(-1)
                                done = True
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_toggle.collidepoint(event.pos): ui_hidden = not ui_hidden
                    if not ui_hidden:
                        if btn_skip_back.collidepoint(event.pos):
                            current_idx = len(last_six) - 1
                            displayed_text = last_six[current_idx][1]
                            char_index = len(displayed_text)
                            if not fear_sound:
                                fear_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.6)
                                if fear_sound: fear_sound.play(-1)
                        elif btn_forward.collidepoint(event.pos):
                            if char_index < len(last_six[current_idx][1]):
                                displayed_text = last_six[current_idx][1]
                                char_index = len(displayed_text)
                                if current_idx == len(last_six)-1 and not fear_sound:
                                    fear_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.6)
                                    if fear_sound: fear_sound.play(-1)
                            else:
                                if current_idx < len(last_six) - 1:
                                    current_idx += 1
                                    displayed_text = ""
                                    char_index = 0
                                    last_char_time = pygame.time.get_ticks()
                                else:
                                    if not fear_sound:
                                        fear_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.6)
                                        if fear_sound: fear_sound.play(-1)
                                    done = True
                        elif btn_back.collidepoint(event.pos) and current_idx > 0:
                            current_idx -= 1
                            displayed_text = ""
                            char_index = 0
                            last_char_time = pygame.time.get_ticks()

            current_phrase_index = current_idx

            now = pygame.time.get_ticks()
            if char_index < len(last_six[current_idx][1]) and now - last_char_time > typing_speed:
                displayed_text += last_six[current_idx][1][char_index]
                char_index += 1
                last_char_time = now

            screen.blit(bg_koridor_last, (0,0))
            if not ui_hidden:
                dialog_copy = dialog_box_img.copy(); dialog_copy.set_alpha(220)
                screen.blit(dialog_copy, box_rect.topleft)
                name_surf = font_small.render(last_six[current_idx][0], True, (220,230,255))
                screen.blit(name_surf, (box_rect.left+25, box_rect.top-40))
                dialog_font = get_dialog_font()
                text_x = box_rect.left+45
                text_area = pygame.Rect(text_x, box_rect.top+35, box_rect.width-120, box_rect.height-40)
                words = displayed_text.split(" ")
                lines = []; cur_line = ""
                for w in words:
                    test = cur_line + w + " "
                    if dialog_font.size(test)[0] < text_area.width:
                        cur_line = test
                    else:
                        lines.append(cur_line); cur_line = w + " "
                lines.append(cur_line)
                y = text_area.top
                for line in lines:
                    line_surf = dialog_font.render(line, True, (230,230,250))
                    screen.blit(line_surf, (text_area.left, y))
                    y += dialog_font.get_height() + 4

                draw_nav_button(btn_skip_back, ">>", current_idx < len(last_six)-1)
                draw_nav_button(btn_forward, ">", current_idx < len(last_six)-1)
                draw_nav_button(btn_back, "<", current_idx > 0)

            toggle_symbol = "X" if not ui_hidden else "V"
            draw_nav_button(btn_toggle, toggle_symbol, True)
            pygame.display.update()

        if fear_sound: fear_sound.stop()

        # ---------- СЦЕНА З vyluchua.png ТА МІНІ-КНОПКАМИ ----------
        fade_to_black()
        set_scene_music(None)                # музика не потрібна
        play_sound("assets/sound/Beg.mp3", 0.7)
        try:
            bg_final = pygame.image.load("assets/image/vyluchua.png").convert()
            bg_final = pygame.transform.scale(bg_final, (WIDTH, HEIGHT))
        except: bg_final = pygame.Surface((WIDTH, HEIGHT)); bg_final.fill((20,20,20))
        current_bg = bg_final; current_scene_name = "vyluchua"
        fade_in_surface(bg_final, duration=1.0)
        box_rect = slide_in(bg_final, HEIGHT - box_h - 50)
        if run_multiple_phrases(bg_final, box_rect, dialog_box_img, [
            ("вчитель", "ого, мій проект, швидко будують"),
            ("вчитель", "йшовши на роботу, вони тільки починали"),
            ("вчитель", "яка ж це геніальна революція у світі архітектури і будування"),
            ("вчитель", "так, потрібно не відволікатися, як ні як - проект року чекає."),
        ], show_counter=False) == "main_menu": return

        slide_out(bg_final, box_rect)

        # Міні-кнопки на vyluchua.png
        try:
            btn_img = pygame.image.load("assets/image/KnopkaVseYznay.png").convert_alpha()
            btn_img = pygame.transform.scale(btn_img, (80, 80))
        except: btn_img = pygame.Surface((80, 80)); btn_img.fill((200,200,0))

        btn_positions = [
            (0.15, 0.50, "парк, моє найулюблиніше місце, через нього я йду на роботу"),
            (0.28, 0.45, "мегаполіс, там я живу"),
            (0.52, 0.35, "мій проект, роблять дуже швидко"),
            (0.84, 0.50, "багряний ліс, зробили для піднятя цін на помешкання"),
            (0.88, 0.68, "Вулиця 07"),
        ]
        btn_rects = []
        for x_ratio, y_ratio, hint in btn_positions:
            x = int(WIDTH * x_ratio) - 40; y = int(HEIGHT * y_ratio) - 40
            btn_rects.append((pygame.Rect(x, y, 80, 80), hint))

        def draw_multiline_text(surf, text, font, color, center_x, top_y, max_width):
            words = text.split(" ")
            lines = []; current_line = ""
            for word in words:
                test_line = current_line + word + " "
                if font.size(test_line)[0] <= max_width:
                    current_line = test_line
                else:
                    lines.append(current_line); current_line = word + " "
            lines.append(current_line)
            y = top_y
            for line in lines:
                line_surf = font.render(line, True, color)
                line_rect = line_surf.get_rect(centerx=center_x, y=y)
                for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                    outline_surf = font.render(line, True, (0,0,0))
                    surf.blit(outline_surf, (line_rect.x + dx, line_rect.y + dy))
                surf.blit(line_surf, line_rect)
                y += font.get_height() + 2
            return y

        waiting = True
        while waiting:
            clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        settings_menu(in_lobby=False)
                        if FORCE_LOBBY: return
                    elif event.key == pygame.K_SPACE:
                        waiting = False

            screen.blit(bg_final, (0,0))
            for rect, hint in btn_rects:
                hover = rect.collidepoint(mouse_pos)
                if hover:
                    scaled = pygame.transform.smoothscale(btn_img, (72,72))
                    scaled_rect = scaled.get_rect(center=rect.center)
                    screen.blit(scaled, scaled_rect)
                    draw_multiline_text(screen, hint, font_small, (255,255,255), rect.centerx, rect.top - 10, 200)
                else:
                    screen.blit(btn_img, rect.topleft)
            pygame.display.update()

        # ---------- КІНЕЦЬ vyluchua ----------
        fade_to_black()

        # --- сцена house.png + 15 фраз (без музики) ---
        if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "house_15phrases":
            SKIP_TO_SCENE = None if SKIP_TO_SCENE == "house_15phrases" else SKIP_TO_SCENE
            current_bg = bg_house; current_scene_name = "house_15phrases"
            set_scene_music(None)
            fade_in_surface(bg_house, duration=1.0)
            box_rect = slide_in(bg_house, HEIGHT - box_h - 50)
            if run_multiple_phrases(bg_house, box_rect, dialog_box_img, [
                ("вчитель", "знову дім"),
                ("вчитель", "мій улюблений дім"),
                ("вчитель", "думаю в дитинстві я й не уявляв що дім сина мільярдера буде виглядати"),
                ("вчитель", "ось так 0_0"),
                ("вчитель", "але маєм що маєм"),
                ("вчитель", "тепер що до завдання. як мене там вчили?"),
                ("вчитель", "визначити скільки в мене задач - їхній пріоритет"),
                ("вчитель", "від 1 до 10"),
                ("вчитель", "перше - розібрати проекти моїх учнів"),
                ("вчитель", "значність: 9 балів"),
                ("вчитель", "друге - по прибирати на столі"),
                ("вчитель", "значність: 2 бала"),
                ("вчитель", "третє - прийняти спогадо-забуваючі таблетки"),
                ("вчитель", "значність: 9 балів"),
                ("вчитель", "не пам'ятаю, навіщо я їх п'ю, але якщо я щось хотів забути"),
                ("вчитель", "означає що в цьому була потреба"),
                ("вчитель", "а також мій головний проект, я зроблю завтра"),
            ], show_counter=False) == "main_menu": return
            slide_out(bg_house, box_rect)
            fade_to_black()

        # --- сцена StolHouse.png + 5 фраз (без музики) ---
        try:
            bg_stol = pygame.image.load("assets/image/StolHouse.png").convert()
            bg_stol = pygame.transform.scale(bg_stol, (WIDTH, HEIGHT))
        except: bg_stol = pygame.Surface((WIDTH, HEIGHT)); bg_stol.fill((40, 50, 40))

        if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "stolhouse_5phrases":
            SKIP_TO_SCENE = None if SKIP_TO_SCENE == "stolhouse_5phrases" else SKIP_TO_SCENE
            current_bg = bg_stol; current_scene_name = "stolhouse_5phrases"
            set_scene_music(None)
            fade_in_surface(bg_stol, duration=1.0)
            box_rect = slide_in(bg_stol, HEIGHT - box_h - 50)
            if run_multiple_phrases(bg_stol, box_rect, dialog_box_img, [
                ("вчитель", "почну з проектів моїх школярів"),
                ("вчитель", "мда."),
                ("вчитель", "не проекти - а якийсь цирк шапіто!"),
                ("вчитель", "головне не забути що в сучасному світі, оцінювання проходе по 10-ти бальній системі"),
                ("вчитель", "Почнемо."),
            ], show_counter=False) == "main_menu": return

            # --- МІНІ-ГРА ---
            correct_answers = mini_game_grading(bg_stol, box_rect, dialog_box_img)
            slide_out(bg_stol, box_rect)
            fade_to_black()

            # --- СПІЛЬНА СЦЕНА ПІСЛЯ ОЦІНЮВАННЯ (з фоном house.png) ---
            if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "common_after_grading":
                SKIP_TO_SCENE = None
                common_scene_after_grading(bg_house, dialog_box_img, box_w, box_h)

            # --- РОЗГАЛУЖЕННЯ ---
            if SKIP_TO_SCENE is None or SKIP_TO_SCENE == "branch_0_2":
                SKIP_TO_SCENE = None
                if correct_answers <= 2:
                    branch_0_2(dialog_box_img, box_w, box_h)
                else:
                    fade_to_black()
            return

# ==================== НОВІ ФУНКЦІЇ ====================
def common_scene_after_grading(bg_house, dialog_box_img, box_w, box_h):
    global current_bg, current_scene_name
    current_bg = bg_house; current_scene_name = "common_after_grading"
    target_y = HEIGHT - box_h - 50

    try:
        bg_strah = pygame.image.load("assets/image/StrahDad.png").convert()
        bg_strah = pygame.transform.scale(bg_strah, (WIDTH, HEIGHT))
    except: bg_strah = pygame.Surface((WIDTH, HEIGHT)); bg_strah.fill((0,0,0))
    strah_sound = play_sound("assets/sound/ZvukStraha.mp3", 0.8)
    screen.blit(bg_strah, (0,0))
    pygame.display.update()
    pygame.time.delay(1000)
    if strah_sound: strah_sound.fadeout(300)
    screen.blit(bg_house, (0,0))
    pygame.display.update()
    pygame.time.delay(200)

    box_rect = animate_slide_in(bg_house, target_y, dialog_box_img, box_w, box_h)

    if run_single_phrase(bg_house, box_rect, dialog_box_img, ("вчитель", "здається я згадав нащо мені спогадо-забуваючі таблетки")) == "main_menu": return
    if run_single_phrase(bg_house, box_rect, dialog_box_img, ("..")) == "main_menu": return

    tabletka_sound = play_sound("assets/sound/tabletka.mp3", 0.5)
    for i in range(1, 5):
        try:
            tb = pygame.image.load(f"assets/image/tabletka{i}.png").convert()
            tb = pygame.transform.scale(tb, (WIDTH, HEIGHT))
        except: tb = pygame.Surface((WIDTH, HEIGHT)); tb.fill((100,100,100))
        screen.blit(tb, (0,0))
        pygame.display.update()
        pygame.time.delay(500)
    if tabletka_sound: tabletka_sound.stop()

    if run_single_phrase(bg_house, box_rect, dialog_box_img, ("вчитель", "пора лягати спати")) == "main_menu": return

    animate_slide_out(bg_house, box_rect, dialog_box_img)
    fade_to_black()

def branch_0_2(dialog_box_img, box_w, box_h):
    global current_bg, current_scene_name
    target_y = HEIGHT - box_h - 50

    fade_to_white(1.0)
    try:
        bg_detivdome = pygame.image.load("assets/image/detivdome.png").convert()
        bg_detivdome = pygame.transform.scale(bg_detivdome, (WIDTH, HEIGHT))
    except: bg_detivdome = pygame.Surface((WIDTH, HEIGHT)); bg_detivdome.fill((200,200,200))
    current_bg = bg_detivdome; current_scene_name = "detivdome"
    fade_in_from_color(bg_detivdome, 1.0, (255,255,255))
    box_rect = animate_slide_in(bg_detivdome, target_y, dialog_box_img, box_w, box_h)
    run_multiple_phrases(bg_detivdome, box_rect, dialog_box_img, [
        ("???", "АГОВ"),
        ("???(ніби толпа)", "ВИ НАС ЧУЄТЕ???"),
        ("боб", "Арнольд, ви чуєте нас?"),
    ], show_counter=False)
    animate_slide_out(bg_detivdome, box_rect, dialog_box_img)

    fade_to_white(1.0)
    try:
        bg_palate = pygame.image.load("assets/image/deti_v_palate.png").convert()
        bg_palate = pygame.transform.scale(bg_palate, (WIDTH, HEIGHT))
    except: bg_palate = pygame.Surface((WIDTH, HEIGHT)); bg_palate.fill((150,150,150))
    current_bg = bg_palate; current_scene_name = "deti_v_palate"
    fade_in_from_color(bg_palate, 1.0, (255,255,255))
    box_rect = animate_slide_in(bg_palate, target_y, dialog_box_img, box_w, box_h)
    run_multiple_phrases(bg_palate, box_rect, dialog_box_img, [
        ("???(ніби толпа)", "містер Арнольд, ви чуєте нас"),
        ("???(ніби толпа)", "агов, так, він прокинувся"),
        ("арнольд", "діти, ви що тут робите"),
        ("арнольд", "і. Де я?"),
        ("учні", "ви в лікарні"),
        ("боб", "коли ви поставили погані оцінки, ми дуже обурилися і ми ну вирішили прийти до вас, але двері ніхто не відчиняв"),
        ("боб", "ми попросили дорослих відкрити нам двері, і побачили вас без свідомості, а далі ви все пам'ятаєте"),
        ("арнольд", "охх, щось мені ця нарада була лишня"),
        ("арнольд", "можливо краще звільнитися?"),
        ("арнольд", "ця робота мене вже втомила, можливо я і не так уявляв пенсію в 35, але як є"),
        ("арнольд", "буду рухатися далі тихо"),
        ("арнольд", "не спеша"),
        ("арнольд", "без суїти"),
        ("арнольд", "ніби далі мене чекає щось цікаве"),
        ("арнольд", "з некою іронією"),
        ("учні", "нііі, ви наш найулюбленіший вчитель"),
        ("арнольд", "діти ви мої діти, підростете, якщо матимете бажання йти по професії архітектора"),
        ("арнольд", "йдіть в мій університет, і ми там зустрінемося"),
        ("учні", "усі захочемо!"),
        ("арнольд", "хехе, це ми побачимо, наразі можете йти додому, скільки зараз часу?"),
        ("арнольд", "і посекрету скажу(медсестрам недуже подобається коли ви всі тут)"),
        ("арнольд", "тому бувайте"),
        ("учні", "ДОПОБАЧЕННЯ"),        
    ], show_counter=False)
    animate_slide_out(bg_palate, box_rect, dialog_box_img)

    try:
        bg_def = pygame.image.load("assets/image/palata_defolt.png").convert()
        bg_def = pygame.transform.scale(bg_def, (WIDTH, HEIGHT))
    except: bg_def = pygame.Surface((WIDTH, HEIGHT)); bg_def.fill((100,100,100))
    current_bg = bg_def; current_scene_name = "palata_defolt"
    screen.blit(bg_def, (0,0))
    pygame.display.update()
    box_rect = animate_slide_in(bg_def, target_y, dialog_box_img, box_w, box_h)
    run_multiple_phrases(bg_def, box_rect, dialog_box_img, [
        ("арнольд", "значить, їм подобається мої уроки >0_0<"),
        ("арнольд", "значить я даремно переживав?"),
        ("арнольд", "от би так зі всіма проблемами було"),
        ("арнольд", "щоб вони в мить - зникли."),
    ], show_counter=False)
    animate_slide_out(bg_def, box_rect, dialog_box_img)

    play_sound("assets/sound/zevok.mp3", 0.5)
    slow_fade_to_black(4.0)

    try:
        bg_dark = pygame.image.load("assets/image/palata_dark.png").convert()
        bg_dark = pygame.transform.scale(bg_dark, (WIDTH, HEIGHT))
    except: bg_dark = pygame.Surface((WIDTH, HEIGHT)); bg_dark.fill((30,0,0))
    current_bg = bg_dark; current_scene_name = "palata_dark"
    set_scene_music("assets/sound/poppi.mp3")
    play_sound("assets/sound/vzruv.mp3", 0.7)
    screen.blit(bg_dark, (0,0))
    pygame.display.update()
    pygame.time.delay(500)
    box_rect = animate_slide_in(bg_dark, target_y, dialog_box_img, box_w, box_h)
    run_multiple_phrases(bg_dark, box_rect, dialog_box_img, [
        ("арнольд", "еееех, скільки часу, що за звуки"),
        ("арнольд", "стоп."),
        ("арнольд", "нініні ніні."),
        ("арнольд", "мій проект"),
        ("арнольд", "міст!"),
        ("арнольд", "АГОВ, ХТОСЬ МЕНЕ ЧУЄ!"),
        ("арнольд", "що зробити, залишитися тут і надіятися на наявність генераторів"),
        ("арнольд", "чи попробувати віднайти допомогу?"),
    ], show_counter=False)

    choice = make_choice(bg_dark)
    if choice == "left":
        run_multiple_phrases(bg_dark, box_rect, dialog_box_img, [
            ("вчитель", "Ні, не можу..."),
        ], show_counter=False)
        play_sound("assets/sound/stena_ypala_lol.mp3", 0.7)
        run_multiple_phrases(bg_dark, box_rect, dialog_box_img, [
            ("арнольд", "напевно краще залишитися тут"),
            ("арнольд", "тут є генератори"),
            ("арнольд", "покрайні мірі я надіюся."),
            ("арнольд", "вакуум, повітря, як я міг забути"),
            ("арнольд", "стоп"),
            ("арнольд", "н-ні-н"),
            ("арнольд", "нічим дихати"),
            ("арнольд", "пробоїна"),
            ("арнольд", "міст"),
            ("арнольд", "де всі люди-и"),
            ("арнольд", "чом;м'у нік!ого немає"),
            ("арнольд", "д€ всі інші а7хітектори"),
            ("арнольд", "як в0ни не заqітили мою пропажу"),
            ("арнольд", "ч5 мав батько на цеu раз план"),
            ("арнольд", "хотя як вIн міг передбачити це"),
            ("арнольд", "ця помилка моя"),
            ("арнольд", "я не повинен залежати від секретних планів свого батька"),
            ("арнольд", "аноксія.."),
            ("арнольд", "....."),
            ("арнольд", "...."),
            ("арнольд", "..."),
            ("арнольд", ".."),
            ("арнольд", "."),
            ("арнольд", "чому я все ще живу, що сталося"),
            ("арнольд", "цей незрозумілий запах коли немає прямої подачі кисню."),
            ("арнольд", "хм.."),
            ("арнольд", "ЧАСОВИЙ КОМПЕНСАТОР"),
            ("арнольд", "його включили для того щоб пробоїни не розповсюдились далі"),
            ("арнольд", "але всіх пацієнтів як мене залишили тут.."),
            ("арнольд", "ми проведемо залишок свого життя в стані недостатку кисню."),
            ("арнольд", "."),
            ("арнольд", ".."),
            ("арнольд", "..."),

        ], show_counter=False)
        fade_to_black()
        show_ending("Кінцівка 1. Гипоксія",
                    "непотрібно забувати робити свої справи, особливо коли вони надзвичайно важливі\n"
                    "або хотяб, записувати це, щоб незабути.")
    else:
        try:
            bg_kor = pygame.image.load("assets/image/koridor.bolnici.png").convert()
            bg_kor = pygame.transform.scale(bg_kor, (WIDTH, HEIGHT))
        except: bg_kor = pygame.Surface((WIDTH, HEIGHT)); bg_kor.fill((70,70,70))
        fade_to_black()
        current_bg = bg_kor; current_scene_name = "koridor_bolnici"
        set_scene_music("assets/sound/poppi.mp3")
        fade_in_surface(bg_kor, duration=1.0)
        box_rect = animate_slide_in(bg_kor, target_y, dialog_box_img, box_w, box_h)
        run_multiple_phrases(bg_kor, box_rect, dialog_box_img, [
            ("арнольд", "агов, де всі, напоміч!"),
            ("арнольд", "де всі ділися"),
            ("арнольд", "чому ніхто не виходе з палат"),
            ("арнольд", "їм байдуже що сталося?"),
            ("арнольд", "чомусь мені стає складно ходити"),
            ("арнольд", "а кисень -"),
            ("арнольд", "став якимось, - розряженим!?"),
            ("арнольд", "НАПОМіч..."),
            ("арнольд", "чи це пробоїна все таки?"),
            ("арнольд", "чому м€не нІхто не ряту€€"),
            ("арнольд", "складно"),
            ("арнольд", "склад."),
            ("арнольд", "ск.."),
            ("арнольд", "дихати."),
            ("арнольд", "."),
            ("арнольд", ".."),
            ("арнольд", "..."),
        ], show_counter=False)
        fade_to_black()
        show_ending("Кінцівка 2. Безкінечний шлях",
                    "можливо треба було краще просити на допомогу\n"
                    "та й нічого ти не засвоїв за своє життя")

def make_choice(bg):
    font = font_mid
    texts = ["ЗАЛИШИТИСЯ", "ПІТИ"]
    left_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 30, 200, 60)
    right_rect = pygame.Rect(WIDTH//2 + 50, HEIGHT//2 - 30, 200, 60)

    while True:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: pass
            if event.type == pygame.MOUSEBUTTONDOWN:
                if left_rect.collidepoint(mouse_pos): return "left"
                if right_rect.collidepoint(mouse_pos): return "right"

        screen.blit(bg, (0,0))
        for i, text in enumerate(texts):
            col = (255,255,255) if (left_rect if i==0 else right_rect).collidepoint(mouse_pos) else (150,150,150)
            t_surf = font.render(text, True, col)
            t_rect = t_surf.get_rect(center=(WIDTH//2 - 150 if i==0 else WIDTH//2 + 150, HEIGHT//2))
            screen.blit(t_surf, t_rect)
        pygame.display.update()

def show_ending(title, subtitle):
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        r = min(80, int(50 + 30 * (y/HEIGHT))); g = 0; b = min(50, int(20 + 30 * (1 - y/HEIGHT)))
        pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))
    screen.blit(bg, (0,0))
    title_surf = font_big.render(title, True, (255, 100, 100))
    title_rect = title_surf.get_rect(center=(WIDTH//2, HEIGHT//2 - 60))
    screen.blit(title_surf, title_rect)
    lines = subtitle.split('\n')
    y_offset = HEIGHT//2
    for line in lines:
        line_surf = font_small.render(line, True, (255, 200, 200))
        line_rect = line_surf.get_rect(center=(WIDTH//2, y_offset))
        screen.blit(line_surf, line_rect)
        y_offset += 30
    pygame.display.update()
    wait_start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - wait_start < 5000:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN: return
        clock.tick(FPS)

def fade_to_white(duration=1.0):
    frames = int(FPS * duration)
    white = pygame.Surface((WIDTH, HEIGHT))
    white.fill((255,255,255))
    for i in range(frames + 1):
        alpha = int(255 * i / frames)
        white.set_alpha(alpha)
        screen.blit(white, (0,0))
        pygame.display.update()
        clock.tick(FPS)

def fade_in_from_color(surface, duration, bg_color):
    frames = int(FPS * duration)
    for i in range(frames + 1):
        alpha = int(255 * i / frames)
        surf_copy = surface.copy()
        surf_copy.set_alpha(alpha)
        scr = pygame.Surface((WIDTH, HEIGHT))
        scr.fill(bg_color)
        screen.blit(scr, (0,0))
        screen.blit(surf_copy, (0,0))
        pygame.display.update()
        clock.tick(FPS)

# ---------------- ДОДАТКОВІ ФУНКЦІЇ ----------------
def run_single_phrase(bg, box_rect, dialog_box_img, phrase):
    global FORCE_LOBBY, current_phrase_index, current_phrases
    current_phrases = [phrase]; current_phrase_index = 0
    name, text = phrase
    displayed = ""
    char_idx = 0
    last_time = pygame.time.get_ticks()
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    result = settings_menu(in_lobby=False)
                    if FORCE_LOBBY: return "main_menu"
                    continue
                elif event.key == pygame.K_SPACE:
                    if char_idx < len(text):
                        displayed = text; char_idx = len(text)
                    else: return
        now = pygame.time.get_ticks()
        if char_idx < len(text) and now - last_time > typing_speed:
            displayed += text[char_idx]; char_idx += 1; last_time = now

        screen.blit(bg, (0,0))
        t = pygame.time.get_ticks() // 20
        line_y = box_rect.top - 10
        line_start_x = box_rect.left + 25
        line_end_x = box_rect.right - 15
        line_width = line_end_x - line_start_x
        if line_width > 0:
            line_surf = pygame.Surface((line_width, 5), pygame.SRCALPHA)
            for x in range(line_width):
                phase = ((x + t) % 200) / 200.0
                r = int(80 + 40 * math.sin(phase * 2 * math.pi))
                g = int(120 + 50 * math.cos(phase * 2 * math.pi))
                b = int(200 + 30 * math.sin(phase * 3))
                col = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
                for py in range(5): line_surf.set_at((x, py), col)
            screen.blit(line_surf, (line_start_x, line_y))

        dialog_copy = dialog_box_img.copy(); dialog_copy.set_alpha(220)
        screen.blit(dialog_copy, box_rect.topleft)
        name_surf = font_small.render(name, True, (220,230,255))
        screen.blit(name_surf, (box_rect.left+25, box_rect.top-40))
        dialog_font = get_dialog_font()
        text_x = box_rect.left+45
        text_area = pygame.Rect(text_x, box_rect.top+35, box_rect.width-120, box_rect.height-40)
        words = displayed.split(" ")
        lines = []; cur_line = ""
        for w in words:
            test = cur_line + w + " "
            if dialog_font.size(test)[0] < text_area.width:
                cur_line = test
            else:
                lines.append(cur_line); cur_line = w + " "
        lines.append(cur_line)
        y = text_area.top
        for line in lines:
            line_surf = dialog_font.render(line, True, (230,230,250))
            screen.blit(line_surf, (text_area.left, y))
            y += dialog_font.get_height() + 4
        pygame.display.update()

def run_multiple_phrases(bg, box_rect, dialog_box_img, phrases, show_counter=True, start_index=0):
    global FORCE_LOBBY, current_phrase_index, current_phrases
    current_phrases = phrases
    current_idx = start_index
    displayed_text = ""
    char_index = 0
    last_char_time = pygame.time.get_ticks()
    done = False
    ui_hidden = False

    btn_w, btn_h = 40, 30
    btn_x = box_rect.right - 90
    btn_y_start = box_rect.top + 45
    btn_skip_back = pygame.Rect(btn_x, btn_y_start, btn_w, btn_h)
    btn_forward   = pygame.Rect(btn_x, btn_y_start + 40, btn_w, btn_h)
    btn_back      = pygame.Rect(btn_x, btn_y_start + 80, btn_w, btn_h)
    btn_toggle    = pygame.Rect(btn_x, btn_y_start + 120, btn_w, btn_h)

    def draw_nav_button(rect, symbol, active=True):
        color = (60, 80, 120) if active else (40, 50, 70)
        border = (150, 180, 220) if active else (80, 90, 110)
        pygame.draw.rect(screen, color, rect, border_radius=6)
        pygame.draw.rect(screen, border, rect, 2, border_radius=6)
        txt = font_small.render(symbol, True, (220, 220, 255) if active else (150, 150, 170))
        screen.blit(txt, txt.get_rect(center=rect.center))

    while not done:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    result = settings_menu(in_lobby=False)
                    if FORCE_LOBBY: return "main_menu"
                    continue
                elif event.key == pygame.K_SPACE and not ui_hidden:
                    if char_index < len(phrases[current_idx][1]):
                        displayed_text = phrases[current_idx][1]
                        char_index = len(displayed_text)
                    else:
                        if current_idx < len(phrases) - 1:
                            current_idx += 1
                            displayed_text = ""
                            char_index = 0
                            last_char_time = pygame.time.get_ticks()
                        else: done = True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_toggle.collidepoint(event.pos): ui_hidden = not ui_hidden
                if not ui_hidden:
                    if btn_skip_back.collidepoint(event.pos):
                        current_idx = len(phrases) - 1
                        displayed_text = phrases[current_idx][1]
                        char_index = len(displayed_text)
                    elif btn_forward.collidepoint(event.pos):
                        if char_index < len(phrases[current_idx][1]):
                            displayed_text = phrases[current_idx][1]
                            char_index = len(displayed_text)
                        else:
                            if current_idx < len(phrases) - 1:
                                current_idx += 1
                                displayed_text = ""
                                char_index = 0
                                last_char_time = pygame.time.get_ticks()
                            else: done = True
                    elif btn_back.collidepoint(event.pos) and current_idx > 0:
                        current_idx -= 1
                        displayed_text = ""
                        char_index = 0
                        last_char_time = pygame.time.get_ticks()

        current_phrase_index = current_idx

        now = pygame.time.get_ticks()
        if char_index < len(phrases[current_idx][1]) and now - last_char_time > typing_speed:
            displayed_text += phrases[current_idx][1][char_index]
            char_index += 1
            last_char_time = now

        screen.blit(bg, (0,0))
        if not ui_hidden:
            t = pygame.time.get_ticks() // 20
            line_y = box_rect.top - 10
            line_start_x = box_rect.left + 25
            line_end_x = box_rect.right - 15
            line_width = line_end_x - line_start_x
            if line_width > 0:
                line_surf = pygame.Surface((line_width, 5), pygame.SRCALPHA)
                for x in range(line_width):
                    phase = ((x + t) % 200) / 200.0
                    r = int(80 + 40 * math.sin(phase * 2 * math.pi))
                    g = int(120 + 50 * math.cos(phase * 2 * math.pi))
                    b = int(200 + 30 * math.sin(phase * 3))
                    col = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
                    for py in range(5): line_surf.set_at((x, py), col)
                screen.blit(line_surf, (line_start_x, line_y))

            dialog_copy = dialog_box_img.copy(); dialog_copy.set_alpha(220)
            screen.blit(dialog_copy, box_rect.topleft)
            name_surf = font_small.render(phrases[current_idx][0], True, (220,230,255))
            screen.blit(name_surf, (box_rect.left+25, box_rect.top-40))
            dialog_font = get_dialog_font()
            text_x = box_rect.left+45
            text_area = pygame.Rect(text_x, box_rect.top+35, box_rect.width-120, box_rect.height-40)
            words = displayed_text.split(" ")
            lines = []; cur_line = ""
            for w in words:
                test = cur_line + w + " "
                if dialog_font.size(test)[0] < text_area.width:
                    cur_line = test
                else:
                    lines.append(cur_line); cur_line = w + " "
            lines.append(cur_line)
            y = text_area.top
            for line in lines:
                line_surf = dialog_font.render(line, True, (230,230,250))
                screen.blit(line_surf, (text_area.left, y))
                y += dialog_font.get_height() + 4

            draw_nav_button(btn_skip_back, ">>", current_idx < len(phrases)-1)
            draw_nav_button(btn_forward, ">", current_idx < len(phrases)-1)
            draw_nav_button(btn_back, "<", current_idx > 0)

        if show_counter and not ui_hidden:
            counter = font_very_small.render(f"{current_idx+1}/{len(phrases)}", True, (180,200,220))
            screen.blit(counter, (btn_x + (btn_w - counter.get_width())//2, btn_toggle.bottom + 8))

        toggle_symbol = "X" if not ui_hidden else "V"
        draw_nav_button(btn_toggle, toggle_symbol, True)
        pygame.display.update()

def mini_game_grading(bg, box_rect, dialog_box_img):
    true_grades = [0, 2, 1, 0, 2, 1]
    total_projects = 6
    correct_count = 0

    btn_w, btn_h = 200, 80
    gap = 40
    total_btn_w = 3 * btn_w + 2 * gap
    start_btn_x = (WIDTH - total_btn_w) // 2
    btn_y = HEIGHT - 200
    btn_rects = [
        pygame.Rect(start_btn_x, btn_y, btn_w, btn_h),
        pygame.Rect(start_btn_x + btn_w + gap, btn_y, btn_w, btn_h),
        pygame.Rect(start_btn_x + 2*(btn_w + gap), btn_y, btn_w, btn_h)
    ]
    btn_labels = ["0-2", "2-4", "4-6"]

    for project_idx in range(total_projects):
        try:
            proj_img = pygame.image.load(f"assets/image/project{project_idx+1}.png").convert_alpha()
        except:
            proj_img = pygame.Surface((500, 300))
            proj_img.fill((70, 70, 100))
            txt_surf = font_mid.render(f"Проєкт {project_idx+1}", True, (200, 200, 200))
            proj_img.blit(txt_surf, (150, 130))

        max_w, max_h = 500, 300
        if proj_img.get_width() > max_w or proj_img.get_height() > max_h:
            ratio = min(max_w / proj_img.get_width(), max_h / proj_img.get_height())
            new_w = int(proj_img.get_width() * ratio)
            new_h = int(proj_img.get_height() * ratio)
            proj_img = pygame.transform.smoothscale(proj_img, (new_w, new_h))
        proj_rect = proj_img.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))

        answered = False
        while not answered:
            clock.tick(FPS)
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: pass
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for idx, rect in enumerate(btn_rects):
                        if rect.collidepoint(mouse_pos):
                            if idx == true_grades[project_idx]:
                                correct_count += 1
                            answered = True
                            break

            screen.blit(bg, (0, 0))
            screen.blit(proj_img, proj_rect)
            for i, rect in enumerate(btn_rects):
                hover = rect.collidepoint(mouse_pos)
                color = (80, 80, 150) if hover else (50, 50, 100)
                pygame.draw.rect(screen, color, rect, border_radius=10)
                pygame.draw.rect(screen, (200, 200, 255), rect, 3, border_radius=10)
                lbl = font_mid.render(btn_labels[i], True, (255, 255, 255))
                lbl_rect = lbl.get_rect(center=rect.center)
                screen.blit(lbl, lbl_rect)
            pygame.display.update()

    return correct_count

def slow_fade_to_black(duration_seconds=6.0):
    frames = int(FPS * duration_seconds)
    fade_surf = pygame.Surface((WIDTH, HEIGHT))
    fade_surf.fill((0,0,0))
    for i in range(frames + 1):
        alpha = int(255 * i / frames)
        fade_surf.set_alpha(alpha)
        screen.blit(fade_surf, (0,0))
        pygame.display.update()
        clock.tick(FPS)

def fade_to_black():
    fade_surf = pygame.Surface((WIDTH, HEIGHT))
    fade_surf.fill((0,0,0))
    for alpha in range(0, 255, 10):
        fade_surf.set_alpha(alpha)
        screen.blit(fade_surf, (0,0))
        pygame.display.update()
        clock.tick(FPS)

def fade_in_surface(surface, duration=1.0):
    frames = int(FPS * duration)
    for i in range(frames + 1):
        alpha = int(255 * i / frames)
        surf_copy = surface.copy()
        surf_copy.set_alpha(alpha)
        screen.fill((0,0,0))
        screen.blit(surf_copy, (0,0))
        pygame.display.update()
        clock.tick(FPS)

# ---------------- ІНТРО ----------------
def intro():
    global FORCE_LOBBY
    try:
        logo_img = pygame.image.load("assets/image/intro_image.jpg").convert()
        logo_size = min(WIDTH, HEIGHT) // 3
        logo_img = pygame.transform.scale(logo_img, (logo_size, logo_size))
        logo_rect = logo_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60))
    except:
        logo_img = pygame.Surface((300, 300)); logo_img.fill((100,100,100))
        logo_rect = logo_img.get_rect(center=(WIDTH//2, HEIGHT//2 - 60))

    try:
        intro_sound = pygame.mixer.Sound("assets/sound/intro_sound.mp3")
        intro_sound.set_volume(0.5)
    except: intro_sound = None

    text_surf = font_big.render("Lgvp_entertaiment present", True, (255,255,255))
    text_rect = text_surf.get_rect(center=(WIDTH//2, HEIGHT//2 + 120))

    alpha = 0; fade_in = True; hold_start = None
    if intro_sound: intro_sound.play()

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        screen.fill((0,0,0))
        img = logo_img.copy(); txt = text_surf.copy()
        img.set_alpha(alpha); txt.set_alpha(alpha)
        screen.blit(img, logo_rect); screen.blit(txt, text_rect)
        if fade_in:
            alpha += 5
            if alpha >= 255: alpha = 255; fade_in = False; hold_start = pygame.time.get_ticks()
        else:
            if pygame.time.get_ticks() - hold_start >= INTRO_HOLD_TIME:
                alpha -= 5
                if alpha <= 0: break
        pygame.display.update()

    if intro_sound: intro_sound.stop()

    fade = pygame.Surface((WIDTH, HEIGHT)); fade.fill((0,0,0))
    for a in range(0, 255, 10):
        fade.set_alpha(a); screen.blit(fade, (0,0))
        pygame.display.update(); clock.tick(FPS)

    lobby_fade()

def lobby_fade():
    fade_surface = pygame.Surface((WIDTH, HEIGHT))
    fade_surface.fill((0,0,0))
    for alpha in range(255, -1, -10):
        clock.tick(FPS)
        draw_lobby(255)
        fade_surface.set_alpha(alpha)
        screen.blit(fade_surface, (0,0))
        pygame.display.update()

def lobby_transition_in():
    fade = pygame.Surface((WIDTH, HEIGHT))
    fade.fill((0,0,0))
    for a in range(0, 255, 10):
        fade.set_alpha(a); screen.blit(fade, (0,0))
        pygame.display.update(); clock.tick(FPS)
    for alpha in range(0, 255, 5):
        clock.tick(FPS)
        bg_copy = lobby_bg.copy(); bg_copy.set_alpha(alpha)
        screen.fill((0,0,0)); screen.blit(bg_copy, (0,0))
        pygame.display.update()
    wait_start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - wait_start < 1000:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        screen.blit(lobby_bg, (0,0)); pygame.display.update(); clock.tick(FPS)
    for alpha in range(0, 255, 5):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        draw_lobby(alpha); pygame.display.update(); clock.tick(FPS)

# ---------------- ГОЛОВНЕ МЕНЮ ----------------
def lobby():
    global FORCE_LOBBY
    try: play_music("assets/sound/lobby_music.mp3")
    except: pass
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    settings_menu(in_lobby=True)
                    play_sound("assets/sound/esc.mp3", 0.5)
                    try: play_music("assets/sound/lobby_music.mp3")
                    except: pass
                    lobby_transition_in()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if new_game_rect.collidepoint(event.pos):
                    game_opening()
                    try: play_music("assets/sound/lobby_music.mp3")
                    except: pass
                    lobby_transition_in()
                elif load_rect.collidepoint(event.pos):
                    load_game_menu(mode="load")
                    try: play_music("assets/sound/lobby_music.mp3")
                    except: pass
                    lobby_transition_in()
                elif settings_rect.collidepoint(event.pos):
                    settings_menu(in_lobby=True)
                    try: play_music("assets/sound/lobby_music.mp3")
                    except: pass
                    lobby_transition_in()
                elif exit_rect.collidepoint(event.pos):
                    pygame.quit(); sys.exit()
        draw_lobby(255)
        pygame.display.update()

# ---------------- ЗАПУСК ----------------
if __name__ == "__main__":
    prologue()
    if FORCE_LOBBY:
        FORCE_LOBBY = False
        lobby()
    else:
        intro()
        lobby()