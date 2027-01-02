import sys
import os
from itertools import accumulate
from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtCore import *

#Visual Practice rev1 © Guillaume Sahuc 2026/12
#https://github.com/microDevSys/VisualPractice
#https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en

#just a tools to practice, if you want to support my work : paypal.me/VisualPractice

VERSION = "1"

# Constants
NOTE_FONT_SIZE = 10
FRET_FONT_SIZE = 10
CHORD_LABEL_FONT_SIZE = 18
MENU_FONT_SIZE = 12
#YOU CAN CHOOSE COLOR HERE = http://guillaume.sahuc.free.fr/couleur.html
NECK_COLOR = "#EEDFCC"
NOTE_COLOR = "#FAEBD7"
# Couleurs pour chaque degré (7 couleurs pour les 7 degrés d'une gamme)
DEGREE_COLORS = [
    "#00AAFF",  # 1er degré (tonique) - bleu
    "#8B8B00",  # 2ème degré - or
    "#4DD24D",  # 3ème degré - vert
    "#FFA500",  # 4ème degré - orange
    "#FF0000",  # 5ème degré - rouge
    "#B139ED",  # 6ème degré - violet
    "#A9A0A0"   # 7ème degré - gris
]
FIRST_NOTE= DEGREE_COLORS[0]  # Couleur du 1er degré (tonique)
FRET_LABELS = [0, 3, 5, 7, 9, 12, 15, 17, 19, 21, 24]
STRING_TUNINGS = ['E', 'B', 'G', 'D', 'A', 'E', 'B', 'F#', 'C#', 'G#']
# Zoom de la vue : valeur par défaut et limites
DEFAULT_ZOOM = 1 / 1.4
MIN_ZOOM = 0.2
MAX_ZOOM = 4.0
# Coin supérieur gauche de la scène, avec une marge autour du premier manche
SCENE_ORIGIN = -40
# Couleur des titres des barres d'outils
TITLE_COLOR = "#FFA500"
DEGREE_NAMES = ["I", "II", "III", "IV", "V", "VI", "VII"]

# Les 7 lettres des notes et leur hauteur (en demi-tons depuis Do)
NOTE_LETTERS = "CDEFGAB"
NATURAL_PITCHES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# Fondamentales qui peuvent s'écrire avec un dièse ou un bémol
ENHARMONIC_ROOTS = {
    "C#": "Db", "D#": "Eb", "F#": "Gb", "G#": "Ab", "A#": "Bb",
    "Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"
}

# Schéma des intervalles pour différents types de gammes
SCALE_TYPES = {
    "major": [2, 2, 1, 2, 2, 2, 1],  # Gamme majeure (Ionien)
    "minor": [2, 1, 2, 2, 1, 2, 2],  # Gamme mineure naturelle (Éolien)
    "minor_harmonic": [2, 1, 2, 2, 1, 3, 1],  # Gamme mineure harmonique
    "minor_melodic_asc": [2, 1, 2, 2, 2, 2, 1],  # Gamme mineure mélodique ascendante
    "minor_melodic_desc": [2, 1, 2, 2, 1, 2, 2],  # Gamme mineure mélodique descendante (identique à naturelle)
    "pentatonic_major": [2, 2, 3, 2, 3],  # Gamme pentatonique majeure
    "pentatonic_minor": [3, 2, 2, 3, 2],  # Gamme pentatonique mineure
    "blues_major": [2, 1, 1, 3, 2, 3],  # Gamme blues majeure
    "blues_minor": [3, 2, 1, 1, 3, 2],  # Gamme blues mineure
    "byzantine": [1, 3, 1, 2, 1, 3, 1],  # Gamme byzantine
    # Modes diatoniques
    "ionian": [2, 2, 1, 2, 2, 2, 1],  # Mode Ionien (identique à la gamme majeure)
    "dorian": [2, 1, 2, 2, 2, 1, 2],  # Mode Dorien
    "phrygian": [1, 2, 2, 2, 1, 2, 2],  # Mode Phrygien
    "lydian": [2, 2, 2, 1, 2, 2, 1],  # Mode Lydien
    "mixolydian": [2, 2, 1, 2, 2, 1, 2],  # Mode Mixolydien
    "aeolian": [2, 1, 2, 2, 1, 2, 2],  # Mode Éolien (identique à la gamme mineure naturelle)
    "locrian": [1, 2, 2, 1, 2, 2, 2]  # Mode Locrien
}

# Famille des modes diatoniques, selon la tierce (et la quinte pour le locrien)
MODE_FAMILIES = {
    "ionian": "major",
    "dorian": "minor",
    "phrygian": "minor",
    "lydian": "major",
    "mixolydian": "major",
    "aeolian": "minor",
    "locrian": "diminished"
}

