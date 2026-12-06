import maya.cmds as cmds
import random

class VariationGen():

    def __init__(self):
        self.sidewalk_length = 5
        self.sidewalk_height = .2
        self.sidewalk_depth = 1.5
        self.lamppost_height = 1
        self.lamppost_amt = 3
        self.lamppost_spacing = .5

    def create_sidewalk(self):
        self.sidewalk_obj, self.sidewalk_node = cmds.polyCube(name="Sidewalk", height=self.sidewalk_height, depth=self.sidewalk_depth, width= self.sidewalk_length)
        cmds.setAttr(f"{self.sidewalk_obj}.translateY", self.sidewalk_height/2)
        cmds.setAttr(f"{self.sidewalk_obj}.translateZ", 1)

    def create_lampposts(self):
        self.lamppost_obj, self.lamppost_node = cmds.polyCylinder(name="Lamppost1", height=self.lamppost_height, radius=.10)
        cmds.setAttr(f"{self.lamppost_obj}.translateY", self.lamppost_height/2)