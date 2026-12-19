import sys
from PySide6.QtCore import QUrl, QMarginsF
from PySide6.QtGui import QPageLayout, QPageSize
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage
app = QApplication(sys.argv)
src, out = sys.argv[1], sys.argv[2]
p = QWebEnginePage()
def loaded(ok):
    p.printToPdf(out, QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(0, 0, 0, 0)))
p.loadFinished.connect(loaded)
p.pdfPrintingFinished.connect(lambda path, ok: (print("pdf", ok), app.quit()))
p.load(QUrl.fromLocalFile(src))
app.exec()
