from PySide6 import QtWidgets, QtCore
from PySide6.QtCore import Qt
import maya.cmds as cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance

def get_main_maya_win():
    main_win = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_win), QtWidgets.QWidget)

class Var_GenGUI(QtWidgets.QDialog):

    def __init__(self):
        super().__init__(parent=get_main_maya_win())
        self.setWindowTitle("Street Elevation Variation")
        self.create_layout()
        self.create_connections()

    def create_layout(self):
        self.main_lay = QtWidgets.QVBoxLayout()
        self.resize(300, 300)
        self.create_btn = QtWidgets.QPushButton("Generate")
        self.import_btn = QtWidgets.QPushButton("Import Model")
        self.import_btn.setFixedSize(100,20)
        self.main_lay.addWidget(self.import_btn)
        self._form_UI()
        self.main_lay.addStretch()
        self.main_lay.addWidget(self.create_btn)
        self.setLayout(self.main_lay)

    def _form_UI(self):
        self.form_lay = QtWidgets.QFormLayout()
        self.center_pivot_btn = QtWidgets.QPushButton("Align Object")
        self.center_pivot_btn.setFixedSize(100,20)
        self.form_lay.addRow(self.center_pivot_btn)
        self.main_lay.addLayout(self.form_lay)
        self.order_tabbar = QtWidgets.QTabBar()
        self.order_tabbar.setMovable(True)
        self.form_lay.addRow(self.order_tabbar)


    def import_file(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(self,"Select a File","", "OBJ Files (*.obj)")

        if file_path:
            cmds.file(file_path, i=True, type="OBJ", ignoreVersion=True)

    def center_pivot(self):
        targets = cmds.ls(selection=True, type="transform")

        if targets:
            for obj in targets:
                if cmds.objExists(obj):
                    position = cmds.exactWorldBoundingBox(obj)
                    height_min = position[1]
                    center_width = (position[0] + position[3])/2.0
                    depth_max= position[5]
                    cmds.xform(obj, pivots=(center_width, height_min, depth_max), worldSpace=True)
                    cmds.move(0, 0, 0, obj, rpr=True)

    def create_connections(self):
        self.import_btn.clicked.connect(self.import_file)
        self.center_pivot_btn.clicked.connect(self.center_pivot)