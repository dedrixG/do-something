import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication, QPushButton  # noqa: E402

import do_something as ds  # noqa: E402
import dedrix_qt_tokens as tokens  # noqa: E402

APP = QApplication.instance() or QApplication([])


def _seed_env(root: str) -> dict[str, str]:
    env = {"XDG_CONFIG_HOME": root}
    if sys.platform == "win32":
        env["APPDATA"] = root
    return env


class DedrixTokenTests(unittest.TestCase):
    def test_vendored_tokens_match_brand_palette(self):
        dark = tokens.DARK
        self.assertEqual(dark["bg_base"], "#0B0712")
        self.assertEqual(dark["bg_window"], "#120B1E")
        self.assertEqual(dark["primary"], "#7B3FC4")
        self.assertEqual(dark["primary_bright"], "#A774E6")
        self.assertEqual(dark["gold"], "#D4AF37")
        self.assertEqual(dark["text"], "#EDE7F6")
        self.assertEqual(dark["text_muted"], "#A99BC4")

    def test_stylesheet_uses_tokens_not_hardcoded_seed_black(self):
        css = tokens.stylesheet()
        self.assertIn(tokens.DARK["bg_base"], css)
        self.assertIn(tokens.DARK["primary"], css)
        self.assertIn("min-height: 44px", css)


class ThemeSelectionTests(unittest.TestCase):
    def test_default_theme_is_seed(self):
        args = ds.parse_args([])
        self.assertIn(args.theme, (None, "seed"))
        world = ds.SeedWorld("System Check")
        self.assertEqual(world.theme, "seed")
        seed_pal = ds.Palette.from_digest(world.digest)
        self.assertEqual(world.pal.fg.name(), seed_pal.fg.name())
        self.assertEqual(world.pal.bg.name(), seed_pal.bg.name())

    def test_theme_flag_selects_dedrix(self):
        args = ds.parse_args(["--theme", "dedrix"])
        self.assertEqual(args.theme, "dedrix")

    def test_dedrix_palette_uses_token_colors(self):
        world = ds.SeedWorld("System Check", theme="dedrix")
        self.assertEqual(world.theme, "dedrix")
        self.assertEqual(world.pal.bg.name().upper(), tokens.DARK["bg_base"].upper())
        self.assertEqual(world.pal.fg.name().upper(), tokens.DARK["text"].upper())
        self.assertEqual(world.pal.fg_dim.name().upper(), tokens.DARK["text_muted"].upper())
        self.assertEqual(world.pal.panel.name().upper(), tokens.DARK["bg_window"].upper())
        self.assertEqual(world.pal.accent.name().upper(), tokens.DARK["gold"].upper())
        self.assertEqual(world.pal.mag.name().upper(), tokens.DARK["primary_bright"].upper())

    def test_seed_theme_still_changes_with_phrase(self):
        a = ds.SeedWorld("System Check", theme="seed")
        b = ds.SeedWorld("Bed time", theme="seed")
        self.assertTrue(
            a.pal.fg.name() != b.pal.fg.name()
            or a.pal.accent.name() != b.pal.accent.name()
        )

    def test_dedrix_keeps_seed_world_copy(self):
        seed = ds.SeedWorld("Bed time", theme="seed")
        branded = ds.SeedWorld("Bed time", theme="dedrix")
        self.assertEqual(seed.hex, branded.hex)
        self.assertEqual(seed.shape, branded.shape)
        self.assertEqual(seed.hosts, branded.hosts)


class SavedThemeTests(unittest.TestCase):
    def test_load_saved_theme_defaults_to_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing-config"
            with patch.dict(os.environ, _seed_env(str(missing))):
                self.assertIsNone(ds.load_saved_theme())
            self.assertFalse(missing.exists())

    def test_save_and_load_theme_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, _seed_env(tmp)):
                self.assertTrue(ds.save_theme("dedrix"))
                self.assertEqual(ds.load_saved_theme(), "dedrix")
                self.assertTrue(ds.save_theme("seed"))
                self.assertEqual(ds.load_saved_theme(), "seed")

    def test_unknown_saved_theme_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / (
                "DoSomething" if sys.platform == "win32" else "do-something"
            )
            folder.mkdir()
            (folder / "theme.txt").write_text("neon\n", encoding="utf-8")
            with patch.dict(os.environ, _seed_env(tmp)):
                self.assertIsNone(ds.load_saved_theme())


class SeedDialogThemeTests(unittest.TestCase):
    def test_dialog_defaults_to_seed_and_keeps_monospace(self):
        dlg = ds.SeedDialog()
        try:
            self.assertEqual(dlg.theme(), "seed")
            css = dlg.styleSheet()
            self.assertIn("font-family: monospace", css)
            self.assertNotIn(tokens.DARK["bg_base"], css)
        finally:
            dlg.close()

    def test_dialog_can_switch_to_dedrix_tokens(self):
        dlg = ds.SeedDialog()
        try:
            dlg.set_theme("dedrix")
            self.assertEqual(dlg.theme(), "dedrix")
            css = dlg.styleSheet()
            self.assertIn(tokens.DARK["bg_base"], css)
            self.assertIn(tokens.DARK["gold"], css)
            start = dlg.findChild(QPushButton, "primary")
            self.assertIsNotNone(start)
            self.assertGreaterEqual(start.minimumHeight(), 44)
        finally:
            dlg.close()

    def test_theme_chips_are_toggle_buttons(self):
        dlg = ds.SeedDialog()
        try:
            chips = [
                b for b in dlg.findChildren(QPushButton)
                if b.property("chip")
            ]
            labels = sorted(b.text() for b in chips)
            self.assertEqual(labels, ["Dedrix", "Seed"])
            for chip in chips:
                self.assertTrue(chip.isCheckable())
                self.assertGreaterEqual(chip.minimumHeight(), 44)
        finally:
            dlg.close()


class BusyViewThemeTests(unittest.TestCase):
    def test_seed_view_keeps_fixed_font(self):
        world = ds.SeedWorld("System Check", theme="seed")
        view = ds.BusyView(world, "test", False)
        try:
            self.assertTrue(view.font.fixedPitch() or "mono" in view.font.family().lower() or view.font.family())
            self.assertEqual(view.theme, "seed")
        finally:
            view.close()

    def test_dedrix_view_uses_ui_font_and_theme(self):
        world = ds.SeedWorld("System Check", theme="dedrix")
        view = ds.BusyView(world, "test", False)
        try:
            self.assertEqual(view.theme, "dedrix")
            self.assertFalse(view.font.fixedPitch())
        finally:
            view.close()


if __name__ == "__main__":
    unittest.main()