# Degrés (0 = I ... 6 = VII) des gammes qui n'ont pas exactement une note par degré
SCALE_DEGREES = {
    "pentatonic_major": [0, 1, 2, 4, 5],
    "pentatonic_minor": [0, 2, 3, 4, 6],
    "blues_major": [0, 1, 2, 2, 4, 5],
    "blues_minor": [0, 2, 3, 4, 4, 6]
}

CHORDS_INTERVALS = {
    "major": [0, 4, 7],          # Fondamentale (I), Tierce Majeure (III), Quinte Juste (V)
    "minor": [0, 3, 7],          # Fondamentale (I), Tierce Mineure (bIII), Quinte Juste (V)
    "diminished": [0, 3, 6],     # Fondamentale (I), Tierce Mineure (bIII), Quinte Diminuée (b5)
    "augmented": [0, 4, 8],      # Fondamentale (I), Tierce Majeure (III), Quinte Augmentée (#5)
    "sus2": [0, 2, 7],           # Fondamentale (I), Seconde Majeure (II), Quinte Juste (V)
    "sus4": [0, 5, 7],           # Fondamentale (I), Quarte Juste (IV), Quinte Juste (V)
    "dominant7": [0, 4, 7, 10],  # Fondamentale (I), Tierce Majeure (III), Quinte Juste (V), Septième Mineure (bVII)
    "maj7": [0, 4, 7, 11],       # Fondamentale (I), Tierce Majeure (III), Quinte Juste (V), Septième Majeure (VII)
    "m7": [0, 3, 7, 10],    # Fondamentale (I), Tierce Mineure (bIII), Quinte Juste (V), Septième Mineure (bVII)
    "mMaj7": [0, 3, 7, 11], # Fondamentale (I), Tierce Mineure (bIII), Quinte Juste (V), Septième Majeure (VII)
    "half_dim7": [0, 3, 6, 10],  # Fondamentale (I), Tierce Mineure (bIII), Quinte Diminuée (b5), Septième Mineure (bVII)
    "dim7": [0, 3, 6, 9],        # Fondamentale (I), Tierce Mineure (bIII), Quinte Diminuée (b5), Septième Diminuée (bb7)
    "7sus4": [0, 5, 7, 10]       # Fondamentale (I), Quarte Juste (IV), Quinte Juste (V), Septième Mineure (bVII)
}

# Degrés (0 = I ... 6 = VII) des notes de chaque accord, dans l'ordre de CHORDS_INTERVALS
CHORD_DEGREES = {
    "major": [0, 2, 4],
    "minor": [0, 2, 4],
    "diminished": [0, 2, 4],
    "augmented": [0, 2, 4],
    "sus2": [0, 1, 4],
    "sus4": [0, 3, 4],
    "dominant7": [0, 2, 4, 6],
    "maj7": [0, 2, 4, 6],
    "m7": [0, 2, 4, 6],
    "mMaj7": [0, 2, 4, 6],
    "half_dim7": [0, 2, 4, 6],
    "dim7": [0, 2, 4, 6],
    "7sus4": [0, 3, 4, 6]
}

# Ordre des tonalités dans le cycle des quintes
cycle_of_fifths_major = [
    "C", "G", "D", "A", "E", "B", "F#", # Dièses
     "Db", "Ab" , "Eb", "Bb", "F"  # Bémols
]

cycle_of_fifths_minor = [
    "A minor", "E minor", "B minor", "F# minor", "C# minor", "G# minor",  # Dièses
    "Eb minor", "Bb minor", "F minor",  "C minor",  "G minor", "D minor",     # Bémols
]

def pitch_class(note):
    """Hauteur d'une note (0-11, depuis Do), dièses et bémols compris."""
    return (NATURAL_PITCHES[note[0]] + note.count("#") - note.count("b")) % 12

def spell_note(root, semitones, degree):
    """
    Nomme la note située `semitones` demi-tons au-dessus de `root`.
    Le degré (0 à 6) impose la lettre, l'altération complète la hauteur.
    """
    letter = NOTE_LETTERS[(NOTE_LETTERS.index(root[0]) + degree) % 7]
    offset = (pitch_class(root) + semitones - NATURAL_PITCHES[letter] + 6) % 12 - 6
    return letter + ("#" * offset if offset > 0 else "b" * -offset)

def spell_notes(root, semitones, degrees):
    return [spell_note(root, s, d) for s, d in zip(semitones, degrees)]

def simplest_root(root, semitones, degrees):
    """Choisit, entre `root` et son enharmonique, l'écriture avec le moins d'altérations."""
    candidates = [root]
    if root in ENHARMONIC_ROOTS:
        candidates.append(ENHARMONIC_ROOTS[root])
    # min() garde la fondamentale d'origine en cas d'égalité
    return min(candidates, key=lambda r: sum(len(n) - 1 for n in spell_notes(r, semitones, degrees)))

