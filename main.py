import sys
import cv2
import numpy as np
from PIL import Image
from PySide2.QtCore import Qt
from PySide2.QtGui import QPixmap, QImage
from PySide2.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QFileDialog,
    QVBoxLayout, QHBoxLayout, QMessageBox, QComboBox, QSpinBox, QGroupBox,
    QFormLayout
)

APP_NAME = "Hriday ID Card Studio"

def order_points(pts):
    pts = np.array(pts, dtype="float32")
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).reshape(-1)
    return np.array([
        pts[np.argmin(s)], pts[np.argmin(d)],
        pts[np.argmax(s)], pts[np.argmax(d)]
    ], dtype="float32")

def four_point_transform(image, pts):
    rect = order_points(pts)
    tl, tr, br, bl = rect
    width_a = np.linalg.norm(br - bl)
    width_b = np.linalg.norm(tr - tl)
    height_a = np.linalg.norm(tr - br)
    height_b = np.linalg.norm(tl - bl)
    max_w = max(1, int(max(width_a, width_b)))
    max_h = max(1, int(max(height_a, height_b)))
    dst = np.array([[0, 0], [max_w-1, 0], [max_w-1, max_h-1], [0, max_h-1]], dtype="float32")
    matrix = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, matrix, (max_w, max_h))

def detect_card(image):
    h, w = image.shape[:2]
    scale = min(1.0, 1200.0 / float(max(h, w)))
    small = cv2.resize(image, (int(w*scale), int(h*scale))) if scale < 1.0 else image.copy()
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    edges = cv2.dilate(edges, None, iterations=1)
    found = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = found[0] if len(found) == 2 else found[1]
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:30]
    for contour in contours:
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        if len(approx) == 4 and cv2.contourArea(approx) > (small.shape[0] * small.shape[1] * 0.04):
            return approx.reshape(4, 2).astype("float32") / scale
    return None

