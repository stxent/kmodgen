#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# sop.py
# Copyright (C) 2016 xent
# Project is distributed under the terms of the GNU General Public License v3.0

import math

import numpy as np

import primitives
from wrlconv import model


class SOP:
    BAND_OFFSET = primitives.hmils(0.0)
    BAND_WIDTH = primitives.hmils(0.1)

    BODY_CHAMFER = primitives.hmils(0.1)
    BODY_OFFSET_Z = primitives.hmils(0.1)

    PIN_SLOPE = 10.0

    @staticmethod
    def generate_package_pins(pattern, count, size, offset, pitch):

        def make_pin(x, y, angle, number): # pylint: disable=invalid-name
            pin = model.Mesh(parent=pattern, name='Pin{:d}'.format(number))
            pin.translate([x, y, 0.0])
            pin.rotate([0.0, 0.0, 1.0], angle - math.pi / 2.0)
            return pin

        rows = int(count / 2)
        pins = []

        # Pins
        y_offset = size[1] / 2.0 + offset
        for i in range(rows):
            x_offset = pitch * (i - (rows - 1) / 2.0)
            pins.append(make_pin(x_offset, y_offset, math.pi, i + 1 + rows))
            pins.append(make_pin(-x_offset, -y_offset, 0.0, i + 1))

        return pins

    def generate(self, materials, resolutions, _, descriptor):
        body_size = primitives.hmils(descriptor['body']['size'])
        pin_height = body_size[2] / 2.0 + SOP.BODY_OFFSET_Z
        pin_shape = primitives.hmils(descriptor['pins']['shape'])

        body_slope = math.atan(2.0 * SOP.BAND_WIDTH / body_size[2])
        pin_offset = pin_shape[1] * math.sin(body_slope) / 2.0

        try:
            heatsink_size = primitives.hmils(descriptor['heatsink']['size'])
        except KeyError:
            heatsink_size = None

        box_meshes = primitives.make_sloped_box(
            size=body_size,
            chamfer=SOP.BODY_CHAMFER,
            slope=math.pi / 4.0,
            slope_height=body_size[2] / 5.0,
            edge_resolution=resolutions['edge'],
            line_resolution=resolutions['line'],
            band_size=SOP.BAND_WIDTH,
            band_offset=SOP.BAND_OFFSET,
            footing_size=heatsink_size,
            plane_resolution=resolutions['line']
        )

        meshes = []
        body_transform = model.Transform()
        body_transform.rotate([0.0, 0.0, 1.0], math.pi)
        body_transform.translate([0.0, 0.0, pin_height])

        try:
            body_mesh = box_meshes[0]
            heatsink_mesh = box_meshes[1]
        except TypeError:
            body_mesh = box_meshes
            heatsink_mesh = None

        pin_mesh = primitives.make_pin_mesh(
            pin_shape_size=pin_shape,
            pin_height=pin_height + pin_shape[1] * math.cos(body_slope) / 2.0,
            pin_length=primitives.hmils(descriptor['pins']['length']) + pin_offset,
            pin_slope=np.deg2rad(SOP.PIN_SLOPE),
            end_slope=body_slope,
            edge_resolution=resolutions['chamfer'],
            line_resolution=resolutions['line'],
            slope_resolution=resolutions['edge']
        )
        if 'SOP.Lead' in materials:
            pin_mesh.appearance().material = materials['SOP.Lead']

        pins = SOP.generate_package_pins(
            pattern=pin_mesh,
            count=descriptor['pins']['count'],
            size=body_size,
            offset=SOP.BAND_WIDTH - pin_offset,
            pitch=primitives.hmils(descriptor['pins']['pitch'])
        )
        meshes.extend(pins)

        if 'SOP.Plastic' in materials:
            body_mesh.appearance().material = materials['SOP.Plastic']
        body_mesh.apply(body_transform)
        body_mesh.rename('Body')
        meshes.append(body_mesh)

        if heatsink_mesh is not None:
            if 'SOP.Lead' in materials:
                heatsink_mesh.appearance().material = materials['SOP.Lead']
            heatsink_mesh.apply(body_transform)
            meshes.append(heatsink_mesh)

        return meshes


types = [SOP]
