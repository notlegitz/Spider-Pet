import sys
import os
import random
import math
import webbrowser
from PyQt6.QtCore import Qt, QTimer, QPoint, QRectF
from PyQt6.QtGui import (
    QPainter, QColor, QFont, QPen, QBrush, QAction, 
    QRadialGradient, QLinearGradient, QPainterPath
)
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMenu, QVBoxLayout, QLabel, 
    QPushButton, QMessageBox, QDialog, QHBoxLayout
)

# ---------------------------------------------------------
# INICIO AUTOMÁTICO CON WINDOWS
# ---------------------------------------------------------
def configurar_inicio_automatico(activar=True):
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "SpiderPetEvie"
        
        # sys.executable asegura que se ejecute el .exe empaquetado y no el script de texto
        app_path = sys.executable 
        
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS) as key:
            if activar:
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{app_path}"')
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass
    except Exception as e:
        print(f"Error en autostart: %s" % e)


# ---------------------------------------------------------
# DETECCIÓN UNIVERSAL POR REGISTRO Y DISCOS (STEAM, SPOTIFY, R.E.P.O)
# ---------------------------------------------------------
def buscar_ejecutable(nombre_app):
    unidades = ["C:", "D:", "E:", "F:", "G:"]
    
    if nombre_app == "steam":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                steam_path = winreg.QueryValueEx(key, "SteamExe")[0]
                if os.path.exists(steam_path):
                    return steam_path
        except Exception:
            pass

        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam") as key:
                steam_path = winreg.QueryValueEx(key, "InstallPath")[0]
                exe_path = os.path.join(steam_path, "steam.exe")
                if os.path.exists(exe_path):
                    return exe_path
        except Exception:
            pass

        rutas_posibles = [
            r"Program Files (x86)\Steam\steam.exe",
            r"Program Files\Steam\steam.exe",
            r"Steam\steam.exe",
            r"Games\Steam\steam.exe",
            r"Valve\Steam\steam.exe"
        ]
        for unidad in unidades:
            for rp in rutas_posibles:
                ruta = os.path.join(unidad, rp)
                if os.path.exists(ruta):
                    return ruta
        return None

    elif nombre_app == "spotify":
        username = os.environ.get("USERNAME", "")
        rutas_spotify = [
            os.path.join(r"C:\Users", username, r"AppData\Local\Spotify\Spotify.exe"),
            os.path.join(r"C:\Users", username, r"AppData\Roaming\Spotify\Spotify.exe")
        ]
        for unidad in unidades:
            alt_path = os.path.join(unidad, r"Users", username, r"AppData\Local\Spotify\Spotify.exe")
            if os.path.exists(alt_path): return alt_path
        for r in rutas_spotify:
            if os.path.exists(r): return r
        return None

    return None