class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1050, 720)
        self.original = None
        self.current = None

        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        left = QVBoxLayout()

        title = QLabel("Hriday ID Card Studio")
        title.setStyleSheet("font-size:24px;font-weight:700;color:#6d5dfc;padding:8px")
        subtitle = QLabel("Offline card & document scanner")
        subtitle.setStyleSheet("color:#64748b;padding-left:10px")
        left.addWidget(title)
        left.addWidget(subtitle)

        self.preview = QLabel("Open a card or document photo to begin")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(620, 480)
        self.preview.setStyleSheet("background:#111827;color:#cbd5e1;border:1px solid #334155;border-radius:12px;padding:12px")
        left.addWidget(self.preview, 1)
        hint = QLabel("Best results: show all four edges and use a contrasting flat background.")
        hint.setWordWrap(True)
        hint.setStyleSheet("color:#64748b;padding:6px")
        left.addWidget(hint)
        layout.addLayout(left, 1)

        panel = QVBoxLayout()
        panel.setSpacing(9)

        scanner = QGroupBox("Scanner")
        sv = QVBoxLayout(scanner)
        self.open_btn = QPushButton("Open Image")
        self.auto_btn = QPushButton("Auto Detect & Straighten")
        self.rotate_btn = QPushButton("Rotate 90 degrees")
        self.enhance_btn = QPushButton("Enhance Readability")
        self.reset_btn = QPushButton("Reset Original")
        for button in (self.open_btn, self.auto_btn, self.rotate_btn, self.enhance_btn, self.reset_btn):
            button.setMinimumHeight(38)
            sv.addWidget(button)
        panel.addWidget(scanner)

        settings = QGroupBox("Resize")
        form = QFormLayout(settings)
        self.width_box = QSpinBox()
        self.width_box.setRange(100, 6000)
        self.width_box.setValue(1011)
        self.height_box = QSpinBox()
        self.height_box.setRange(100, 6000)
        self.height_box.setValue(638)
        self.ratio = QComboBox()
        self.ratio.addItems(["Keep current ratio", "ID-1 card ratio", "Custom dimensions"])
        form.addRow("Preset", self.ratio)
        form.addRow("Width (px)", self.width_box)
        form.addRow("Height (px)", self.height_box)
        self.resize_btn = QPushButton("Apply Resize")
        form.addRow(self.resize_btn)
        panel.addWidget(settings)

        export = QGroupBox("Export")
        ev = QVBoxLayout(export)
        self.jpg_btn = QPushButton("Save as JPG")
        self.png_btn = QPushButton("Save as PNG")
        self.pdf_btn = QPushButton("Save as PDF")
        for button in (self.jpg_btn, self.png_btn, self.pdf_btn):
            button.setMinimumHeight(36)
            ev.addWidget(button)
        panel.addWidget(export)
        panel.addStretch(1)
        layout.addLayout(panel)

        self.open_btn.clicked.connect(self.open_image)
        self.auto_btn.clicked.connect(self.auto_correct)
        self.rotate_btn.clicked.connect(self.rotate)
        self.enhance_btn.clicked.connect(self.enhance)
        self.reset_btn.clicked.connect(self.reset)
        self.resize_btn.clicked.connect(self.apply_resize)
        self.jpg_btn.clicked.connect(lambda: self.save_image("jpg"))
        self.png_btn.clicked.connect(lambda: self.save_image("png"))
        self.pdf_btn.clicked.connect(self.save_pdf)

        self.setStyleSheet("""
            QMainWindow, QWidget { background:#f8fafc; color:#0f172a; font-size:13px; }
            QGroupBox { border:1px solid #cbd5e1; border-radius:10px; margin-top:10px; padding:10px; font-weight:600; }
            QGroupBox::title { subcontrol-origin:margin; left:10px; padding:0 5px; }
            QPushButton { background:#635bdb; color:white; border:0; border-radius:8px; padding:9px; font-weight:600; }
            QPushButton:hover { background:#5148c8; }
            QSpinBox, QComboBox { background:white; border:1px solid #cbd5e1; border-radius:6px; padding:6px; }
        """)

    def show_image(self):
        if self.current is None:
            return
        rgb = cv2.cvtColor(self.current, cv2.COLOR_BGR2RGB)
        h, w, channels = rgb.shape
        qimg = QImage(rgb.data, w, h, channels * w, QImage.Format_RGB888).copy()
        pix = QPixmap.fromImage(qimg).scaled(self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.preview.setPixmap(pix)

    def resizeEvent(self, event):
        QMainWindow.resizeEvent(self, event)
        self.show_image()

    def open_image(self):
        path, unused = QFileDialog.getOpenFileName(self, "Open image", "", "Images (*.png *.jpg *.jpeg *.bmp *.tif *.tiff)")
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            QMessageBox.warning(self, APP_NAME, "Could not read this image.")
            return
        self.original = img.copy()
        self.current = img.copy()
        self.show_image()

    def require_image(self):
        if self.current is None:
            QMessageBox.information(self, APP_NAME, "Please open an image first.")
            return False
        return True

    def auto_correct(self):
        if not self.require_image():
            return
        corners = detect_card(self.current)
        if corners is None:
            QMessageBox.information(self, APP_NAME, "Could not find a clear four-edge boundary. Try a brighter photo with all edges visible.")
            return
        self.current = four_point_transform(self.current, corners)
        self.show_image()

    def rotate(self):
        if not self.require_image():
            return
        self.current = cv2.rotate(self.current, cv2.ROTATE_90_CLOCKWISE)
        self.show_image()

    def enhance(self):
        if not self.require_image():
            return
        lab = cv2.cvtColor(self.current, cv2.COLOR_BGR2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.current = cv2.cvtColor(cv2.merge((clahe.apply(l_channel), a_channel, b_channel)), cv2.COLOR_LAB2BGR)
        self.show_image()

    def reset(self):
        if self.original is not None:
            self.current = self.original.copy()
            self.show_image()

    def apply_resize(self):
        if not self.require_image():
            return
        preset = self.ratio.currentIndex()
        h, w = self.current.shape[:2]
        if preset == 1:
            target_w, target_h = 1011, 638
        elif preset == 0:
            target_w = self.width_box.value()
            target_h = max(1, int(h * target_w / float(w)))
        else:
            target_w, target_h = self.width_box.value(), self.height_box.value()
        self.current = cv2.resize(self.current, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
        self.show_image()

    def save_image(self, fmt):
        if not self.require_image():
            return
        path, unused = QFileDialog.getSaveFileName(self, "Save image", "scanned_card." + fmt, fmt.upper() + " (*." + fmt + ")")
        if not path:
            return
        params = [cv2.IMWRITE_JPEG_QUALITY, 95] if fmt == "jpg" else []
        if cv2.imwrite(path, self.current, params):
            QMessageBox.information(self, APP_NAME, "Image saved successfully.")
        else:
            QMessageBox.warning(self, APP_NAME, "Could not save the image.")

    def save_pdf(self):
        if not self.require_image():
            return
        path, unused = QFileDialog.getSaveFileName(self, "Save PDF", "scanned_card.pdf", "PDF (*.pdf)")
        if not path:
            return
        rgb = cv2.cvtColor(self.current, cv2.COLOR_BGR2RGB)
        try:
            Image.fromarray(rgb).save(path, "PDF", resolution=150.0)
            QMessageBox.information(self, APP_NAME, "PDF saved successfully.")
        except Exception as error:
            QMessageBox.warning(self, APP_NAME, "PDF export failed: " + str(error))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())