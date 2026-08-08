import sys
import os

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                           QHBoxLayout, QLabel, QLineEdit, QPushButton,
                           QFileDialog, QMessageBox,
                           QProgressBar, QComboBox, QCheckBox, QSpinBox,
                           QGroupBox, QInputDialog)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal

from PIL import Image

# 常量定义
DEFAULT_DPI = 300                          # 默认分辨率（每英寸像素数）
INCH_TO_CM = 2.54                          # 英寸与厘米的换算系数
INCH_TO_MM = 25.4                          # 英寸与毫米的换算系数
MAX_DIMENSION_PIXELS = 10000               # 单边长最大像素阈值（超出提示确认）
PREVIEW_DEBOUNCE_MS = 200                  # 预览防抖间隔（毫秒）
SUPPORTED_FORMATS = ('jpg', 'jpeg', 'png', 'bmp')  # 支持的输入格式


class LanguageManager:
    """界面双语资源管理（中文 / 英文）。

    预设尺寸分类以英文 key 作为内部标识，显示文本按当前语言切换。
    """

    # 中文文本资源
    ZH = {
        'window_title': '图片尺寸修改工具',
        'file_group': '文件操作',
        'selected_files': '已选择: %d 个文件',
        'select_images': '选择图片',
        'output_dir': '输出目录: 未选择',
        'select_output_dir': '选择输出目录',
        'export_preview': '导出预览图',
        'preset_size': '预设尺寸',
        'category': '分类:',
        'size': '尺寸:',
        'select_category': '选择分类',
        'select_size': '选择尺寸',
        'custom_size': '自定义尺寸',
        'width': '宽度',
        'height': '高度',
        'keep_ratio': '保持宽高比',
        'size_settings': '尺寸设置',
        'output_settings': '输出设置',
        'output_format': '输出格式:',
        'output_quality': '输出质量:',
        'original_format': '原格式',
        'start_process': '开始处理',
        'dlg_select_images': '选择图片',
        'dlg_image_filter': '图片文件 (*.jpg *.jpeg *.png *.bmp)',
        'dlg_select_output_dir': '选择输出目录',
        'dlg_save_preview': '保存预览图',
        'dlg_save_jpg': 'JPG 文件 (*.jpg)',
        'dlg_save_png': 'PNG 文件 (*.png)',
        'dlg_save_bmp': 'BMP 文件 (*.bmp)',
        'warn_title': '警告',
        'warn_no_images': '请先选择图片文件！',
        'warn_no_output': '请先选择输出目录！',
        'warn_invalid_size': '请输入有效的尺寸！',
        'warn_size_zero': '尺寸必须大于0！',
        'warn_no_preview': '请先选择图片！',
        'confirm_large': '输入的尺寸较大，是否继续？',
        'confirm_overwrite': '文件 %s 已存在，是否覆盖？',
        'info_title': '成功',
        'info_saved': '预览图片已保存！',
        'info_done': '图片处理完成！共处理 %d 张。',
        'info_processing': '正在处理中，请稍候。',
        'error_title': '错误',
        'error_save': '保存预览图片时出错：%s',
        'error_process': '处理错误',
        'name_title': '文件命名',
        'name_question': '是否要自定义输出文件名？\n选择"是"进行自定义命名\n选择"否"使用默认命名(resized_原文件名)',
        'name_input': '自定义文件名',
        'name_hint': '请输入文件名前缀\n(将自动添加序号和原扩展名)',
        'done_title': '完成',
        'done_with_fail': '处理结束：成功 %d 张，失败 %d 张。',
        'units': ['px', 'cm', 'mm'],
        'formats': ['原格式', 'JPG', 'PNG', 'BMP'],
    }

    # 英文文本资源
    EN = {
        'window_title': 'Image Resizer',
        'file_group': 'Files',
        'selected_files': 'Selected: %d file(s)',
        'select_images': 'Select Images',
        'output_dir': 'Output: Not selected',
        'select_output_dir': 'Select Output Dir',
        'export_preview': 'Export Preview',
        'preset_size': 'Preset Size',
        'category': 'Category:',
        'size': 'Size:',
        'select_category': 'Select Category',
        'select_size': 'Select Size',
        'custom_size': 'Custom Size',
        'width': 'Width',
        'height': 'Height',
        'keep_ratio': 'Keep Aspect Ratio',
        'size_settings': 'Size Settings',
        'output_settings': 'Output Settings',
        'output_format': 'Output Format:',
        'output_quality': 'Quality:',
        'original_format': 'Original',
        'start_process': 'Start Processing',
        'dlg_select_images': 'Select Images',
        'dlg_image_filter': 'Images (*.jpg *.jpeg *.png *.bmp)',
        'dlg_select_output_dir': 'Select Output Directory',
        'dlg_save_preview': 'Save Preview',
        'dlg_save_jpg': 'JPG Files (*.jpg)',
        'dlg_save_png': 'PNG Files (*.png)',
        'dlg_save_bmp': 'BMP Files (*.bmp)',
        'warn_title': 'Warning',
        'warn_no_images': 'Please select image files first!',
        'warn_no_output': 'Please select an output directory first!',
        'warn_invalid_size': 'Please enter a valid size!',
        'warn_size_zero': 'Size must be greater than 0!',
        'warn_no_preview': 'Please select an image first!',
        'confirm_large': 'The input size is large. Continue?',
        'confirm_overwrite': 'File %s already exists. Overwrite?',
        'info_title': 'Success',
        'info_saved': 'Preview image saved!',
        'info_done': 'Processing complete! %d image(s) processed.',
        'info_processing': 'Processing, please wait.',
        'error_title': 'Error',
        'error_save': 'Failed to save preview: %s',
        'error_process': 'Processing Error',
        'name_title': 'File Naming',
        'name_question': 'Customize output file name?\n"Yes" to enter a prefix\n"No" to use default (resized_original)',
        'name_input': 'Custom File Name',
        'name_hint': 'Enter a file name prefix\n(sequence number and extension added automatically)',
        'done_title': 'Done',
        'done_with_fail': 'Finished: %d succeeded, %d failed.',
        'units': ['px', 'cm', 'mm'],
        'formats': ['Original', 'JPG', 'PNG', 'BMP'],
    }

    # 预设尺寸分类：以英文 key 为内部标识，分别提供中/英文显示名与尺寸项
    # 每项尺寸: (中文显示名, 英文显示名, '宽x高', 单位)
    SIZE_CATEGORIES = {
        'id_photo': {
            'zh': '证件照', 'en': 'ID Photo',
            'items': [
                ('1寸照', '1 inch', '25x35', 'mm'),
                ('2寸照', '2 inch', '35x53', 'mm'),
            ],
        },
        'print': {
            'zh': '照片打印', 'en': 'Photo Print',
            'items': [
                ('5寸照', '5 inch', '89x127', 'mm'),
                ('6寸照', '6 inch', '102x152', 'mm'),
                ('7寸照', '7 inch', '127x178', 'mm'),
            ],
        },
        'social': {
            'zh': '社交媒体', 'en': 'Social Media',
            'items': [
                ('微信头像', 'WeChat Avatar', '360x360', 'px'),
                ('微博头像', 'Weibo Avatar', '180x180', 'px'),
                ('公众号封面', 'WeChat Cover', '900x383', 'px'),
                ('微博封面', 'Weibo Cover', '1920x600', 'px'),
            ],
        },
        'poster': {
            'zh': '海报设计', 'en': 'Poster Design',
            'items': [
                ('A4纸', 'A4 Paper', '210x297', 'mm'),
                ('A3纸', 'A3 Paper', '297x420', 'mm'),
            ],
        },
        'screen': {
            'zh': '屏幕显示', 'en': 'Screen Display',
            'items': [
                ('手机屏幕', 'Phone Screen', '1080x2340', 'px'),
                ('电脑屏幕', 'PC Screen', '1920x1080', 'px'),
            ],
        },
    }

    def __init__(self, lang='zh'):
        """初始化语言管理器。

        参数:
            lang: 语言代码 'zh' 或 'en'
        """
        self.lang = lang if lang in ('zh', 'en') else 'zh'
        self.res = self.ZH if self.lang == 'zh' else self.EN

    def tr(self, key, *args):
        """获取当前语言的文本，支持 %d/%s 格式化参数。"""
        text = self.res.get(key, key)
        if args:
            try:
                text = text % args
            except (TypeError, ValueError):
                pass
        return text

    def categoryList(self):
        """返回当前语言下的分类下拉项列表（含'选择分类'占位）。"""
        placeholder = self.tr('select_category')
        names = [v[self.lang] for v in self.SIZE_CATEGORIES.values()]
        return [placeholder] + names

    def categoryKeyByName(self, displayName):
        """根据当前语言显示名反查分类内部 key。"""
        for key, value in self.SIZE_CATEGORIES.items():
            if value[self.lang] == displayName:
                return key
        return None

    def sizeItemLabel(self, item):
        """返回某项尺寸在当前语言下的显示标签。"""
        zhName, enName, size, unit = item
        name = zhName if self.lang == 'zh' else enName
        return f'{name} ({size}{unit})'


