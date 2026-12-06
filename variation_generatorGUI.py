from PySide6 import QtWidgets, QtCore
from PySide6.QtCore import Qt
import maya.cmds as cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance

from variation_generator import VariationGen

def get_main_maya_win():
    main_win = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_win), QtWidgets.QWidget)

class Var_GenGUI(QtWidgets.QDialog):
     
    def __init__(self):
            super().__init__(parent=get_main_maya_win())
            self.variationGenerator = VariationGen()
            self.setWindowTitle("Street Elevation Variations")
            self.position1_obj = None
            self.position2_obj = None
            self.position3_obj = None
            self.create_layout()
            self.create_connections()

    def create_layout(self):
        self.main_lay = QtWidgets.QVBoxLayout()
        self.resize(300, 300)
        self.import_btn = QtWidgets.QPushButton("Import Model")
        self.import_btn.setFixedSize(100,20)
        self.main_lay.addWidget(self.import_btn)
        self._position_buttons()
        self.main_lay.addStretch()
        self.setLayout(self.main_lay)

    def _position_buttons(self):
        self.form_lay = QtWidgets.QFormLayout()
        self.position1_btn = QtWidgets.QPushButton("Position 1")
        self.position1_btn.setFixedSize(100,20)
        self.form_lay.addRow(self.position1_btn)
        self.position2_btn = QtWidgets.QPushButton("Position 2")
        self.position2_btn.setFixedSize(100,20)
        self.form_lay.addRow(self.position2_btn)
        self.position3_btn = QtWidgets.QPushButton("Position 3")
        self.position3_btn.setFixedSize(100,20)
        self.form_lay.addRow(self.position3_btn)
        self.main_lay.addLayout(self.form_lay)

    def import_file(self):
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(self,"Select a File","", "OBJ Files (*.obj)")
    
        if file_path:
            new_nodes = cmds.file(file_path, i=True, type="OBJ", returnNewNodes=True)
            transforms = cmds.ls(new_nodes, type = "transform")
            if transforms:
                cmds.select(transforms[0], replace=True)

    def create_connections(self):
        self.import_btn.clicked.connect(self.import_file)