def get_scale_degrees(scale_type):
    return SCALE_DEGREES.get(scale_type, range(7))

def generate_scale(root, scale_type):
    """Génère les notes d'une gamme à partir de sa fondamentale."""
    if scale_type not in SCALE_TYPES:
        raise ValueError(f"Type de gamme inconnu : {scale_type}")
    semitones = list(accumulate(SCALE_TYPES[scale_type][:-1], initial=0))
    return spell_notes(root, semitones, get_scale_degrees(scale_type))

def is_minor_scale(scale_type):
    """Vrai si la tierce de la gamme est mineure (le locrien, diminué, en fait partie)."""
    return "minor" in scale_type or MODE_FAMILIES.get(scale_type) in ("minor", "diminished")

def generate_scales_in_cycle(scale_type):
    """
    Génère toutes les gammes dans l'ordre du cycle des quintes,
    majeur ou mineur selon la famille de la gamme.
    """
    if scale_type not in SCALE_TYPES:
        raise ValueError(f"Type de gamme inconnu : {scale_type}")

    cycle = cycle_of_fifths_minor if is_minor_scale(scale_type) else cycle_of_fifths_major
    semitones = list(accumulate(SCALE_TYPES[scale_type][:-1], initial=0))
    degrees = get_scale_degrees(scale_type)

    return [generate_scale(simplest_root(tonality.split()[0], semitones, degrees), scale_type)
            for tonality in cycle]

def get_string_tunings(num_strings):
    """Accordage à vide, de la corde la plus aiguë à la plus grave."""
    # 4 et 5 cordes sont des basses : G D A E, plus le B grave à 5 cordes
    if num_strings in (4, 5):
        return STRING_TUNINGS[2:2 + num_strings]
    return STRING_TUNINGS[:num_strings]

def create_styled_combo_box(font, palette, items=None, current_text=None):
    """Helper function to create a styled combo box with common settings."""
    combo = QComboBox()
    combo.setFont(font)
    combo.setPalette(palette)
    if items:
        for item in items:
            if isinstance(item, tuple):
                combo.addItem(str(item[0]), item[1])
            else:
                combo.addItem(item)
    if current_text:
        combo.setCurrentText(current_text)
    return combo

class SpaceComboBox(QComboBox):
    """QComboBox qui avance/recul de façon circulaire avec Haut, Bas ou Espace."""
    def step_selection(self, step):
        count = self.count()
        if count:
            self.setCurrentIndex((self.currentIndex() + step) % count)

    def keyPressEvent(self, event):
        count = self.count()
        if not count:
            return

        if event.key() == Qt.Key_Up:
            # recule et boucle au dernier si on est au premier
            self.step_selection(-1)

        elif event.key() in (Qt.Key_Down, Qt.Key_Space):
            # avance et boucle au premier si on est au dernier
            self.step_selection(1)

            # éviter le comportement par défaut sur espace (validation du bouton par ex.)
            if event.key() == Qt.Key_Space:
                return

        else:
            super().keyPressEvent(event)

class ChevronButton(QToolButton):
    def __init__(self, direction):
        super().__init__()
        self.direction = direction
        self.setToolButtonStyle(Qt.ToolButtonTextOnly)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("black" if self.isDown() else "white"), 4)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)

        center = self.rect().center()
        vertical_direction = 1 if self.direction == Qt.DownArrow else -1
        left = QPoint(center.x() - 12, center.y() - 7 * vertical_direction)
        tip = QPoint(center.x(), center.y() + 7 * vertical_direction)
        right = QPoint(center.x() + 12, center.y() - 7 * vertical_direction)
        painter.drawLine(left, tip)
        painter.drawLine(tip, right)

class ZoomableGraphicsView(QGraphicsView):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setRenderHint(QPainter.Antialiasing)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.ScrollHandDrag)  
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.viewport().grabGesture(Qt.PinchGesture)

    def zoom(self):
        return self.transform().m11()

    def zoom_by(self, factor, anchor=None):
        """
        Multiplie le zoom par `factor`, dans les limites prévues.
        `anchor` (position dans la vue) reste fixe ; par défaut, c'est le pointeur de la souris.
        """
        factor = min(max(self.zoom() * factor, MIN_ZOOM), MAX_ZOOM) / self.zoom()
        scene_anchor = None if anchor is None else self.mapToScene(anchor)
        self.scale(factor, factor)
        if anchor is not None:
            shift = self.mapFromScene(scene_anchor) - anchor
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() + shift.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() + shift.y())

    def set_zoom(self, zoom):
        """Applique un zoom absolu et revient en haut à gauche, sur les réglages."""
        self.resetTransform()
        zoom = min(max(zoom, MIN_ZOOM), MAX_ZOOM)
        self.scale(zoom, zoom)
        self.centerOn(0, 0)

    def wheelEvent(self, event):
        zoom_factor = 1.05
        delta = event.angleDelta().y()
        if delta > 0:
            self.zoom_by(zoom_factor)
        elif delta < 0:
            self.zoom_by(1 / zoom_factor)

    def viewportEvent(self, event):
        # Zoom par pincement sur écran tactile
        if event.type() == QEvent.Gesture:
            pinch = event.gesture(Qt.PinchGesture)
            if pinch:
                center = self.viewport().mapFromGlobal(pinch.centerPoint().toPoint())
                self.zoom_by(pinch.scaleFactor(), center)
                return True
        return super().viewportEvent(event)