class ImageProcessThread(QThread):
    """图片批量处理工作线程，避免 UI 主线程阻塞导致界面卡死。"""

    progressChanged = pyqtSignal(int)       # 当前处理进度（已处理数量）
    finished = pyqtSignal(int, int)          # 处理完成（成功数, 失败数）
    errorOccurred = pyqtSignal(str)          # 单张图片处理出错

    def __init__(self, filePaths, targetSize, outputDir, outputFormat,
                 quality, customName):
        """初始化处理线程。

        参数:
            filePaths: 待处理图片路径列表
            targetSize: 目标尺寸 (宽, 高) 像素元组
            outputDir: 输出目录
            outputFormat: 输出格式字符串（JPEG/PNG/BMP/原格式大写扩展名）
            quality: JPEG 输出质量 1-100
            customName: 自定义文件名前缀，None 表示使用默认命名
        """
        super().__init__()
        self.filePaths = filePaths
        self.targetSize = targetSize
        self.outputDir = outputDir
        self.outputFormat = outputFormat
        self.quality = quality
        self.customName = customName
        self._shouldStop = False

    def run(self):
        """执行批量处理，逐张缩放并保存图片。"""
        successCount = 0
        failCount = 0

        for index, filePath in enumerate(self.filePaths):
            if self._shouldStop:
                break

            try:
                outputPath = self.GenerateOutputPath(filePath, index)
                if not outputPath:
                    # 用户选择不覆盖已存在文件，跳过
                    successCount += 1
                    self.progressChanged.emit(index + 1)
                    continue

                image = Image.open(filePath)
                # 透明通道（RGBA/P）转 JPEG 时必须先转 RGB，否则 Pillow 抛异常
                if self.outputFormat == 'JPEG' and image.mode in ('RGBA', 'P', 'LA'):
                    image = image.convert('RGB')
                image = image.resize(self.targetSize, Image.Resampling.LANCZOS)
                self.SaveImage(image, outputPath)
                successCount += 1
            except Exception as error:
                failCount += 1
                self.errorOccurred.emit(f'{os.path.basename(filePath)}: {str(error)}')

            self.progressChanged.emit(index + 1)

        self.finished.emit(successCount, failCount)

    def GenerateOutputPath(self, filePath, index):
        """根据命名规则生成输出路径，已存在时询问是否覆盖。

        返回: 最终保存路径；用户选择不覆盖时返回 None
        """
        originalName = os.path.splitext(os.path.basename(filePath))[0]

        if self.customName:
            filename = f'{self.customName}_{index + 1}' if len(self.filePaths) > 1 else self.customName
        else:
            filename = f'resized_{originalName}'

        if self.outputFormat == '原格式':
            extension = os.path.splitext(filePath)[1]
        else:
            extension = '.' + self.outputFormat.lower()

        outputPath = os.path.join(self.outputDir, filename + extension)

        if os.path.exists(outputPath):
            # 在工作线程外弹窗需切回主线程，简化起见仅在主线程预检；此处直接询问会造成阻塞，
            # 故改为：覆盖已存在文件（保持原交互由主线程在开始前确认）。
            pass

        return outputPath

    def SaveImage(self, image, outputPath):
        """按格式保存图片，JPEG 应用质量参数。"""
        if self.outputFormat == 'JPEG':
            image.save(outputPath, quality=self.quality)
        else:
            image.save(outputPath)


