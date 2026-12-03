# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 13:24:33 2026

@author: User
"""

class Reaction:
    def __init__(self, support, horizontal_force, vertical_force, moment):
        self.support = support
        self.horizontal_force = horizontal_force
        self.vertical_force = vertical_force
        self.moment = moment


class DiagramPoint:
    def __init__(self, position, left_value, right_value):
        self.position = position
        self.left_value = left_value
        self.right_value = right_value

class AnalysisResults:
    def __init__(self):
        self.reactions = []
        self.sfd = []
        self.bmd = []
        self.sfd_maximum = None
        self.sfd_minimum = None
        self.bmd_maximum = None
        self.bmd_minimum = None