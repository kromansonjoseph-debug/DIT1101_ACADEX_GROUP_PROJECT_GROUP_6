from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QWidget


class ModulePassCirclesWidget(QWidget):
    """Colorful radial rings showing every module offered and its pass rate (%)."""

    PALETTE = [
        QColor("#10b981"),  # Emerald
        QColor("#06b6d4"),  # Cyan
        QColor("#8b5cf6"),  # Violet
        QColor("#f59e0b"),  # Amber
        QColor("#ec4899"),  # Pink
        QColor("#3b82f6"),  # Blue
        QColor("#84cc16"),  # Lime
        QColor("#f97316"),  # Orange
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.modules: list[tuple[str, float, int]] = []
        self.setMinimumSize(360, 230)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, module_stats: list[tuple[str, float, int]]) -> None:
        self.modules = list(module_stats)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        painter.setPen(QColor("#6ee7b7"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(14, 24, "Offered Modules & Pass Rate Circles")

        if not self.modules:
            painter.setPen(QColor("#9ca3af"))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(
                QRectF(14, 40, max(10, w - 28), max(10, h - 52)),
                Qt.AlignmentFlag.AlignCenter,
                "No module grades recorded yet — save grades to view module pass rings.",
            )
            painter.end()
            return

        shown = self.modules[:8]
        cols = min(4, len(shown))
        rows = (len(shown) + cols - 1) // cols

        top_pad = 36.0
        usable_w = max(80.0, w - 24.0)
        usable_h = max(80.0, h - top_pad - 10.0)
        cell_w = usable_w / cols
        cell_h = usable_h / rows

        ring_d = min(cell_w - 22.0, cell_h - 42.0, 82.0)
        ring_d = max(ring_d, 38.0)
        stroke = max(6.5, ring_d * 0.14)

        for idx, (mod_name, pass_pct, count) in enumerate(shown):
            r = idx // cols
            c = idx % cols
            cx = 12.0 + cell_w * (c + 0.5)
            cy = top_pad + cell_h * r + (ring_d / 2.0) + 4.0
            rect = QRectF(cx - ring_d / 2.0, cy - ring_d / 2.0, ring_d, ring_d)

            painter.setPen(QPen(QColor("#153528"), stroke))
            painter.drawEllipse(rect)

            clamped = max(0.0, min(100.0, float(pass_pct)))
            span = int(round((clamped / 100.0) * 360 * 16))
            ring_color = self.PALETTE[idx % len(self.PALETTE)]
            painter.setPen(QPen(ring_color, stroke, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawArc(rect, 90 * 16, -span)

            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{clamped:.0f}%")

            short_name = mod_name if len(mod_name) <= 14 else mod_name[:13] + "…"
            painter.setPen(QColor("#d1fae5"))
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.drawText(
                QRectF(cx - cell_w / 2.0, cy + ring_d / 2.0 + 4.0, cell_w, 16.0),
                Qt.AlignmentFlag.AlignHCenter,
                short_name,
            )
            painter.setPen(QColor("#9ca3af"))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(
                QRectF(cx - cell_w / 2.0, cy + ring_d / 2.0 + 18.0, cell_w, 14.0),
                Qt.AlignmentFlag.AlignHCenter,
                f"{count} student(s)",
            )

        painter.end()


class DonutChartWidget(QWidget):
    """Circular Pass vs. Weak/Resit ring with vibrant dual-tone arcs."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.passed = 0
        self.resits = 0
        self.setMinimumSize(220, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, passed: int, resits: int) -> None:
        self.passed = max(0, int(passed))
        self.resits = max(0, int(resits))
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        painter.setPen(QColor("#6ee7b7"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(14, 24, "Overall Pass vs. Resit")

        total = self.passed + self.resits
        diameter = min(w - 40, h - 76, 134)
        diameter = max(diameter, 68)
        cx = w / 2.0
        cy = 36.0 + diameter / 2.0
        rect = QRectF(cx - diameter / 2.0, cy - diameter / 2.0, diameter, diameter)
        stroke = max(13.0, diameter * 0.16)

        painter.setPen(QPen(QColor("#153528"), stroke))
        painter.drawEllipse(rect)

        if total > 0:
            pass_span = int(round((self.passed / total) * 360 * 16))
            resit_span = int(round((self.resits / total) * 360 * 16))

            if pass_span > 0:
                painter.setPen(QPen(QColor("#10b981"), stroke, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
                painter.drawArc(rect, 90 * 16, -pass_span)

            if resit_span > 0:
                painter.setPen(QPen(QColor("#fb7185"), stroke, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
                painter.drawArc(rect, 90 * 16 - pass_span, -resit_span)

            pct = int(round((self.passed / total) * 100))
            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{pct}%\nPass")
        else:
            painter.setPen(QColor("#9ca3af"))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "No Data")

        ly = int(cy + diameter / 2.0 + 22)
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QColor("#34d399"))
        painter.drawText(16, ly, f"● Passed: {self.passed}")
        painter.setPen(QColor("#fb7185"))
        painter.drawText(max(115, w // 2), ly, f"● Resit: {self.resits}")
        painter.end()


class RegisteredStudentsBarWidget(QWidget):
    """Colorful vertical bar chart showing registered students by department/cohort."""

    BAR_COLORS = [
        ("#06b6d4", "#0284c7"),
        ("#10b981", "#059669"),
        ("#8b5cf6", "#6d28d9"),
        ("#f59e0b", "#d97706"),
        ("#ec4899", "#be185d"),
        ("#3b82f6", "#1d4ed8"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items: list[tuple[str, int]] = []
        self.setMinimumSize(260, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, items: list[tuple[str, int]]) -> None:
        self.items = list(items)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        painter.setPen(QColor("#6ee7b7"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(14, 24, "Registered Students (Bars)")

        if not self.items:
            painter.setPen(QColor("#9ca3af"))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(QRectF(14, 40, max(10, w - 28), max(10, h - 52)), Qt.AlignmentFlag.AlignCenter, "No registered students yet.")
            painter.end()
            return

        shown = self.items[:7]
        max_val = max([1] + [int(v) for _, v in shown])
        top_y = 42.0
        bot_y = h - 30.0
        chart_h = max(36.0, bot_y - top_y)
        col_w = (w - 28.0) / len(shown)

        for idx, (label, count) in enumerate(shown):
            val = int(count)
            bar_h = (val / max_val) * (chart_h - 14.0)
            bw = max(16.0, min(42.0, col_w * 0.56))
            x = 14.0 + idx * col_w + (col_w - bw) / 2.0
            y = bot_y - bar_h

            c_top, c_bot = self.BAR_COLORS[idx % len(self.BAR_COLORS)]
            grad = QLinearGradient(x, y, x, bot_y)
            grad.setColorAt(0.0, QColor(c_top))
            grad.setColorAt(1.0, QColor(c_bot))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(grad)
            painter.drawRoundedRect(QRectF(x, y, bw, bar_h), 5, 5)

            painter.setPen(QColor("#ffffff"))
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(QRectF(14.0 + idx * col_w, y - 17.0, col_w, 15.0), Qt.AlignmentFlag.AlignHCenter, str(val))

            short_lbl = label if len(label) <= 10 else label[:9] + "…"
            painter.setPen(QColor("#a7f3d0"))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(QRectF(14.0 + idx * col_w, bot_y + 5.0, col_w, 18.0), Qt.AlignmentFlag.AlignHCenter, short_lbl)

        painter.end()


class BarChartWidget(QWidget):
    """Multicolor Grade Distribution bars (A+ down to F)."""

    GRADE_COLORS = {
        "A+": "#10b981",
        "A": "#22c55e",
        "B+": "#06b6d4",
        "B": "#38bdf8",
        "C+": "#8b5cf6",
        "C": "#f59e0b",
        "D": "#f97316",
        "F": "#ef4444",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.counts: dict[str, int] = {k: 0 for k in self.GRADE_COLORS}
        self.setMinimumSize(260, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, grade_counts: dict[str, int]) -> None:
        self.counts = {k: int(grade_counts.get(k, 0)) for k in self.GRADE_COLORS}
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        painter.setPen(QColor("#6ee7b7"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(14, 24, "Student Grades Breakdown")

        keys = list(self.GRADE_COLORS.keys())
        max_val = max([1] + [int(v) for v in self.counts.values()])
        top_y = 42.0
        bot_y = h - 30.0
        chart_h = max(36.0, bot_y - top_y)
        col_w = (w - 28.0) / len(keys)

        for idx, k in enumerate(keys):
            val = int(self.counts.get(k, 0))
            bar_h = (val / max_val) * (chart_h - 14.0)
            bw = max(14.0, col_w * 0.58)
            x = 14.0 + idx * col_w + (col_w - bw) / 2.0
            y = bot_y - bar_h

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(self.GRADE_COLORS[k]))
            painter.drawRoundedRect(QRectF(x, y, bw, bar_h), 4, 4)

            painter.setPen(QColor("#d1fae5"))
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.drawText(QRectF(14.0 + idx * col_w, bot_y + 5.0, col_w, 18.0), Qt.AlignmentFlag.AlignHCenter, k)
            if val > 0:
                painter.setPen(QColor("#ffffff"))
                painter.drawText(QRectF(14.0 + idx * col_w, y - 16.0, col_w, 14.0), Qt.AlignmentFlag.AlignHCenter, str(val))

        painter.end()