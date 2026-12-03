# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 13:24:16 2026

@author: User
"""

class PointLoad:
    def __init__(self, id, magnitude, position):
        self.id = id
        self.magnitude = magnitude
        self.position = position


class DistributedLoad:
    def __init__(self, id, intensity, start_position, end_position):
        self.id = id
        self.intensity = intensity
        self.start_position = start_position
        self.end_position = end_position


class PointMoment:
    def __init__(self, id, magnitude, position):
        self.id = id
        self.magnitude = magnitude
        self.position = position