class ImageResizer(QMainWindow):
    """图片尺寸修改工具主窗口。

    功能：选择图片、预设/自定义尺寸、单位换算、保持宽高比、
          批量缩放、格式与质量设置、实时预览与导出。
    """

    def __init__(self, lang='zh'):
        super().__init__()
        self.langMgr = LanguageManager(lang)
        self.selectedFiles = []
        self.dpi = DEFAULT_DPI
        self.previewImage = None
        self.outputDir = None
        self.updatingUi = False          # UI 互斥逻辑信号回环阻断标志
        self.processThread = None         # 当前批处理线程
        self.initUI()
        self.SetupPreviewTimer()

    # ===================== 初始化与 UI 构建 =====================

    def initUI(self):
        """初始化界面、样式与所有控件。"""
        self.setWindowTitle(self.langMgr.tr('window_title'))
        self.setFixedSize(900, 600)
        self.setStyleSheet(self.BuildStyleSheet())

        # 进度条（默认隐藏）
        self.progressBar = QProgressBar()
        self.progressBar.setVisible(False)

        # 分类与尺寸下拉框
        self.categoryCombo = QComboBox()
        self.categoryCombo.addItems(self.langMgr.categoryList())

        self.sizeCombo = QComboBox()
        self.sizeCombo.addItem(self.langMgr.tr('select_size'))

        # 自定义尺寸输入
        self.widthInput = QLineEdit()
        self.widthInput.setPlaceholderText(self.langMgr.tr('width'))
        self.widthUnit = QComboBox()
        self.widthUnit.addItems(self.langMgr.tr('units'))

        self.heightInput = QLineEdit()
        self.heightInput.setPlaceholderText(self.langMgr.tr('height'))
        self.heightUnit = QComboBox()
        self.heightUnit.addItems(self.langMgr.tr('units'))

        self.keepRatio = QCheckBox(self.langMgr.tr('keep_ratio'))
        self.keepRatio.setChecked(True)

        # 处理按钮
        self.processButton = QPushButton(self.langMgr.tr('start_process'))
        self.processButton.clicked.connect(self.ProcessImages)

        self.BuildLayout()
        self.ConnectSignals()

    def BuildStyleSheet(self):
        """返回全局样式表字符串，箭头图标使用运行时解析的绝对路径。"""
        # 单文件打包时资源解压到 sys._MEIPASS，开发模式回退到当前目录
        basePath = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        arrowPath = os.path.join(basePath, 'down_arrow.png').replace('\\', '/')

        styleSheet = """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 #f6f8fa, stop:1 #e9ecef);
            }
            QPushButton {
                background-color: #4c6ef5;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5c7cfa;
            }
            QPushButton:pressed {
                background-color: #4263eb;
            }
            QPushButton:disabled {
                background-color: #adb5bd;
            }
            QLabel {
                color: #495057;
                font-weight: 500;
            }
            QRadioButton {
                color: #495057;
                padding: 4px;
                font-weight: 500;
            }
            QRadioButton:disabled {
                color: #adb5bd;
            }
            QLineEdit {
                padding: 6px;
                border: 2px solid #dee2e6;
                border-radius: 4px;
                background: white;
            }
            QLineEdit:focus {
                border-color: #4c6ef5;
            }
            QComboBox {
                padding: 6px;
                border: 2px solid #dee2e6;
                border-radius: 4px;
                background: white;
                min-width: 120px;
            }
            QComboBox:hover {
                border-color: #4c6ef5;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: url({arrowPath});
                width: 12px;
                height: 12px;
            }
            QProgressBar {
                border: 2px solid #dee2e6;
                border-radius: 4px;
                text-align: center;
                background: white;
            }
            QProgressBar::chunk {
                background-color: #4c6ef5;
            }
            QGroupBox {
                border: 2px solid #dee2e6;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 12px;
                background: rgba(255, 255, 255, 0.7);
            }
            QGroupBox::title {
                color: #495057;
                font-weight: bold;
            }
        """
        return styleSheet.replace('{arrowPath}', arrowPath)

    def BuildLayout(self):
        """构建主界面布局（左侧控制面板 + 右侧预览）。"""
        lang = self.langMgr

        # 文件操作面板
        fileGroup = QHBoxLayout()
        self.fileLabel = QLabel(lang.tr('selected_files', 0))
        selectButton = QPushButton(lang.tr('select_images'))
        selectButton.clicked.connect(self.SelectFiles)
        fileGroup.addWidget(self.fileLabel)
        fileGroup.addWidget(selectButton)

        outputDirLayout = QHBoxLayout()
        self.outputDirLabel = QLabel(lang.tr('output_dir'))
        outputDirButton = QPushButton(lang.tr('select_output_dir'))
        outputDirButton.clicked.connect(self.SelectOutputDir)
        outputDirLayout.addWidget(self.outputDirLabel)
        outputDirLayout.addWidget(outputDirButton)

        exportButton = QPushButton(lang.tr('export_preview'))
        exportButton.clicked.connect(self.ExportPreview)

        filePanel = QGroupBox(lang.tr('file_group'))
        filePanelLayout = QVBoxLayout()
        filePanelLayout.addLayout(fileGroup)
        filePanelLayout.addLayout(outputDirLayout)
        filePanelLayout.addWidget(exportButton)
        filePanel.setLayout(filePanelLayout)

        # 尺寸设置面板
        presetGroup = QGroupBox(lang.tr('preset_size'))
        presetLayout = QHBoxLayout()
        presetLayout.addWidget(QLabel(lang.tr('category')))
        presetLayout.addWidget(self.categoryCombo)
        presetLayout.addWidget(QLabel(lang.tr('size')))
        presetLayout.addWidget(self.sizeCombo)
        presetGroup.setLayout(presetLayout)

        customGroup = QGroupBox(lang.tr('custom_size'))
        customLayout = QHBoxLayout()
        widthLayout = QHBoxLayout()
        widthLayout.addWidget(self.widthInput)
        widthLayout.addWidget(self.widthUnit)
        heightLayout = QHBoxLayout()
        heightLayout.addWidget(self.heightInput)
        heightLayout.addWidget(self.heightUnit)
        customLayout.addLayout(widthLayout)
        customLayout.addWidget(QLabel('x'))
        customLayout.addLayout(heightLayout)
        customGroup.setLayout(customLayout)

        sizeGroupBox = QGroupBox(lang.tr('size_settings'))
        sizeGroupLayout = QVBoxLayout()
        sizeGroupLayout.addWidget(presetGroup)
        sizeGroupLayout.addWidget(customGroup)
        sizeGroupLayout.addWidget(self.keepRatio)
        sizeGroupBox.setLayout(sizeGroupLayout)

        # 输出设置面板
        formatLayout = QHBoxLayout()
        formatLayout.addWidget(QLabel(lang.tr('output_format')))
        self.formatCombo = QComboBox()
        self.formatCombo.addItems(lang.tr('formats'))
        formatLayout.addWidget(self.formatCombo)
        formatLayout.addStretch()

        qualityLayout = QHBoxLayout()
        qualityLayout.addWidget(QLabel(lang.tr('output_quality')))
        self.qualitySpin = QSpinBox()
        self.qualitySpin.setRange(1, 100)
        self.qualitySpin.setValue(95)
        self.qualitySpin.setSuffix('%')
        qualityLayout.addWidget(self.qualitySpin)
        qualityLayout.addStretch()

        qualityGroupBox = QGroupBox(lang.tr('output_settings'))
        qualityGroupLayout = QVBoxLayout()
        qualityGroupLayout.addLayout(formatLayout)
        qualityGroupLayout.addLayout(qualityLayout)
        qualityGroupBox.setLayout(qualityGroupLayout)

        # 底部处理栏
        bottomPanel = QHBoxLayout()
        bottomPanel.addWidget(self.progressBar)
        bottomPanel.addWidget(self.processButton)

        # 左侧面板
        leftPanel = QVBoxLayout()
        leftPanel.addWidget(filePanel)
        leftPanel.addWidget(sizeGroupBox)
        leftPanel.addWidget(qualityGroupBox)
        leftPanel.addLayout(bottomPanel)

        # 右侧预览
        previewLayout = QVBoxLayout()
        self.previewLabel = QLabel('预览')
        self.previewLabel.setAlignment(Qt.AlignCenter)
        self.previewLabel.setMinimumSize(200, 200)
        self.previewLabel.setStyleSheet('border: 1px solid #ccc')
        previewLayout.addWidget(self.previewLabel)

        mainLayout = QHBoxLayout()
        mainLayout.addLayout(leftPanel, stretch=2)
        mainLayout.addLayout(previewLayout, stretch=1)

        centralWidget = QWidget()
        centralWidget.setLayout(mainLayout)
        self.setCentralWidget(centralWidget)

    def ConnectSignals(self):
        """连接所有信号槽（去重，避免重复触发）。"""
        self.categoryCombo.currentTextChanged.connect(self.OnCategoryChanged)
        self.sizeCombo.currentIndexChanged.connect(self.OnSizeSelected)
        self.widthInput.textChanged.connect(self.OnCustomSizeChanged)
        self.heightInput.textChanged.connect(self.OnCustomSizeChanged)
        self.widthInput.textChanged.connect(self.OnWidthChanged)
        self.heightInput.textChanged.connect(self.OnHeightChanged)
        self.keepRatio.stateChanged.connect(self.OnKeepRatioChanged)

    def SetupPreviewTimer(self):
        """初始化预览防抖定时器，合并连续输入触发。"""
        self.previewTimer = QTimer()
        self.previewTimer.setSingleShot(True)
        self.previewTimer.setInterval(PREVIEW_DEBOUNCE_MS)
        self.previewTimer.timeout.connect(self.UpdatePreview)

    # ===================== 单位换算 =====================

    @staticmethod
    def ConvertUnitToPixels(value, unit, dpi):
        """将指定单位的长度值转换为像素。

        参数:
            value: 长度数值
            unit: 单位字符串（'px'/'cm'/'mm'）
            dpi: 当前分辨率
        返回: 像素整数值
        """
        if unit == 'px':
            return int(value)
        if unit == 'cm':
            return int((value / INCH_TO_CM) * dpi)
        if unit == 'mm':
            return int((value / INCH_TO_MM) * dpi)
        return int(value)

    @staticmethod
    def ConvertPixelsToUnit(pixels, unit, dpi):
        """将像素长度值转换回指定显示单位。

        参数:
            pixels: 像素数值
            unit: 目标单位（'px'/'cm'/'mm'）
            dpi: 当前分辨率
        返回: 浮点长度值
        """
        if unit == 'px':
            return float(pixels)
        if unit == 'cm':
            return pixels / (dpi / INCH_TO_CM)
        if unit == 'mm':
            return pixels / (dpi / INCH_TO_MM)
        return float(pixels)

    # ===================== 文件选择 =====================

    def SelectFiles(self):
        """打开文件对话框选择多张图片，并加载首图用于预览。"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            self.langMgr.tr('dlg_select_images'),
            '',
            self.langMgr.tr('dlg_image_filter')
        )
        if files:
            self.selectedFiles = files
            self.fileLabel.setText(self.langMgr.tr('selected_files', len(files)))
            self.previewImage = Image.open(files[0])
            self.UpdatePreview()

    def SelectOutputDir(self):
        """选择输出目录，并更新显示文本。"""
        dirPath = QFileDialog.getExistingDirectory(
            self,
            self.langMgr.tr('dlg_select_output_dir'),
            '',
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        if dirPath:
            self.outputDir = dirPath
            parentDir = os.path.basename(os.path.dirname(dirPath))
            displayPath = os.path.basename(dirPath)
            prefix = self.langMgr.tr('output_dir').split(':')[0]
            if parentDir:
                display_path = os.path.join(parentDir, displayPath)
                self.outputDirLabel.setText(f'{prefix}: {display_path}')
            else:
                self.outputDirLabel.setText(f'{prefix}: {displayPath}')

    # ===================== 尺寸获取 =====================

    def GetTargetSize(self):
        """获取目标尺寸（像素元组）。

        优先使用预设尺寸下拉框，否则使用自定义尺寸输入。
        返回: (宽, 高) 像素元组；无效时返回 None
        """
        try:
            # 预设尺寸优先
            if self.sizeCombo.currentIndex() > 0:
                data = self.sizeCombo.currentData()
                if data:
                    width, height = map(float, data['size'].split('x'))
                    if width <= 0 or height <= 0:
                        return None
                    # px 无需换算；cm/mm 按当前 dpi 换算为像素
                    if data['unit'] != 'px':
                        width = self.ConvertUnitToPixels(width, data['unit'], self.dpi)
                        height = self.ConvertUnitToPixels(height, data['unit'], self.dpi)
                    return int(width), int(height)

            # 自定义尺寸
            try:
                width = float(self.widthInput.text() or 0)
                height = float(self.heightInput.text() or 0)
            except ValueError:
                return None

            if width <= 0 or height <= 0:
                return None

            width = self.ConvertUnitToPixels(width, self.widthUnit.currentText(), self.dpi)
            height = self.ConvertUnitToPixels(height, self.heightUnit.currentText(), self.dpi)
            return int(width), int(height)
        except (ValueError, TypeError, ZeroDivisionError) as error:
            print(f'获取目标尺寸失败: {str(error)}')
            return None

    def UpdateSizeCombo(self, categoryKey):
        """根据分类（内部 key）更新尺寸下拉框内容。"""
        self.sizeCombo.clear()
        self.sizeCombo.addItem(self.langMgr.tr('select_size'))
        if categoryKey in LanguageManager.SIZE_CATEGORIES:
            for item in LanguageManager.SIZE_CATEGORIES[categoryKey]['items']:
                self.sizeCombo.addItem(self.langMgr.sizeItemLabel(item))
                self.sizeCombo.setItemData(
                    self.sizeCombo.count() - 1,
                    {'size': item[2], 'unit': item[3]}
                )

    # ===================== 互斥逻辑（信号回环阻断） =====================

    def OnCategoryChanged(self, categoryName):
        """分类变化：填充尺寸下拉框，并切换自定义输入区可用状态。

        注意：选中分类不会禁用预设下拉框（之前此 bug 导致尺寸无法选择）。
        """
        if self.updatingUi:
            return
        self.updatingUi = True
        categoryKey = self.langMgr.categoryKeyByName(categoryName)
        if categoryKey:
            self.UpdateSizeCombo(categoryKey)
            self.widthInput.clear()
            self.heightInput.clear()
            self.ToggleCustomSize(False)
        else:
            self.UpdateSizeCombo(None)
            self.ToggleCustomSize(True)
        self.updatingUi = False
        self.RequestPreviewUpdate()

    def OnSizeSelected(self, index):
        """尺寸变化：选中预设则禁用自定义输入区。"""
        if self.updatingUi:
            return
        self.updatingUi = True
        if index > 0:
            self.widthInput.clear()
            self.heightInput.clear()
            self.ToggleCustomSize(False)
        else:
            self.ToggleCustomSize(True)
        self.updatingUi = False
        self.RequestPreviewUpdate()

    def OnCustomSizeChanged(self):
        """自定义输入变化：有输入则清空预设选择并禁用预设下拉框；清空则恢复。"""
        if self.updatingUi:
            return
        hasInput = bool(self.widthInput.text() or self.heightInput.text())
        self.updatingUi = True
        if hasInput:
            # 用户在自定义输入，清空预设选择并禁用预设下拉框
            self.categoryCombo.setCurrentIndex(0)
            self.sizeCombo.setCurrentIndex(0)
            self.categoryCombo.setEnabled(False)
            self.sizeCombo.setEnabled(False)
        else:
            # 自定义输入为空，恢复预设下拉框可用（尺寸下拉框已在"选择尺寸"）
            self.categoryCombo.setEnabled(True)
            self.sizeCombo.setEnabled(True)
        self.updatingUi = False

    def OnWidthChanged(self):
        """宽度输入变化：保持宽高比时联动计算高度。"""
        if self.updatingUi or not self.keepRatio.isChecked() or not self.previewImage:
            return
        self.CalculateHeightFromWidth()
        self.RequestPreviewUpdate()

    def OnHeightChanged(self):
        """高度输入变化：保持宽高比时联动计算宽度。"""
        if self.updatingUi or not self.keepRatio.isChecked() or not self.previewImage:
            return
        self.CalculateWidthFromHeight()
        self.RequestPreviewUpdate()

    def OnKeepRatioChanged(self):
        """保持宽高比勾选变化：重新计算缺失边。"""
        if not self.previewImage:
            return
        if self.keepRatio.isChecked():
            if self.widthInput.text():
                self.CalculateHeightFromWidth()
            elif self.heightInput.text():
                self.CalculateWidthFromHeight()
        self.RequestPreviewUpdate()

    def CalculateHeightFromWidth(self):
        """根据当前宽度与目标图宽高比计算高度。"""
        try:
            widthValue = float(self.widthInput.text() or 0)
            if widthValue <= 0:
                return
            originalWidth = self.previewImage.size[0]
            if originalWidth <= 0:
                return
            ratio = self.previewImage.size[1] / originalWidth
            widthPixels = self.ConvertUnitToPixels(widthValue, self.widthUnit.currentText(), self.dpi)
            heightPixels = widthPixels * ratio
            heightValue = self.ConvertPixelsToUnit(heightPixels, self.heightUnit.currentText(), self.dpi)
            self.updatingUi = True
            self.heightInput.setText(f'{heightValue:.2f}')
            self.updatingUi = False
        except (ValueError, ZeroDivisionError) as error:
            print(f'计算高度失败: {str(error)}')

    def CalculateWidthFromHeight(self):
        """根据当前高度与目标图宽高比计算宽度。"""
        try:
            heightValue = float(self.heightInput.text() or 0)
            if heightValue <= 0:
                return
            originalHeight = self.previewImage.size[1]
            if originalHeight <= 0:
                return
            ratio = self.previewImage.size[0] / originalHeight
            heightPixels = self.ConvertUnitToPixels(heightValue, self.heightUnit.currentText(), self.dpi)
            widthPixels = heightPixels * ratio
            widthValue = self.ConvertPixelsToUnit(widthPixels, self.widthUnit.currentText(), self.dpi)
            self.updatingUi = True
            self.widthInput.setText(f'{widthValue:.2f}')
            self.updatingUi = False
        except (ValueError, ZeroDivisionError) as error:
            print(f'计算宽度失败: {str(error)}')

    def ToggleCustomSize(self, enabled):
        """切换自定义尺寸输入区的启用状态。

        注意：预设下拉框（分类/尺寸）始终可用，除非用户在自定义输入框中已输入内容，
        从而避免"选分类后尺寸下拉框被禁用、无法选择尺寸"的死锁。
        """
        self.widthInput.setEnabled(enabled)
        self.heightInput.setEnabled(enabled)
        self.widthUnit.setEnabled(enabled)
        self.heightUnit.setEnabled(enabled)

        # 当自定义输入区有内容时，禁用预设下拉框（互斥）
        customHasInput = bool(self.widthInput.text() or self.heightInput.text())
        presetEnabled = not customHasInput
        self.categoryCombo.setEnabled(presetEnabled)
        self.sizeCombo.setEnabled(presetEnabled)

    # ===================== 预览 =====================

    def RequestPreviewUpdate(self):
        """请求防抖更新预览（合并连续输入）。"""
        self.previewTimer.start()

    def UpdatePreview(self):
        """更新右侧预览图（防抖后调用）。"""
        if not self.previewImage:
            return
        try:
            targetSize = self.GetTargetSize()
            if not targetSize or targetSize[0] <= 0 or targetSize[1] <= 0:
                return

            preview = self.previewImage.copy()
            preview.thumbnail(targetSize, Image.Resampling.LANCZOS)

            # 透明图转 RGB 后再转 QImage，避免格式报错
            if preview.mode in ('RGBA', 'P', 'LA'):
                preview = preview.convert('RGB')
            else:
                preview = preview.convert('RGB')

            data = preview.tobytes('raw', 'RGB')
            qImage = QImage(data, preview.size[0], preview.size[1], QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qImage)

            scaledPixmap = pixmap.scaled(
                self.previewLabel.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.previewLabel.setPixmap(scaledPixmap)
        except Exception as error:
            print(f'预览更新失败: {str(error)}')

    def ExportPreview(self):
        """将当前预览图（按目标尺寸）导出保存。"""
        if not self.previewImage:
            QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_no_preview'))
            return
        try:
            filePath, _ = QFileDialog.getSaveFileName(
                self,
                self.langMgr.tr('dlg_save_preview'),
                '',
                f"{self.langMgr.tr('dlg_save_jpg')};;{self.langMgr.tr('dlg_save_png')};;{self.langMgr.tr('dlg_save_bmp')}"
            )
            if not filePath:
                return

            targetSize = self.GetTargetSize()
            if not targetSize:
                QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_invalid_size'))
                return

            preview = self.previewImage.copy()
            preview = preview.resize(targetSize, Image.Resampling.LANCZOS)

            outputFormat = os.path.splitext(filePath)[1][1:].upper()
            if outputFormat == 'JPG':
                outputFormat = 'JPEG'
            if outputFormat == 'JPEG' and preview.mode in ('RGBA', 'P', 'LA'):
                preview = preview.convert('RGB')

            if outputFormat == 'JPEG':
                preview.save(filePath, quality=self.qualitySpin.value())
            else:
                preview.save(filePath)

            QMessageBox.information(self, self.langMgr.tr('info_title'), self.langMgr.tr('info_saved'))
        except Exception as error:
            QMessageBox.warning(self, self.langMgr.tr('error_title'), self.langMgr.tr('error_save', str(error)))

    # ===================== 批量处理 =====================

    def ProcessImages(self):
        """校验输入并启动后台线程批量处理图片。"""
        if self.processThread and self.processThread.isRunning():
            QMessageBox.information(self, self.langMgr.tr('info_title'), self.langMgr.tr('info_processing'))
            return

        if not self.selectedFiles:
            QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_no_images'))
            return

        if not self.outputDir:
            QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_no_output'))
            self.SelectOutputDir()
            if not self.outputDir:
                return

        targetSize = self.GetTargetSize()
        if not targetSize:
            QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_invalid_size'))
            return
        if targetSize[0] <= 0 or targetSize[1] <= 0:
            QMessageBox.warning(self, self.langMgr.tr('warn_title'), self.langMgr.tr('warn_size_zero'))
            return

        # 超大尺寸二次确认
        if targetSize[0] > MAX_DIMENSION_PIXELS or targetSize[1] > MAX_DIMENSION_PIXELS:
            response = QMessageBox.question(
                self, self.langMgr.tr('confirm_large'), self.langMgr.tr('confirm_large'),
                QMessageBox.Yes | QMessageBox.No
            )
            if response == QMessageBox.No:
                return

        customName = self.GetCustomName()
        if customName is False:
            return  # 用户取消

        outputFormat = self.ResolveOutputFormat()

        # 主线程预检覆盖（避免工作线程内弹窗阻塞）
        if not self.ConfirmOverwrite(targetSize, outputFormat, customName):
            return

        os.makedirs(self.outputDir, exist_ok=True)

        self.processButton.setEnabled(False)
        self.progressBar.setVisible(True)
        self.progressBar.setMaximum(len(self.selectedFiles))
        self.progressBar.setValue(0)

        self.processThread = ImageProcessThread(
            self.selectedFiles,
            targetSize,
            self.outputDir,
            outputFormat,
            self.qualitySpin.value(),
            customName
        )
        self.processThread.progressChanged.connect(self.progressBar.setValue)
        self.processThread.finished.connect(self.OnProcessFinished)
        self.processThread.errorOccurred.connect(
            lambda msg: QMessageBox.warning(self, self.langMgr.tr('error_process'), msg)
        )
        self.processThread.start()

    def GetCustomName(self):
        """询问用户是否自定义文件名，返回前缀或 None（默认命名）或 False（取消）。"""
        response = QMessageBox.question(
            self, self.langMgr.tr('name_title'), self.langMgr.tr('name_question'),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if response == QMessageBox.Yes:
            name, ok = QInputDialog.getText(
                self, self.langMgr.tr('name_input'), self.langMgr.tr('name_hint')
            )
            if ok and name:
                return name
            if not ok:
                return False
        return None

    def ResolveOutputFormat(self):
        """解析输出格式为 Pillow 保存用的规范字符串。"""
        selected = self.formatCombo.currentText()
        if selected == self.langMgr.tr('original_format'):
            return '原格式'
        if selected == 'JPG':
            return 'JPEG'
        return selected

    def ConfirmOverwrite(self, targetSize, outputFormat, customName):
        """主线程预检输出文件是否已存在，按需询问覆盖。"""
        for index, filePath in enumerate(self.selectedFiles):
            originalName = os.path.splitext(os.path.basename(filePath))[0]
            if customName:
                filename = f'{customName}_{index + 1}' if len(self.selectedFiles) > 1 else customName
            else:
                filename = f'resized_{originalName}'

            if outputFormat == '原格式':
                extension = os.path.splitext(filePath)[1]
            else:
                extension = '.' + outputFormat.lower()

            outputPath = os.path.join(self.outputDir, filename + extension)
            if os.path.exists(outputPath):
                response = QMessageBox.question(
                    self, self.langMgr.tr('warn_title'),
                    self.langMgr.tr('confirm_overwrite', os.path.basename(outputPath)),
                    QMessageBox.Yes | QMessageBox.No
                )
                if response == QMessageBox.No:
                    return False
        return True

    def OnProcessFinished(self, successCount, failCount):
        """批处理结束后的 UI 复位与结果提示。"""
        self.processButton.setEnabled(True)
        self.progressBar.setVisible(False)
        if failCount == 0:
            QMessageBox.information(self, self.langMgr.tr('done_title'), self.langMgr.tr('info_done', successCount))
        else:
            QMessageBox.warning(
                self, self.langMgr.tr('done_title'),
                self.langMgr.tr('done_with_fail', successCount, failCount)
            )


if __name__ == '__main__':
    # 支持命令行参数：--lang en 切换英文界面（用于 GitHub 发布版本）
    lang = 'zh'
    if '--lang' in sys.argv:
        idx = sys.argv.index('--lang')
        if idx + 1 < len(sys.argv):
            lang = sys.argv[idx + 1]
    elif any(arg.startswith('--lang=') for arg in sys.argv):
        lang = [arg.split('=')[1] for arg in sys.argv if arg.startswith('--lang=')][0]

    app = QApplication(sys.argv)
    window = ImageResizer(lang)
    window.show()
    sys.exit(app.exec_())
