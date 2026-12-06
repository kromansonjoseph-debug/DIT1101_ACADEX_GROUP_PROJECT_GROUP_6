from __future__ import annotations

import sys
import traceback
from PyQt6.QtWidgets import QApplication, QMessageBox
from portal_window import PortalWindow

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #07130e;
    color: #ecfdf5;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
}
QFrame#PanelCard {
    background-color: #0d1f17;
    border: 1px solid #1e4635;
    border-radius: 14px;
}
QFrame#KpiCard {
    background-color: #0f261c;
    border: 1px solid #22543d;
    border-radius: 12px;
    padding: 8px;
}
QFrame#ChartCard {
    background-color: #0b1c15;
    border: 1px solid #1d4433;
    border-radius: 14px;
}
QLabel#PageTitle {
    font-size: 15pt;
    font-weight: bold;
    color: #6ee7b7;
}
QLabel#SectionTitle {
    font-size: 11.5pt;
    font-weight: bold;
    color: #a7f3d0;
}
QLabel#MutedText {
    color: #9ca3af;
    font-size: 9.5pt;
}
QLabel#KpiValue {
    font-size: 18pt;
    font-weight: bold;
    color: #34d399;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #081711;
    border: 1px solid #255842;
    border-radius: 8px;
    padding: 7px 10px;
    color: #ecfdf5;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
    border: 1px solid #10b981;
}
QPushButton {
    background-color: #059669;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #10b981;
}
QPushButton:pressed {
    background-color: #047857;
}
QPushButton#SecondaryBtn {
    background-color: #133125;
    color: #a7f3d0;
    border: 1px solid #255842;
}
QPushButton#SecondaryBtn:hover {
    background-color: #1b4332;
}
QPushButton#NavCardTeal {
    background-color: #0d3b3e;
    border: 1px solid #14b8a6;
    border-radius: 12px;
    color: #ccfbf1;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardTeal:hover { background-color: #115e59; }
QPushButton#NavCardEmerald {
    background-color: #0c3b27;
    border: 1px solid #10b981;
    border-radius: 12px;
    color: #d1fae5;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardEmerald:hover { background-color: #065f46; }
QPushButton#NavCardBlue {
    background-color: #132c4a;
    border: 1px solid #38bdf8;
    border-radius: 12px;
    color: #e0f2fe;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardBlue:hover { background-color: #1e40af; }
QPushButton#NavCardAmber {
    background-color: #3b280c;
    border: 1px solid #f59e0b;
    border-radius: 12px;
    color: #fef3c7;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardAmber:hover { background-color: #78350f; }
QPushButton#NavCardViolet {
    background-color: #291a47;
    border: 1px solid #a78bfa;
    border-radius: 12px;
    color: #ede9fe;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardViolet:hover { background-color: #4c1d95; }
QPushButton#NavCardRose {
    background-color: #3f1523;
    border: 1px solid #fb7185;
    border-radius: 12px;
    color: #ffe4e6;
    font-size: 10.5pt;
    padding: 12px;
}
QPushButton#NavCardRose:hover { background-color: #881337; }
QTableWidget {
    background-color: #091912;
    alternate-background-color: #0e241b;
    gridline-color: #1c3f30;
    border: 1px solid #1e4635;
    border-radius: 10px;
}
QHeaderView::section {
    background-color: #113023;
    color: #6ee7b7;
    font-weight: bold;
    padding: 6px;
    border: none;
}
QScrollArea {
    border: none;
    background: transparent;
}
"""


def _excepthook(exc_type, exc_value, exc_tb):
    err_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print(err_msg, file=sys.stderr)
    try:
        QMessageBox.critical(None, "Application Notice", f"{exc_value}")
    except Exception:
        pass


def main() -> None:
    sys.excepthook = _excepthook
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = PortalWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()