import math
import random
import sys
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QColor, QPainter, QPen, QRadialGradient, QFont
from PySide6.QtWidgets import QApplication, QWidget

class CrimsonEye(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CRIMSON EYE")
        self.resize(960, 720)
        self.setMinimumSize(640, 520)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.target = QPointF(0, 0)
        self.look = QPointF(0, 0)
        self.phase = 0.0
        self.blink = 0.0
        self.blinking = False
        self.paused = False
        self.glitch = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    def mouseMoveEvent(self, event):
        c = self.rect().center()
        dx = (event.position().x() - c.x()) / max(1, self.width() * .5)
        dy = (event.position().y() - c.y()) / max(1, self.height() * .5)
        self.target = QPointF(max(-1, min(1, dx)), max(-1, min(1, dy)))
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space:
            self.paused = not self.paused
        elif event.key() == Qt.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
        elif event.key() == Qt.Key_Escape:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.close()
        super().keyPressEvent(event)

    def tick(self):
        if not self.paused:
            self.phase += .025
            self.look += (self.target - self.look) * .075
            if not self.blinking and random.random() < .003:
                self.blinking = True
                self.blink = 0.0
            if self.blinking:
                self.blink += .12
                if self.blink >= math.pi:
                    self.blinking = False
                    self.blink = 0.0
            self.glitch = max(0.0, self.glitch - .04)
            if random.random() < .003:
                self.glitch = random.uniform(.2, .8)
        self.update()

    def glow(self, p, x, y, radius, color, alpha=1.0):
        g = QRadialGradient(QPointF(x, y), radius)
        c = QColor(color); c.setAlphaF(max(0, min(1, alpha)))
        g.setColorAt(0, c)
        c2 = QColor(color); c2.setAlpha(0)
        g.setColorAt(1, c2)
        p.setPen(Qt.NoPen); p.setBrush(g)
        p.drawEllipse(QPointF(x, y), radius, radius)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        scale = min(w, h) * .39
        p.fillRect(self.rect(), QColor("#050609"))

        # Subtle technical grid
        p.setPen(QPen(QColor(110, 20, 28, 22), 1))
        step = 32
        for x in range(0, w, step): p.drawLine(x, 0, x, h)
        for y in range(0, h, step): p.drawLine(0, y, w, y)

        p.setPen(QPen(QColor(110, 20, 28, 45), 1))
        p.drawEllipse(QPointF(cx, cy), scale * 1.28, scale * 1.28)
        self.glow(p, cx, cy, scale * 1.2, "#7b0715", .22)

        # Outer segmented instrument rings
        for radius, width, alpha, count, offset in [
            (1.17, 2.0, 95, 96, 0.0), (1.10, 1.0, 115, 72, .03),
            (.98, 2.0, 130, 48, .0), (.88, 1.0, 90, 64, .02)
        ]:
            for i in range(count):
                a = 2 * math.pi * i / count + self.phase * offset
                span = 2 * math.pi / count * (.55 if count > 70 else .72)
                color = QColor(190, 24, 42, alpha if i % 4 else min(220, alpha + 65))
                p.setPen(QPen(color, width, Qt.SolidLine, Qt.RoundCap))
                r = scale * radius
                p.drawArc(QPointF(cx-r, cy-r).x(), QPointF(cx-r, cy-r).y(),
                          2*r, 2*r, int(math.degrees(a)*16), int(math.degrees(span)*16))

        # Iris body and radial filaments
        ix = cx + self.look.x() * scale * .10
        iy = cy + self.look.y() * scale * .10
        iris_r = scale * .73
        self.glow(p, ix, iy, iris_r * 1.25, "#c20b26", .22)
        p.setBrush(QColor("#10070b"))
        p.setPen(QPen(QColor("#9e1427"), 2))
        p.drawEllipse(QPointF(ix, iy), iris_r, iris_r)
        for i in range(180):
            a = 2 * math.pi * i / 180 + self.phase * .10
            inner = iris_r * random.Random(i).uniform(.55, .67)
            outer = iris_r * random.Random(i + 900).uniform(.88, .98)
            col = QColor(225, 35, 55, 85 if i % 3 else 155)
            p.setPen(QPen(col, 1 if i % 5 else 1.7))
            p.drawLine(QPointF(ix + math.cos(a)*inner, iy + math.sin(a)*inner),
                       QPointF(ix + math.cos(a)*outer, iy + math.sin(a)*outer))

        # Pupil follows the cursor with restrained movement
        px = ix + self.look.x() * scale * .15
        py = iy + self.look.y() * scale * .15
        pupil_r = scale * .34
        self.glow(p, px, py, pupil_r * 1.55, "#ff1638", .38)
        p.setBrush(QColor("#020204"))
        p.setPen(QPen(QColor("#e51b36"), 3))
        p.drawEllipse(QPointF(px, py), pupil_r, pupil_r)
        p.setPen(QPen(QColor(255, 54, 72, 170), 1))
        p.drawEllipse(QPointF(px, py), pupil_r * .82, pupil_r * .82)
        self.glow(p, px - pupil_r*.23, py - pupil_r*.28, pupil_r*.27, "#ff5366", .25)

        # Mechanical eyelid / blink
        if self.blinking:
            amount = abs(math.sin(self.blink))
            cover = (1.0 - amount) * scale * 1.35
            p.setPen(Qt.NoPen); p.setBrush(QColor("#050609"))
            p.drawRect(0, 0, w, int(cy - scale*.12 + cover))
            p.drawRect(0, int(cy + scale*.12 - cover), w, h)

        # HUD labels
        p.setPen(QColor(190, 35, 53, 180))
        p.setFont(QFont("Consolas", 9))
        p.drawText(28, 34, "C R I M S O N   E Y E   //   OPTICAL INTERFACE")
        p.drawText(28, h - 26, "TRACKING: ACTIVE" if not self.paused else "SYSTEM: PAUSED")
        p.drawText(w - 180, h - 26, "SPACE  PAUSE   F11  FULLSCREEN")

        if self.glitch > .15:
            p.setPen(QPen(QColor(255, 30, 55, int(90*self.glitch)), 1))
            for _ in range(5):
                yy = random.randint(0, h)
                p.drawLine(0, yy, w, yy)

        p.end()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CrimsonEye()
    window.show()
    sys.exit(app.exec())
