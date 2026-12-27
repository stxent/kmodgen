#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# sop.py
# Copyright (C) 2016 xent
# Project is distributed under the terms of the GNU General Public License v3.0

import numpy as np

import exporter
import primitives


class SOP(exporter.Footprint):

    def __init__(self, spec, descriptor):
        super().__init__(name=descriptor['title'], description=SOP.describe(descriptor), spec=spec)

        try:
            self.heatsink_size = np.array(descriptor['heatsink']['size'])
        except KeyError:
            self.heatsink_size = None

        try:
            self.pad_size = np.array(descriptor['pads']['regularPadSize'])
        except KeyError:
            self.pad_size = np.array(descriptor['pads']['size'])

        try:
            self.side_pad_size = np.array(descriptor['pads']['sidePadSize'])
        except KeyError:
            self.side_pad_size = self.pad_size

        self.body_size = np.array(descriptor['body']['size'])
        self.rows = descriptor['pins']['count'] // 2
        self.margin = descriptor['pads']['margin']
        self.pitch = descriptor['pins']['pitch']
        self.side_pitch = self.pitch + (self.side_pad_size[0] - self.pad_size[0]) / 2.0
        self.title = '{:s}-{:d}'.format(
            descriptor['package']['subtype'], descriptor['pins']['count']
        )

    def pad(self, position, count):
        return self.side_pad_size if position in (0, count - 1) else self.pad_size

    def spacing(self, position, count):
        res = 0.0
        if position > 0:
            res += self.pitch * (position - 1)
        if position >= 1:
            res += self.side_pitch
        if position == count - 1:
            res += self.side_pitch - self.pitch
        return res

    def generate(self):
        silkscreen, pads = [], []
        silkscreen.append(exporter.Label(self.title, (0.0, 0.0), self.thickness, self.font))

        # Horizontal offset to the first pin
        first_pin_offset = float(self.rows - 3) * self.pitch / 2.0 + self.side_pitch

        # Body outline
        outline_margin = np.array([0.0, (self.margin - self.gap) * 2.0 - self.thickness, 0.0])
        outline_size = np.minimum(self.body_size, self.body_size + outline_margin)
        top_corner = outline_size / 2.0
        silkscreen.append(exporter.Rect(top_corner, -top_corner, self.thickness))

        # Outer first pin mark
        dot_mark_position = np.array([
            -(first_pin_offset + self.side_pad_size[0] / 2.0 + self.gap + self.thickness),
            (self.body_size[1] + self.pad_size[1]) / 2.0 + self.margin
        ]) # yapf: disable
        silkscreen.append(
            exporter.Circle(dot_mark_position, self.thickness / 2.0, self.thickness, True)
        )

        # Inner first pin mark
        tri_mark_offset = 1.0
        tri_mark_points = [
            np.array([-top_corner[0], top_corner[1] - tri_mark_offset]),
            np.array([-top_corner[0], top_corner[1]]),
            np.array([-top_corner[0] + tri_mark_offset, top_corner[1]])
        ]
        silkscreen.append(
            exporter.Poly(tri_mark_points, self.thickness, True, exporter.Layer.SILK_FRONT)
        )

        # Horizontal pads
        y_offset = (self.body_size[1] + self.pad_size[1]) / 2.0 + self.margin
        for i in range(self.rows):
            x_offset = self.spacing(i, self.rows) - first_pin_offset
            pads.append(
                exporter.SmdPad(
                    str(i + 1), self.pad(i, self.rows),
                    np.array([x_offset, y_offset])
                )
            ) # yapf: disable
            pads.append(
                exporter.SmdPad(
                    str(i + 1 + self.rows), self.pad(i, self.rows),
                    np.array([-x_offset, -y_offset])
                )
            ) # yapf: disable

        # Central pad
        if self.heatsink_size is not None:
            pads.append(exporter.SmdPad(str(self.rows * 2 + 1), self.heatsink_size, (0.0, 0.0)))

        pads.sort(key=lambda x: int(x.text))
        return silkscreen + pads

    @staticmethod
    def describe(descriptor):
        if 'description' in descriptor:
            return descriptor['description']

        width_str = primitives.round1f(descriptor['body']['size'][0])
        pitch_str = primitives.round2f(descriptor['pins']['pitch'])

        try:
            heatsink_str = [primitives.round1f(x) for x in descriptor['heatsink']['size'][:2]]
        except KeyError:
            heatsink_str = None

        output = '{:d} leads, body width {:s} mm, pitch {:s} mm'.format(
            descriptor['pins']['count'], width_str, pitch_str
        )
        if heatsink_str is not None:
            output += ', exposed pad {:s}x{:s} mm'.format(heatsink_str[1], heatsink_str[0])
        return output


types = [SOP]
