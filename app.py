import sys

import fitz
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QWidget


class PdfCropper(QWidget):
    def __init__(self, pdf_path):
        super().__init__()
        self.doc = fitz.open(pdf_path)
        self.page = self.doc[0]

        self.zoom = 0.6
        mat = fitz.Matrix(self.zoom, self.zoom)
        pix = self.page.get_pixmap(matrix=mat)

        img = QImage.fromData(pix.tobytes("ppm"))
        self.image = QPixmap.fromImage(img)

        self.setFixedSize(self.image.size())

        self.start = None
        self.rectangles = []

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.image)

        pen = QPen(Qt.red, 2)
        painter.setPen(pen)

        for rect in self.rectangles:
            painter.drawRect(rect)

        if self.start and self.current:
            painter.drawRect(QRect(self.start, self.current))

    def mousePressEvent(self, event):
        self.start = event.pos()
        self.current = event.pos()

    def mouseMoveEvent(self, event):
        self.current = event.pos()
        self.update()

    def mouseReleaseEvent(self, event):
        rect = QRect(self.start, event.pos()).normalized()
        self.rectangles.append(rect)
        self.start = None
        self.current = None
        self.update()

    def export(self):
        out = fitz.open()

        for rect in self.rectangles:
            pdf_rect = fitz.Rect(
                rect.left() / self.zoom,
                rect.top() / self.zoom,
                rect.right() / self.zoom,
                rect.bottom() / self.zoom,
            )

            new_page = out.new_page(width=pdf_rect.width, height=pdf_rect.height)
            new_page.show_pdf_page(new_page.rect, self.doc, 0, clip=pdf_rect)

        out.save("output.pdf")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = PdfCropper("input.pdf")
    w.show()

    app.aboutToQuit.connect(w.export)
    sys.exit(app.exec())
