"""英文版入口：以英语界面启动图片尺寸修改工具（用于 GitHub 发布版本）。"""
import sys
from image_resizer import ImageResizer
from PyQt5.QtWidgets import QApplication

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ImageResizer('en')
    window.show()
    sys.exit(app.exec_())
