#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# headers.py
# Copyright (C) 2015 xent
# Project is distributed under the terms of the GNU General Public License v3.0

import copy
import math
import re

import primitives
from wrlconv import model


def lookup(mesh_list, mesh_name):
    for entry in mesh_list:
        if re.search(mesh_name, entry.ident, re.S) is not None:
            return entry
    raise KeyError()


class PinHeader:

    def __init__(self, material='PinHeader'):
        self.material = material

    def generate_header_body(self, materials, model_body, model_edge, model_pin, body_transform,
                             count, pitch, name):
        shift = pitch / 2.0 if count[1] > 1 else 0.0

        body = model.Mesh(name='{:s}_{:d}Body'.format(name, count[0] * count[1]))
        body.visual_appearance = model_body.appearance()

        pins = []
        for i in range(count[0]):
            if i == 0:
                segment = copy.deepcopy(model_edge)
                segment.rotate([0.0, 0.0, 1.0], math.pi)
            elif i == count[0] - 1:
                segment = copy.deepcopy(model_edge)
                segment.rotate([0.0, 0.0, 1.0], 0.0)
            else:
                segment = copy.deepcopy(model_body)
            segment.translate([float(i) * pitch, shift, 0.0])
            body.append(segment)

            pin = model.Mesh(
                parent=model_pin,
                name='{:s}_{:d}Pin{:d}'.format(name, count[0] * count[1], (i + 1))
            )
            pin.translate([float(i) * pitch, shift, 0.001])
            if f'{self.material}.Lead' in materials:
                pin.appearance().material = materials[f'{self.material}.Lead']
            pins.append(pin)

        body.transform = copy.deepcopy(body_transform)
        body.translate([0.0, 0.0, 0.001])
        body.optimize()
        if f'{self.material}.Plastic' in materials:
            body.appearance().material = materials[f'{self.material}.Plastic']

        return [body] + pins

    def generate(self, materials, _, templates, descriptor):
        transform = model.Transform()
        pitch200 = math.isclose(descriptor['pins']['pitch'], 2.0, rel_tol=0.001)
        pitch254 = math.isclose(descriptor['pins']['pitch'], 2.54, rel_tol=0.001)

        if not pitch200 and not pitch254:
            raise ValueError()

        if descriptor['pins']['rows'] == 1:
            if pitch200:
                object_names = ['PatPLS2Body', 'PatPLS2EdgeBody', 'PatPLS2Pin']
            elif pitch254:
                object_names = ['PatPLSBody', 'PatPLSEdgeBody', 'PatPLSPin']
        elif descriptor['pins']['rows'] == 2:
            if pitch200:
                object_names = ['PatPLD2Body', 'PatPLD2EdgeBody', 'PatPLD2Pin']
            elif pitch254:
                object_names = ['PatPLDBody', 'PatPLDEdgeBody', 'PatPLDPin']
        else:
            raise ValueError()

        reference_object = [lookup(templates, name).parent for name in object_names]

        return self.generate_header_body(
            materials, reference_object[0], reference_object[1], reference_object[2], transform,
            (descriptor['pins']['columns'], descriptor['pins']['rows']),
            primitives.hmils(descriptor['pins']['pitch']), descriptor['title']
        )


class Jumper(PinHeader):

    def __init__(self):
        super().__init__('Jumper')

    def generate(self, materials, resolutions, templates, descriptor):
        objects = PinHeader.generate(self, materials, resolutions, templates, descriptor)

        pitch200 = math.isclose(descriptor['pins']['pitch'], 2.0, rel_tol=0.001)
        pitch254 = math.isclose(descriptor['pins']['pitch'], 2.54, rel_tol=0.001)

        if pitch200:
            body = lookup(templates, 'PatPLS2Jumper').parent
        elif pitch254:
            body = lookup(templates, 'PatPLSJumper').parent
        else:
            raise ValueError()

        return objects + [body]