def create_toolbar_label(text, font):
    label = QLabel(text)
    label.setFont(font)
    # Le style Windows 11 ignore la palette ici, d'où la feuille de style
    label.setStyleSheet(f"color: {TITLE_COLOR};")
    return label

def create_degree_legend(pixel_ratio=1.0):
    """Une pastille colorée et un chiffre romain par degré, comme les notes du manche."""
    font = QFont("Courier New")
    font.setPointSize(NOTE_FONT_SIZE)
    font.setBold(True)
    widgets = []
    for color, name in zip(DEGREE_COLORS, DEGREE_NAMES):
        pixmap = QPixmap(round(20 * pixel_ratio), round(20 * pixel_ratio))
        pixmap.setDevicePixelRatio(pixel_ratio)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(NOTE_COLOR))
        painter.setPen(QPen(QColor(color), 3))
        painter.drawEllipse(2, 2, 16, 16)
        painter.end()
        circle = QLabel()
        circle.setPixmap(pixmap)
        widgets += [circle, create_toolbar_label(name, font)]
    return widgets

def add_toolbar(window, title, widgets):
    toolbar = window.addToolBar(title)
    toolbar.setMovable(False)
    toolbar.layout().setSpacing(8)
    for widget in widgets:
        toolbar.addWidget(widget)
    return toolbar

def restore_settings(settings, combo_boxes, checkbox):
    """Reprend les derniers choix ; une valeur absente ou inconnue garde celle par défaut."""
    for key, combo in combo_boxes.items():
        combo.setCurrentText(settings.value(key, combo.currentText()))
    checkbox.setChecked(settings.value("all_colors", checkbox.isChecked(), type=bool))

def save_settings(settings, combo_boxes, checkbox):
    for key, combo in combo_boxes.items():
        settings.setValue(key, combo.currentText())
    settings.setValue("all_colors", checkbox.isChecked())

class NoteTextItem(QGraphicsTextItem):
    _shared_font: QFont | None = None

    @classmethod
    def _get_font(cls) -> QFont:
        if cls._shared_font is None:
            f = QFont("Courier New")
            f.setPointSize(NOTE_FONT_SIZE)
            f.setBold(True)
            cls._shared_font = f
        return cls._shared_font

    def __init__(self, x, y, note, *args, **kwargs):
        super().__init__(note, *args, **kwargs)
        self.setDefaultTextColor(QColor("black"))
        self.setFont(self._get_font())
        self.setZValue(50)
        # Les doubles altérations (F##, Bbb) sont plus larges : on les recentre
        self.setPos(x - 11 if len(note) < 3 else x - 15, y + 30)