# ---------------------------------------------------------
# CONSOLA EVIE CONTROL CENTER (ANIMACIÓN DINÁMICA DE INTERFAZ)
# ---------------------------------------------------------
class LauncherDialog(QDialog):
    def __init__(self, mode="spiderman", lang="es", parent=None):
        super().__init__(parent)
        self.mode = mode
        self.lang = lang
        self.glow_step = 0
        
        if self.mode == "spidergwen":
            self.ui_timer = QTimer(self)
            self.ui_timer.timeout.connect(self.animate_ui)
            self.ui_timer.start(50)

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("EVIE Control Center v2026.27.03")
        self.setFixedSize(420, 560)
        self.apply_styles()

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(25, 20, 25, 20)
        
        titulo_txt = "🕷️ EVIE CONTROL CENTER" if self.mode == "spiderman" else "💖 EVIE CONTROL CENTER (GWEN)"
        self.title = QLabel(titulo_txt)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_col = "#ff66cc" if self.mode == "spidergwen" else "#ef4444"
        self.title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {title_col}; margin-bottom: 2px;")
        layout.addWidget(self.title)

        desc_txt = "⚡ Seleccione un protocolo de acceso:" if self.lang == "es" else "⚡ Select access protocol:"
        desc = QLabel(desc_txt)
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: #94a3b8; font-size: 12px; font-style: italic;")
        layout.addWidget(desc)

        txt_steam = "🎮  Abrir Steam" if self.lang == "es" else "🎮  Open Steam"
        btn_steam = QPushButton(txt_steam)
        btn_steam.clicked.connect(self.lanzar_steam)
        layout.addWidget(btn_steam)

        txt_repo = "🕹️  Ejecutar R.E.P.O" if self.lang == "es" else "🕹️  Launch R.E.P.O"
        btn_repo = QPushButton(txt_repo)
        btn_repo.clicked.connect(self.lanzar_repo)
        layout.addWidget(btn_repo)

        txt_spotify = "🎵  Abrir Spotify" if self.lang == "es" else "🎵  Open Spotify"
        btn_spotify = QPushButton(txt_spotify)
        btn_spotify.clicked.connect(self.lanzar_spotify)
        layout.addWidget(btn_spotify)

        txt_youtube = "▶️  Abrir YouTube" if self.lang == "es" else "▶️  Open YouTube"
        btn_youtube = QPushButton(txt_youtube)
        btn_youtube.clicked.connect(lambda: webbrowser.open("https://www.youtube.com"))
        layout.addWidget(btn_youtube)

        txt_auto = "⚙️  Activar Inicio Automático" if self.lang == "es" else "⚙️  Enable Autostart"
        btn_autostart = QPushButton(txt_auto)
        btn_autostart.clicked.connect(self.toggle_autostart)
        layout.addWidget(btn_autostart)

        footer = QLabel("Creado por LegIT © 2026 usando python\nVersión 2026.27.03")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #64748b; font-size: 11px; margin-top: 5px; line-height: 1.4;")
        layout.addWidget(footer)

        logo_label = QLabel("◆ ❖ LegIT ❖ ◆")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet(f"color: {title_col}; font-weight: bold; font-size: 10px; letter-spacing: 3px;")
        layout.addWidget(logo_label)

        self.setLayout(layout)

    def apply_styles(self):
        if self.mode == "spidergwen":
            glow_intensity = int(180 + 75 * math.sin(self.glow_step))
            border_col = f"rgb(236, 72, {glow_intensity})"
            bg_style = "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1a051d, stop:1 #3b0744);"
            text_col = "#f472b6"
            btn_bg = "rgba(59, 7, 68, 0.9);"
            btn_border = f"2px solid {border_col};"
            btn_hover = "#ec4899"
            btn_hover_text = "#1a051d"
        else:
            bg_style = "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #030712, stop:1 #050b14);"
            text_col = "#38bdf8"
            btn_bg = "rgba(15, 23, 42, 0.9);"
            btn_border = "2px solid #ef4444;"
            btn_hover = "#ef4444"
            btn_hover_text = "#030712"

        self.setStyleSheet(f"""
            QDialog {{
                {bg_style}
                color: {text_col};
                font-family: 'Segoe UI', Arial, sans-serif;
            }}
            QLabel {{
                color: {text_col};
                font-size: 13px;
            }}
            QPushButton {{
                background-color: {btn_bg};
                color: {text_col};
                border: {btn_border};
                border-radius: 12px;
                padding: 10px;
                font-weight: bold;
                font-size: 13px;
                text-align: left;
                padding-left: 20px;
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
                color: {btn_hover_text};
            }}
        """)

    def animate_ui(self):
        self.glow_step += 0.1
        self.apply_styles()

    def lanzar_steam(self):
        path = buscar_ejecutable("steam")
        if path and os.path.exists(path):
            os.startfile(path)
        else:
            try:
                os.startfile("steam://open/main")
            except Exception as e:
                msg = f"No se pudo iniciar Steam: {e}" if self.lang == "es" else f"Could not start Steam: {e}"
                QMessageBox.warning(self, "EVIE Security", msg)

    def lanzar_spotify(self):
        path = buscar_ejecutable("spotify")
        if path and os.path.exists(path):
            os.startfile(path)
        else:
            try:
                os.startfile("spotify:")
            except Exception:
                webbrowser.open("https://open.spotify.com")

    def lanzar_repo(self):
        # AppID oficial y correcto de R.E.P.O. en Steam: 3241660
        steam_path = buscar_ejecutable("steam")
        repo_app_id = "3241660"
        
        if steam_path and os.path.exists(steam_path):
            try:
                os.spawnl(os.P_DETACH, steam_path, f'"{steam_path}"', "-applaunch", repo_app_id)
                return
            except Exception:
                pass
        
        try:
            os.startfile(f"steam://rungameid/{repo_app_id}")
        except Exception:
            msg = "No se pudo conectar con el cliente de Steam para iniciar R.E.P.O." if self.lang == "es" else "Could not connect to Steam client to launch R.E.P.O."
            QMessageBox.warning(self, "EVIE Security", msg)

    def toggle_autostart(self):
        configurar_inicio_automatico(True)
        msg = "¡Inicio automático con Windows activado!" if self.lang == "es" else "Windows autostart enabled!"
        QMessageBox.information(self, "Sistema EVIE", msg)


