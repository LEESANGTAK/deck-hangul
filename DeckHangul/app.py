import sys, threading, ctypes
from engine import Engine, np, os
from PySide6.QtCore import Qt, QRect, QTimer, Signal
from PySide6.QtGui import QPainter,QColor,QImage,QFont,QFontMetrics
from PySide6.QtWidgets import (QApplication,QWidget,QVBoxLayout,QLabel,
                               QPushButton,QComboBox,QMessageBox)

def paint(p,items):
    for rect,text in items:
        p.fillRect(rect.adjusted(-2,-1,2,1),QColor(10,16,27,255))
        font=QFont(QApplication.font())
        font.setBold(True)
        for size in range(min(35,rect.height()),6,-1):
            font.setPixelSize(size)
            fm=QFontMetrics(font)
            if fm.horizontalAdvance(text)<=rect.width() and fm.height()<=rect.height(): break
        p.setFont(font)
        p.setPen(QColor('#f3f8ff'))
        p.drawText(rect,Qt.AlignCenter,fm.elidedText(text,Qt.ElideRight,rect.width()))

class Overlay(QWidget):
    def __init__(self):
        super().__init__(None,Qt.FramelessWindowHint|Qt.Tool|Qt.WindowStaysOnTopHint|
                         Qt.WindowTransparentForInput|Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setGeometry(QApplication.primaryScreen().geometry())
        self.items=[]
        self.excluded=False
        if sys.platform=='win32':
            self.excluded=bool(ctypes.windll.user32.SetWindowDisplayAffinity(
                ctypes.c_void_p(int(self.winId())),0x11))
    def paintEvent(self,event):
        p=QPainter(self)
        paint(p,self.items)
        p.end()

class Panel(QWidget):
    done=Signal(int,object)
    def __init__(self):
        super().__init__()
        from PySide6.QtGui import QFontDatabase
        fid=QFontDatabase.addApplicationFont('NanumGothic-Bold.ttf')
        if fid>=0: QApplication.setFont(QFont(QFontDatabase.applicationFontFamilies(fid)[0],12))
        self.setWindowTitle('Deck Hangul')
        self.setMinimumWidth(370)
        self.layer=Overlay()
        self.engine=None
        self.active=False
        self.busy=False
        self.serial=0
        self.last=None
        layout=QVBoxLayout(self)
        layout.setContentsMargins(24,24,24,24)
        layout.setSpacing(12)
        layout.addWidget(QLabel('<h2>게임 화면 번역</h2>'))
        layout.addWidget(QLabel('기본 화면  ·  한국어 덮어쓰기  ·  오프라인'))
        self.lang=QComboBox()
        self.lang.addItem('영어 → 한국어','eng_Latn')
        self.lang.addItem('중국어 간체 → 한국어','zho_Hans')
        self.area=QComboBox()
        self.area.addItems(['화면 전체','하단 40%  ·  대화창'])
        self.interval=QComboBox()
        for n in [1,2,4]: self.interval.addItem(f'{n}초 간격',n*1000)
        self.interval.setCurrentIndex(1)
        self.button=QPushButton('3초 후 번역 시작')
        self.button.clicked.connect(self.toggle)
        self.status=QLabel('시작하면 창이 최소화됩니다.\n작업 표시줄에서 다시 열어 중지하세요.')
        for w in [self.lang,self.area,self.interval,self.button,self.status]:
            layout.addWidget(w)
        self.done.connect(self.finish)
        self.setStyleSheet('QWidget{background:#101927;color:#eff6ff;font-size:16px} QComboBox,QPushButton{padding:11px;background:#24364d;border-radius:6px} QPushButton{background:#63e2bd;color:#08231f;font-weight:bold}')
    def toggle(self):
        self.serial+=1
        self.active=not self.active
        for w in [self.lang,self.area,self.interval]: w.setEnabled(not self.active)
        self.layer.hide()
        self.layer.items=[]
        self.last=None
        if self.active:
            self.button.setText('번역 중지')
            self.status.setText('준비 중…')
            self.showMinimized()
            self.schedule(3000)
        else:
            self.button.setText('3초 후 번역 시작')
            self.status.setText('번역을 중지했습니다.')
    def schedule(self,delay):
        token=self.serial
        QTimer.singleShot(delay,lambda:self.scan(token))
    def scan(self,token):
        if token!=self.serial or not self.active: return
        if self.busy or not self.isMinimized():
            self.layer.hide()
            self.schedule(300)
            return
        if self.layer.excluded or not self.layer.isVisible():
            self.capture(token)
        else:
            self.layer.hide()
            QTimer.singleShot(60,lambda:self.capture(token))
    def capture(self,token):
        if token!=self.serial or not self.active: return
        screen=QApplication.primaryScreen()
        g=screen.geometry()
        y=int(g.height()*0.6) if self.area.currentIndex() else 0
        pix=screen.grabWindow(0,0,y,g.width(),g.height()-y)
        if pix.isNull():
            self.finish(token,RuntimeError('화면 캡처 실패 · 데스크톱 세션을 확인하세요.'))
            return
        im=pix.toImage().convertToFormat(QImage.Format_RGB32)
        frame=np.frombuffer(im.constBits(),dtype=np.uint8).reshape(im.height(),im.width(),4)[:,:,:3].copy()
        if self.layer.items: self.layer.show()
        if self.last is not None and np.array_equal(self.last,frame):
            self.schedule(self.interval.currentData())
            return
        self.last=frame
        self.busy=True
        lang=self.lang.currentData()
        ratio=pix.devicePixelRatio()
        def run():
            try:
                if self.engine is None: self.engine=Engine()
                result=[(QRect(round(a/ratio),round(b/ratio)+y,round(w/ratio),round(h/ratio)),t)
                        for (a,b,w,h),t in self.engine.process(frame,lang)]
            except Exception as error:
                result=error
            self.done.emit(token,result)
        threading.Thread(target=run).start()
    def finish(self,token,result):
        self.busy=False
        if token!=self.serial or not self.active: return
        if isinstance(result,Exception):
            self.toggle()
            self.showNormal()
            QMessageBox.warning(self,'번역 오류',str(result))
            return
        self.layer.items=result
        self.layer.setVisible(bool(result) and self.isMinimized())
        self.layer.update()
        self.status.setText(f'{len(result)}줄 표시 · 최소화하면 번역을 계속합니다.')
        self.schedule(self.interval.currentData())
    def changeEvent(self,event):
        if hasattr(self,'layer') and not self.isMinimized(): self.layer.hide()
        super().changeEvent(event)
    def closeEvent(self,event):
        self.active=False
        self.layer.close()
        QApplication.quit()

if __name__=='__main__':
    app=QApplication(sys.argv)
    panel=Panel()
    panel.show()
    sys.exit(app.exec())