class NoteItem(QGraphicsEllipseItem):
    def __init__(self, x, y, note, is_first_note=False, degree_index=None, show_all_colors=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setRect(QRectF(x - 10 , y + 30, 20, 20))
        self.setBrush(QBrush(QColor(NOTE_COLOR)))

        pen = QPen()
        if show_all_colors:
            # Mode toutes les couleurs
            if degree_index is not None and 0 <= degree_index < len(DEGREE_COLORS):
                pen.setWidth(3)
                pen.setColor(QColor(DEGREE_COLORS[degree_index]))
        else:
            # Mode uniquement 1er degré
            if is_first_note:
                pen.setWidth(3)
                pen.setColor(QColor(FIRST_NOTE))
        self.setPen(pen)

        text_item = NoteTextItem(x, y, note)
        text_item.setParentItem(self)

class ChordLabelItem(QGraphicsTextItem):
    def __init__(self, x, y, label, *args, **kwargs):
        super().__init__(label, *args, **kwargs)
        self.setDefaultTextColor(QColor("white"))
        font = QFont()
        font.setPointSize(CHORD_LABEL_FONT_SIZE)
        font.setBold(True)
        self.setFont(font)
        self.setZValue(50)
        self.setPos(x, y)

class FretLabelItem(QGraphicsTextItem):
    def __init__(self, x, y, label, *args, **kwargs):
        super().__init__(label, *args, **kwargs)
        self.setDefaultTextColor(QColor("white"))
        font = QFont()
        font.setPointSize(FRET_FONT_SIZE)
        font.setBold(True)
        self.setFont(font)
        self.setZValue(50)
        self.setPos(x - 8, y + 10)

class NeckItem(QGraphicsItem):
    def __init__(self, frets, strings, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.frets = frets
        self.strings = strings

    def boundingRect(self) -> QRectF:
        # Même zone que celle dessinée par paint(), avec une marge pour l'épaisseur du trait
        return QRectF(25, 40, (self.frets + 1) * 50, self.strings * 30).adjusted(-2, -2, 2, 2)

    def paint(self, painter: QPainter, option, widget=None):
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.TextAntialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        pen = QPen(QColor(NECK_COLOR))  # Définir la couleur du stylo pour les lignes
        pen.setCosmetic(True)  # Épaisseur constante indépendante du zoom
        painter.setPen(pen)
        for fret in range(self.frets + 1):
            for string in range(self.strings):
                x = fret * 50
                y = string * 30
                painter.drawRect(x + 25, y + 40, 50, 30)

class GuitarNeck:
    def __init__(self, scene, x_offset, y_offset, num_strings, num_frets, show_all_colors=True):
        self.frets = num_frets
        self.strings = num_strings
        self.string_tunings = get_string_tunings(num_strings)
        self.scene = scene
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.show_all_colors = show_all_colors
        self.create_neck()
        self.create_fret_labels()

    def create_neck(self):
        self.neck_item = NeckItem(self.frets - 1, self.strings - 1)
        self.neck_item.setPos(self.x_offset, self.y_offset)
        self.scene.addItem(self.neck_item)

    def create_fret_labels(self):
        for label in FRET_LABELS:
            if label <= self.frets:
                x = label * 50 + self.x_offset
                y = self.y_offset
                fret_label_item = FretLabelItem(x, y, str(label))
                self.scene.addItem(fret_label_item)

    def create_root_label(self,label_text):
        label_x = self.x_offset - 20  # Adjust as needed
        label_y = self.y_offset - 20  # Adjust as needed
        root_label_item = ChordLabelItem(label_x, label_y, label_text)
        self.scene.addItem(root_label_item)

    def create_notes(self, notes, degrees):
        """Place sur le manche les notes données, `notes[0]` étant la fondamentale."""
        # Les positions sont comparées par hauteur, puis affichées avec le nom de la gamme
        lookup = {pitch_class(note): (note, degree) for note, degree in zip(notes, degrees)}

        for string in range(self.strings):
            open_pitch = pitch_class(self.string_tunings[string])
            for fret in range(self.frets + 1):
                match = lookup.get((open_pitch + fret) % 12)
                if match:
                    note, degree = match
                    x = fret * 50 + self.x_offset
                    y = string * 30 + self.y_offset
                    self.add_note_item(x, y, note, note == notes[0], degree)

    def add_note_item(self, x, y, note, is_first_note=False, degree_index=None):
        note_item = NoteItem(x, y, note, is_first_note, degree_index, self.show_all_colors)
        self.scene.addItem(note_item)

    def generate_chord_notes(self, root, chord_type):
        degrees = CHORD_DEGREES[chord_type]
        self.create_notes(spell_notes(root, CHORDS_INTERVALS[chord_type], degrees), degrees)
        # Create and add the chord label
        label_text = f"{root} {chord_type}"
        self.create_root_label(label_text)

def main():
    # Optimisation pour High DPI et compatibilité multiplateforme
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    
    app = QApplication(sys.argv)
    
    dark_palette = QPalette()
    dark_palette.setColor(QPalette.Window, Qt.black)  # Fond noir
    dark_palette.setColor(QPalette.WindowText, Qt.white)  # Texte blanc
    dark_palette.setColor(QPalette.Base, Qt.black)  # Fond des widgets
    dark_palette.setColor(QPalette.AlternateBase, Qt.darkGray)
    dark_palette.setColor(QPalette.ToolTipBase, Qt.white)
    dark_palette.setColor(QPalette.ToolTipText, Qt.white)
    dark_palette.setColor(QPalette.Text, Qt.white)
    dark_palette.setColor(QPalette.Button, Qt.darkGray)
    dark_palette.setColor(QPalette.ButtonText, Qt.white)
    dark_palette.setColor(QPalette.Highlight, Qt.blue)
    dark_palette.setColor(QPalette.HighlightedText, Qt.black)
    # Appliquer la palette
    app.setPalette(dark_palette)
    
    Chords_scales = {
        "C Major": [("C", "major"), ("D", "minor"), ("E", "minor"), ("F", "major"),
                    ("G", "major"), ("A", "minor"), ("B", "diminished")],
        "G Major": [("G", "major"), ("A", "minor"), ("B", "minor"), ("C", "major"),
                    ("D", "major"), ("E", "minor"), ("F#", "diminished")],
        "D Major": [("D", "major"), ("E", "minor"), ("F#", "minor"), ("G", "major"),
                    ("A", "major"), ("B", "minor"), ("C#", "diminished")],
        "A Major": [("A", "major"), ("B", "minor"), ("C#", "minor"), ("D", "major"),
                    ("E", "major"), ("F#", "minor"), ("G#", "diminished")],
        "E Major": [("E", "major"), ("F#", "minor"), ("G#", "minor"), ("A", "major"),
                    ("B", "major"), ("C#", "minor"), ("D#", "diminished")],
        "B Major": [("B", "major"), ("C#", "minor"), ("D#", "minor"), ("E", "major"),
                    ("F#", "major"), ("G#", "minor"), ("A#", "diminished")],
        "F# Major": [("F#", "major"), ("G#", "minor"), ("A#", "minor"), ("B", "major"),
                     ("C#", "major"), ("D#", "minor"), ("E#", "diminished")],
        "C# Major": [("C#", "major"), ("D#", "minor"), ("E#", "minor"), ("F#", "major"),
                     ("G#", "major"), ("A#", "minor"), ("B#", "diminished")],
        "Ab Major": [("Ab", "major"), ("Bb", "minor"), ("C", "minor"), ("Db", "major"),
                     ("Eb", "major"), ("F", "minor"), ("G", "diminished")],
        "Eb Major": [("Eb", "major"), ("F", "minor"), ("G", "minor"), ("Ab", "major"),
                     ("Bb", "major"), ("C", "minor"), ("D", "diminished")],
        "Bb Major": [("Bb", "major"), ("C", "minor"), ("D", "minor"), ("Eb", "major"),
                     ("F", "major"), ("G", "minor"), ("A", "diminished")],
        "F Major": [("F", "major"), ("G", "minor"), ("A", "minor"), ("Bb", "major"),
                    ("C", "major"), ("D", "minor"), ("E", "diminished")],
                    

        "A Minor": [("A", "minor"), ("B", "diminished"), ("C", "major"), ("D", "minor"),
                    ("E", "minor"), ("F", "major"), ("G", "major")],
        "E Minor": [("E", "minor"), ("F#", "diminished"), ("G", "major"), ("A", "minor"),
                    ("B", "minor"), ("C", "major"), ("D", "major")],
        "B Minor": [("B", "minor"), ("C#", "diminished"), ("D", "major"), ("E", "minor"),
                    ("F#", "minor"), ("G", "major"), ("A", "major")],
        "F# Minor": [("F#", "minor"), ("G#", "diminished"), ("A", "major"), ("B", "minor"),
                     ("C#", "minor"), ("D", "major"), ("E", "major")],
        "C# Minor": [("C#", "minor"), ("D#", "diminished"), ("E", "major"), ("F#", "minor"),
                     ("G#", "minor"), ("A", "major"), ("B", "major")],
        "G# Minor": [("G#", "minor"), ("A#", "diminished"), ("B", "major"), ("C#", "minor"),
                     ("D#", "minor"), ("E", "major"), ("F#", "major")],
        "D# Minor": [("D#", "minor"), ("E#", "diminished"), ("F#", "major"), ("G#", "minor"),
                     ("A#", "minor"), ("B", "major"), ("C#", "major")],
        "A# Minor": [("A#", "minor"), ("B#", "diminished"), ("C#", "major"), ("D#", "minor"),
                     ("E#", "minor"), ("F#", "major"), ("G#", "major")],
        "F Minor": [("F", "minor"), ("G", "diminished"), ("Ab", "major"), ("Bb", "minor"),
                    ("C", "minor"), ("Db", "major"), ("Eb", "major")],
        "C Minor": [("C", "minor"), ("D", "diminished"), ("Eb", "major"), ("F", "minor"),
                    ("G", "minor"), ("Ab", "major"), ("Bb", "major")],                   
        "G Minor": [("G", "minor"), ("A", "diminished"), ("Bb", "major"), ("C", "minor"),
                    ("D", "minor"), ("Eb", "major"), ("F", "major")],                    
        "D Minor": [("D", "minor"), ("E", "diminished"), ("F", "major"), ("G", "minor"),
                    ("A", "minor"), ("Bb", "major"), ("C", "major")]

}
    scene = QGraphicsScene()
    scene.setSceneRect(SCENE_ORIGIN, SCENE_ORIGIN, 6000, 3000)  # Définir la taille de la scène

    # Ajoute l'image en arrière-plan (avec vérification d'existence)
    image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guitar.png")
    if os.path.exists(image_path):
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            # Agrandir l'image par 2
            scaled_pixmap = pixmap.scaled(pixmap.width() * 2, pixmap.height() * 2, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            scene.image_item = QGraphicsPixmapItem(scaled_pixmap)
            scene.image_item.setPos(0, 0)  # Positionne l'image
            opacity_effect = QGraphicsOpacityEffect()
            opacity_effect.setOpacity(0.3)  # X% de transparence
            scene.image_item.setGraphicsEffect(opacity_effect)
            scene.addItem(scene.image_item)
    else:
        scene.image_item = None  # Pas d'image de fond
    
    font = QFont("Engraved MT", MENU_FONT_SIZE)
    font.setBold(True)

    # Créer un QComboBox et ajouter les noms des patterns
    combo_box = SpaceComboBox()
    combo_box.setMaxVisibleItems(30)
    combo_box.setFont(font)
    combo_box.setPalette(dark_palette)  
    combo_box.setFocusPolicy(Qt.StrongFocus)  # important pour recevoir la barre d’espace


    # Remplacer la vue interne par un QListView pour accéder aux barres de défilement
    list_view = QListView()
    combo_box.setView(list_view)

    # Élargir la scrollbar verticale
    scrollbar = list_view.verticalScrollBar()
    scrollbar.setFixedWidth(35)  # largeur en px

    pattern_button_style = """
        QToolButton {
            color: white;
            background-color: #404040;
            border: 2px solid #FFA500;
            border-radius: 8px;
            padding: 0px;
            text-align: center;
        }
        QToolButton:hover {
            background-color: #555555;
        }
        QToolButton:pressed {
            color: black;
            background-color: #FFA500;
        }
    """
    next_pattern_button = ChevronButton(Qt.DownArrow)
    next_pattern_button.setFixedSize(64, 48)
    next_pattern_button.setStyleSheet(pattern_button_style)
    next_pattern_button.setToolTip("Gamme suivante")
    next_pattern_button.setAccessibleName("Gamme suivante")
    previous_pattern_button = ChevronButton(Qt.UpArrow)
    previous_pattern_button.setFixedSize(64, 48)
    previous_pattern_button.setStyleSheet(pattern_button_style)
    previous_pattern_button.setToolTip("Gamme précédente")
    previous_pattern_button.setAccessibleName("Gamme précédente")
    next_pattern_button.clicked.connect(lambda: combo_box.step_selection(1))
    previous_pattern_button.clicked.connect(lambda: combo_box.step_selection(-1))
    
    # Élargir la liste déroulante
    list_view.setMinimumWidth(450)  # largeur de la fenêtre déroulante en px
    
    #ajout des éléments
    for mode_name in SCALE_TYPES.keys():
        family = MODE_FAMILIES.get(mode_name)
        # La donnée associée garde le nom de la gamme, sans la famille affichée
        combo_box.addItem(f"{mode_name} ({family})" if family else mode_name, mode_name)
        
    for chords_name in CHORDS_INTERVALS.keys():
        combo_box.addItem(f"All Chords -{chords_name}")
    
    scale_names = list(Chords_scales.keys())
    for scale in scale_names:
        combo_box.addItem(f"Chords in Scale ({scale})")

    string_combo_box = create_styled_combo_box(font, dark_palette, [(i, i) for i in range(4, 11)], "7")
    columns_combo_box = create_styled_combo_box(font, dark_palette, [(i, i) for i in range(2, 7)], "3")
    frets_combo_box = create_styled_combo_box(font, dark_palette, [(i, i) for i in range(12, 25)], "12")
    frets_combo_box.setMaxVisibleItems(15)

    # Checkbox pour activer/désactiver toutes les couleurs
    color_checkbox = QCheckBox("All Degrees Colors")
    color_checkbox.setChecked(False)
    color_checkbox.setFont(font)
    checkbox_palette = QPalette()
    checkbox_palette.setColor(QPalette.WindowText, QColor(TITLE_COLOR))
    color_checkbox.setPalette(checkbox_palette)

    # Barres d'outils fixes : elles ne suivent ni le zoom ni le défilement des manches
    window = QMainWindow()
    window.setWindowTitle("Visual Practice")
    window.setContextMenuPolicy(Qt.NoContextMenu)  # empêche de masquer les barres
    # Espace extensible qui pousse la version contre le bord droit
    spacer = QWidget()
    spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    add_toolbar(window, "Settings", [
        create_toolbar_label("Visual Practice : ", font), combo_box,
        next_pattern_button, previous_pattern_button,
        create_toolbar_label("Strings : ", font), string_combo_box,
        create_toolbar_label("Columns : ", font), columns_combo_box,
        create_toolbar_label("Frets : ", font), frets_combo_box,
        spacer,
        create_toolbar_label(f"V{VERSION} ", font),
    ])

    window.addToolBarBreak()
    add_toolbar(window, "Colors", [
        color_checkbox,
        create_toolbar_label("Degrees Legend:", font),
        *create_degree_legend(app.devicePixelRatio()),
    ])

    def clear_scene():
        # More efficient: filter and remove in one pass
        for item in [i for i in scene.items() if isinstance(i, (NeckItem, NoteItem, NoteTextItem, FretLabelItem, ChordLabelItem))]:
            scene.removeItem(item)

    def update_scene():
        num_strings = string_combo_box.currentData()
        num_columns = columns_combo_box.currentData()
        num_frets = frets_combo_box.currentData()
        show_all_colors = color_checkbox.isChecked()
        
        # Cache frequently used multipliers
        x_multiplier = 62.5 * num_frets
        y_multiplier = 42 * num_strings
        
        clear_scene()
        # Élargir la scène si les manches dépassent sa largeur par défaut
        scene.setSceneRect(SCENE_ORIGIN, SCENE_ORIGIN, max(6000, num_columns * x_multiplier + 200), 3000)
        # Nom de la gamme pour les gammes et modes, texte affiché pour les autres entrées
        selected_pattern_name = combo_box.currentData() or combo_box.currentText()
    
        # Vérifier si on a sélectionné une gamme diatonique
        if "Chords in Scale" in selected_pattern_name:
            key = selected_pattern_name.split("(")[-1].strip(")")
            if key in Chords_scales:
                scale = Chords_scales[key]
                for i, (root, chord_type) in enumerate(scale):
                    x_offset = (i % num_columns) * x_multiplier
                    y_offset = (i // num_columns) * y_multiplier
                    guitar_neck = GuitarNeck(scene, x_offset, y_offset, num_strings, num_frets, show_all_colors=show_all_colors)
                    guitar_neck.generate_chord_notes(root, chord_type)

                for i in range(7, 12):  # keep blank guitar neck
                    x_offset = (i % num_columns) * x_multiplier
                    y_offset = (i // num_columns) * y_multiplier
                    guitar_neck = GuitarNeck(scene, x_offset, y_offset, num_strings, num_frets, show_all_colors=show_all_colors)
        #---------------------------------------------------------------------------------------
        elif "All Chords -" in selected_pattern_name:
            pattern = selected_pattern_name.split("-")[-1]
            cycle = cycle_of_fifths_minor if "minor" in pattern else cycle_of_fifths_major
            for i, tonality in enumerate(cycle):
                x_offset = (i % num_columns) * x_multiplier
                y_offset = (i // num_columns) * y_multiplier
                guitar_neck = GuitarNeck(scene, x_offset, y_offset, num_strings, num_frets, show_all_colors=show_all_colors)
                root = simplest_root(tonality.split()[0], CHORDS_INTERVALS[pattern], CHORD_DEGREES[pattern])
                guitar_neck.generate_chord_notes(root, pattern)
        #---------------------------------------------------------------------------------------
        else:
            scales = generate_scales_in_cycle(selected_pattern_name)
            degrees = get_scale_degrees(selected_pattern_name)
            for i, scale in enumerate(scales):
                x_offset = (i % num_columns) * x_multiplier
                y_offset = (i // num_columns) * y_multiplier
                guitar_neck = GuitarNeck(scene, x_offset, y_offset, num_strings, num_frets, show_all_colors=show_all_colors)
                guitar_neck.create_root_label(f"{scale[0]} {combo_box.currentText()}")
                guitar_neck.create_notes(scale, degrees)
        combo_box.setFocus()

    # Reprendre les réglages de la dernière session
    settings = QSettings("VisualPractice", "VisualPractice")
    saved_combo_boxes = {
        "pattern": combo_box,
        "strings": string_combo_box,
        "columns": columns_combo_box,
        "frets": frets_combo_box,
    }
    restore_settings(settings, saved_combo_boxes, color_checkbox)

    # Connecter le signal currentIndexChanged du QComboBox à la méthode update_scene
    combo_box.currentIndexChanged.connect(update_scene)
    string_combo_box.currentTextChanged.connect(update_scene)
    columns_combo_box.currentTextChanged.connect(update_scene)
    frets_combo_box.currentTextChanged.connect(update_scene)
    color_checkbox.stateChanged.connect(update_scene)
    view = ZoomableGraphicsView(scene)
    window.setCentralWidget(view)
    view.set_zoom(settings.value("zoom", DEFAULT_ZOOM, type=float))
    QShortcut(QKeySequence("Ctrl+0"), window, lambda: view.set_zoom(DEFAULT_ZOOM))
    # Initialiser la scène avec le pattern sélectionné
    update_scene()
    window.showMaximized()

    def on_quit():
        save_settings(settings, saved_combo_boxes, color_checkbox)
        settings.setValue("zoom", view.zoom())

    app.aboutToQuit.connect(on_quit)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()