# ---------------------------------------------------------
# PET PRINCIPAL CON FLOTADO FLUIDO Y MOVIMIENTO NATURAL
# ---------------------------------------------------------
class SpiderPet(QWidget):
    def __init__(self):
        super().__init__()
        
        self.base_size = 180
        self.scale_factor = 1.0  
        self.update_window_size()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        screen = QApplication.primaryScreen().availableGeometry()
        self.fx = float(screen.width() // 2 - self.width() // 2)
        self.fy = float(screen.height() - self.height() - 100)
        self.move(int(self.fx), int(self.fy))

        self.current_suit = "Clásico" 
        self.character_model = "spiderman" 
        self.action_mode = "caminando" 
        self.roaming_enabled = True
        self.facing_left = False
        self.is_dragging = False
        self.lang = "es" 

        self.target_x = self.fx
        self.target_y = self.fy

        self.float_angle = 0.0

        self.mostrar_bienvenida = True
        QTimer.singleShot(4000, self.ocultar_bienvenida)

        self.loop_timer = QTimer(self)
        self.loop_timer.timeout.connect(self.game_loop)
        self.loop_timer.start(16)

        self.ai_timer = QTimer(self)
        self.ai_timer.timeout.connect(self.pick_new_goal)
        self.ai_timer.start(5000)

        self.init_menu()
        self.pick_new_goal()

    def update_window_size(self):
        sz = int(self.base_size * self.scale_factor)
        self.setFixedSize(sz, sz)

    def ocultar_bienvenida(self):
        self.mostrar_bienvenida = False
        self.update()

    def init_menu(self):
        self.context_menu = QMenu(self)
        self.context_menu.setStyleSheet("""
            QMenu {
                background-color: #030712;
                color: #38bdf8;
                border: 1px solid #0ea5e9;
                font-family: 'Segoe UI', sans-serif;
            }
            QMenu::item:selected {
                background-color: #0ea5e9;
                color: #030712;
            }
        """)
        self.actualizar_textos_menu()

    def actualizar_textos_menu(self):
        self.context_menu.clear()
        
        es = (self.lang == "es")
        
        txt_consola = "🤖 Consola EVIE Control Center" if es else "🤖 EVIE Control Center"
        action_evie = QAction(txt_consola, self)
        action_evie.triggered.connect(self.open_launcher)
        self.context_menu.addAction(action_evie)

        char_menu = self.context_menu.addMenu("👤 Personaje" if es else "👤 Character")
        char_menu.addAction("Spider-Man", lambda: self.cambiar_personaje("spiderman"))
        char_menu.addAction("Spider-Gwen", lambda: self.cambiar_personaje("spidergwen"))

        if self.character_model == "spiderman":
            suit_menu = self.context_menu.addMenu("🕷️ Cambiar Traje" if es else "🕷️ Change Suit")
            suit_menu.addAction("Traje Clásico" if es else "Classic Suit", lambda: self.change_suit("Clásico"))
            suit_menu.addAction("Traje Simbionte" if es else "Symbiote Suit", lambda: self.change_suit("Simbionte"))
            suit_menu.addAction("Traje Stark Tech" if es else "Stark Tech", lambda: self.change_suit("Stark"))

        mode_menu = self.context_menu.addMenu("🎮 Comportamiento" if es else "🎮 Behavior")
        mode_menu.addAction("🚶 Movimiento Libre" if es else "🚶 Free Roam", lambda: self.set_behavior("caminando"))
        mode_menu.addAction("🧍 Estático / Flotando" if es else "🧍 Floating Static", lambda: self.set_behavior("estatico"))
        mode_menu.addAction("🕷️ Boca Abajo en Telaraña" if es else "🕷️ Hanging Upside Down", lambda: self.set_behavior("boca_abajo"))

        size_menu = self.context_menu.addMenu("🔍 Cambiar Tamaño (Resize)" if es else "🔍 Resize")
        size_menu.addAction("Pequeño (0.7x)", lambda: self.set_scale(0.7))
        size_menu.addAction("Normal (1.0x)", lambda: self.set_scale(1.0))
        size_menu.addAction("Grande (1.4x)", lambda: self.set_scale(1.4))
        size_menu.addAction("Gigante (1.8x)", lambda: self.set_scale(1.8))

        lang_menu = self.context_menu.addMenu("🌐 Idioma / Language")
        lang_menu.addAction("Español", lambda: self.cambiar_idioma("es"))
        lang_menu.addAction("English", lambda: self.cambiar_idioma("en"))

        self.context_menu.addSeparator()
        self.context_menu.addAction("❌ Cerrar" if es else "❌ Close", QApplication.instance().quit)

    def cambiar_personaje(self, personaje):
        self.character_model = personaje
        self.update()

    def cambiar_idioma(self, idioma):
        self.lang = idioma
        self.actualizar_textos_menu()

    def set_behavior(self, modo):
        self.action_mode = modo
        if modo in ["estatico", "boca_abajo"]:
            self.roaming_enabled = False
        elif modo == "caminando":
            self.roaming_enabled = True
            self.pick_new_goal()
        self.update()

    def change_suit(self, name):
        self.current_suit = name
        self.update()

    def set_scale(self, factor):
        self.scale_factor = factor
        self.update_window_size()
        self.update()

    def open_launcher(self):
        self.launcher = LauncherDialog(mode=self.character_model, lang=self.lang, parent=self)
        self.launcher.exec()

    def pick_new_goal(self):
        if not self.roaming_enabled or self.is_dragging or self.action_mode != "caminando":
            return
        
        screen = QApplication.primaryScreen().availableGeometry()
        self.max_x = screen.width() - self.width()
        self.max_y = screen.height() - self.height()

        self.target_x = float(random.randint(50, max(50, self.max_x)))
        self.target_y = float(random.randint(50, max(50, self.max_y)))
        self.facing_left = self.target_x < self.fx

    def game_loop(self):
        self.float_angle += 0.08
        if self.float_angle > 2 * math.pi:
            self.float_angle -= 2 * math.pi

        if self.is_dragging:
            return

        if self.roaming_enabled and self.action_mode == "caminando":
            dx = self.target_x - self.fx
            dy = self.target_y - self.fy
            dist = (dx*dx + dy*dy)**0.5

            if dist > 3:
                speed = 2.0
                self.fx += (dx / dist) * speed
                self.fy += (dy / dist) * speed
                self.move(int(self.fx), int(self.fy))
            else:
                self.pick_new_goal()

        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.context_menu.exec(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.is_dragging:
            new_pos = event.globalPosition().toPoint() - self.drag_pos
            self.move(new_pos)
            self.fx = float(new_pos.x())
            self.fy = float(new_pos.y())
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = False

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.scale(self.scale_factor, self.scale_factor)

        float_offset = math.sin(self.float_angle) * 4.5

        if self.character_model == "spidergwen":
            pink = QColor(244, 114, 182)
            white = QColor(255, 255, 255)
            black = QColor(20, 20, 30)
            teal = QColor(45, 212, 191)
            hood_blue = QColor(220, 230, 242)
            
            pixel_map = [
                "....HHHHHHHH....",
                "..HHWWWWWWWWHH..",
                ".HWWWWWWWWWWWW..",
                ".HWBBWWBBWWBBW..",
                "HWBBEEBBWBBEEWJH",
                "HWBEEEEBWBEEEEWH",
                "HWEEEEEEWEEEEEWH",
                ".HWEEEEEEEEEEWH.",
                "..HWWWWWWWWWW...",
                "...WWPPWWPPWW...",
                "..WTPPPWWPPTW...",
                ".WBTTPPPPPWTTBW.",
                "BBBB..WWWW..BBBB",
                "BBBB..WWWW..BBBB",
                ".WW....WW....WW.",
                "WWWW..WWWW..WWWW"
            ]
            
            p_size = 6
            offset_x = 32
            offset_y = 35 + float_offset

            if self.facing_left:
                painter.save()
                painter.translate(180, 0)
                painter.scale(-1, 1)

            if self.action_mode == "boca_abajo":
                web_y_end = 45 + float_offset
                painter.setPen(QPen(QColor(220, 220, 240), 2))
                painter.drawLine(90, 0, 90, int(web_y_end))
                
                painter.save()
                painter.translate(90, int(web_y_end) + 48)
                painter.rotate(180)
                painter.translate(-90, -(int(web_y_end) + 48))

            painter.setPen(Qt.PenStyle.NoPen)
            for row in range(len(pixel_map)):
                for col in range(len(pixel_map[row])):
                    char = pixel_map[row][col]
                    if char == ".": continue
                    elif char == "H": painter.setBrush(QBrush(hood_blue))
                    elif char == "W": painter.setBrush(QBrush(white))
                    elif char == "B": painter.setBrush(QBrush(black))
                    elif char == "E": painter.setBrush(QBrush(teal))
                    elif char == "P": painter.setBrush(QBrush(pink))
                    elif char == "T": painter.setBrush(QBrush(pink))
                    elif char == "J": painter.setBrush(QBrush(hood_blue))

                    painter.drawRect(int(offset_x + col * p_size), int(offset_y + row * p_size), p_size, p_size)

            if self.action_mode == "boca_abajo":
                painter.restore()
            if self.facing_left:
                painter.restore()

        else:
            if self.current_suit == "Clásico":
                red, blue, eye, eye_out, spider, web = QColor(215, 25, 35), QColor(25, 65, 160), QColor(240, 248, 255), QColor(15, 15, 20), QColor(240, 240, 240), QColor(140, 0, 0)
            elif self.current_suit == "Simbionte":
                red, blue, eye, eye_out, spider, web = QColor(30, 30, 35), QColor(15, 15, 20), QColor(255, 255, 255), QColor(200, 20, 20), QColor(255, 255, 255), QColor(60, 60, 65)
            else:
                red, blue, eye, eye_out, spider, web = QColor(220, 30, 40), QColor(20, 40, 80), QColor(0, 230, 255), QColor(10, 10, 30), QColor(255, 215, 0), QColor(0, 150, 200)

            pixel_map = [
                "....RRRRRRRR....",
                "..RRRRRRRRRRRR..",
                ".RRRWWWRRRWWWRR.",
                ".RRWWWWWRWWWWWR.",
                "RRWWOOOOWWOOOOWR",
                "RRWOEEEEOWOEEEEW",
                "RRWOEEEEOWOEEEEW",
                "RRRWOEEEOWOEEEWR",
                ".RRRWOOEOWOOEWR.",
                ".RRRRRWWWWWRRRR.",
                "..RRRWWSSWWBRR..",
                ".BBRRRRSSRBRRBB.",
                "BBBB..RRRR..BBBB",
                "BBBB..RRRR..BBBB",
                ".RR....RR....RR.",
                "RRRR..RRRR..RRRR"
            ]

            p_size = 6
            offset_x = 32
            offset_y = 35 + float_offset

            if self.facing_left:
                painter.save()
                painter.translate(180, 0)
                painter.scale(-1, 1)

            if self.action_mode == "boca_abajo":
                web_y_end = 45 + float_offset
                painter.setPen(QPen(QColor(200, 200, 200), 2))
                painter.drawLine(90, 0, 90, int(web_y_end))
                
                painter.save()
                painter.translate(90, int(web_y_end) + 48)
                painter.rotate(180)
                painter.translate(-90, -(int(web_y_end) + 48))

            painter.setPen(Qt.PenStyle.NoPen)
            for row in range(len(pixel_map)):
                for col in range(len(pixel_map[row])):
                    char = pixel_map[row][col]
                    if char == ".": continue
                    elif char == "R": painter.setBrush(QBrush(red))
                    elif char == "B": painter.setBrush(QBrush(blue))
                    elif char == "O": painter.setBrush(QBrush(eye_out))
                    elif char == "E": painter.setBrush(QBrush(eye))
                    elif char == "S": painter.setBrush(QBrush(spider))
                    elif char == "W": painter.setBrush(QBrush(web))

                    painter.drawRect(int(offset_x + col * p_size), int(offset_y + row * p_size), p_size, p_size)

            if self.action_mode == "boca_abajo":
                painter.restore()
            if self.facing_left:
                painter.restore()

        if self.mostrar_bienvenida:
            painter.setPen(QPen(QColor(14, 165, 233), 2))
            painter.setBrush(QBrush(QColor(3, 7, 18, 220)))
            painter.drawRoundedRect(50, 5, 80, 26, 8, 8)
            
            painter.setPen(QPen(QColor(255, 255, 255)))
            painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            painter.drawText(50, 5, 80, 26, Qt.AlignmentFlag.AlignCenter, "¡Hola!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    pet = SpiderPet()
    pet.show()
    pet.raise_()
    pet.activateWindow()

    sys.exit(app.exec())