class AngularPinHeader(PinHeader):

    def __init__(self):
        super().__init__('AngularPinHeader')

    def generate(self, materials, _, templates, descriptor):
        transform = model.Transform()
        pitch200 = math.isclose(descriptor['pins']['pitch'], 2.0, rel_tol=0.001)
        pitch254 = math.isclose(descriptor['pins']['pitch'], 2.54, rel_tol=0.001)

        if pitch200:
            transform.translate([0.0, -0.391, 0.3937])
            transform.rotate([1.0, 0.0, 0.0], math.pi / 2.0)
        elif pitch254:
            transform.translate([0.0, -0.557, 0.5])
            transform.rotate([1.0, 0.0, 0.0], math.pi / 2.0)
        else:
            raise ValueError()

        if descriptor['pins']['rows'] == 1:
            if pitch200:
                object_names = ['PatPLS2Body', 'PatPLS2EdgeBody', 'PatPLS2RPin']
            elif pitch254:
                object_names = ['PatPLSBody', 'PatPLSEdgeBody', 'PatPLSRPin']
        elif descriptor['pins']['rows'] == 2:
            if pitch200:
                object_names = ['PatPLD2Body', 'PatPLD2EdgeBody', 'PatPLD2RPin']
            elif pitch254:
                object_names = ['PatPLDBody', 'PatPLDEdgeBody', 'PatPLDRPin']
        else:
            raise ValueError()

        reference_object = [lookup(templates, name).parent for name in object_names]

        return self.generate_header_body(
            materials, reference_object[0], reference_object[1], reference_object[2], transform,
            (descriptor['pins']['columns'], descriptor['pins']['rows']),
            primitives.hmils(descriptor['pins']['pitch']), descriptor['title']
        )


class BoxHeader:

    @staticmethod
    def generate_header_body(materials, model_body, model_pin, count, length, pitch, name):
        default_width = primitives.hmils(20.34)
        delta = (length - default_width) / 2.0

        left_part, right_part = model.Transform(), model.Transform()
        left_part.translate([-delta, 0.0, 0.0])
        right_part.translate([delta, 0.0, 0.0])
        transforms = {1: left_part, 2: right_part}
        body = copy.deepcopy(model_body)
        body.apply_transform(transforms)
        body.translate([delta, pitch / 2.0, 0.001])
        if 'BoxHeader.Plastic' in materials:
            body.appearance().material = materials['BoxHeader.Plastic']

        pins = []
        for i in range(count[0]):
            pin = model.Mesh(
                parent=model_pin,
                name='{:s}_{:d}Pin{:d}'.format(name, count[0] * count[1], (i + 1))
            )
            pin.translate([float(i) * pitch, pitch / 2.0, 0.001])
            if 'BoxHeader.Lead' in materials:
                pin.appearance().material = materials['BoxHeader.Lead']
            pins.append(pin)

        return [body] + pins

    def generate(self, materials, _, templates, descriptor):
        if descriptor['pins']['rows'] != 2:
            raise ValueError()
        if not math.isclose(descriptor['pins']['pitch'], 2.54, rel_tol=0.001):
            raise ValueError()

        bh_body = lookup(templates, 'PatBHBody').parent
        bh_pin = lookup(templates, 'PatBHPin').parent

        # Modified BH models
        regions = [
            ((0.7, 3.0, 4.0), (-2.5, -3.0, -0.5), 1),
            ((6.5, 3.0, 4.0), ( 4.5, -3.0, -0.5), 2)
        ] # yapf: disable

        bh_attributed_body = model.AttributedMesh(name='PatBHAttributed', regions=regions)
        bh_attributed_body.append(bh_body)
        bh_attributed_body.visual_appearance = bh_body.appearance()

        return BoxHeader.generate_header_body(
            materials, bh_attributed_body, bh_pin,
            (descriptor['pins']['columns'], descriptor['pins']['rows']),
            primitives.hmils(descriptor['body']['size'][0]),
            primitives.hmils(descriptor['pins']['pitch']), descriptor['title']
        )


types = [
    AngularPinHeader,
    BoxHeader,
    Jumper,
    PinHeader
] # yapf: disable
