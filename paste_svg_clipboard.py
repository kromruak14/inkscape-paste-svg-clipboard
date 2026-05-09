#!/usr/bin/env python
# -*- coding: utf-8 -*-

import inkex
import sys
import subprocess
import tempfile
import os

class PasteSVGFromClipboard(inkex.EffectExtension):

    def add_arguments(self, pars):
        pars.add_argument("--tab", default="main", help="Tab seleccionado")

    def effect(self):
        # Leer portapapeles
        try:
            if sys.platform == "win32":
                svg_text = subprocess.check_output(
                    ['powershell', '-Command', 'Get-Clipboard'], 
                    encoding='utf-8', errors='ignore'
                )
            elif sys.platform == "darwin":
                svg_text = subprocess.check_output(['pbpaste'], encoding='utf-8', errors='ignore')
            else:  # Linux
                try:
                    svg_text = subprocess.check_output(['xclip', '-selection', 'clipboard', '-o'], encoding='utf-8', errors='ignore')
                except FileNotFoundError:
                    svg_text = subprocess.check_output(['xsel', '--clipboard', '--output'], encoding='utf-8', errors='ignore')
        except Exception as e:
            inkex.utils.errormsg(f"❌ Error al leer portapapeles:\n{e}")
            return

        svg_text = svg_text.strip()

        if '<svg' not in svg_text:
            inkex.utils.errormsg("⚠️ No se detectó código SVG en el portapapeles.\nCopia todo el código completo.")
            return

        # Extraer solo la parte del SVG
        start = svg_text.find('<svg')
        if start != -1:
            svg_text = svg_text[start:]

        # Pegar el SVG
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False, encoding='utf-8') as tmp:
                tmp.write(svg_text)
                tmp_path = tmp.name

            doc = inkex.load_svg(tmp_path)
            root = doc.getroot()

            group = inkex.Group()
            self.svg.add(group)

            for child in list(root):
                if child.tag is not None:
                    group.add(child)

            os.unlink(tmp_path)

        except Exception as e:
            inkex.utils.errormsg(f"❌ Error al procesar el SVG:\n{e}")

if __name__ == '__main__':
    PasteSVGFromClipboard().run()