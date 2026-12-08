"""Fork pt-BR: o português é o idioma padrão e é mantido completo.

Diferente dos outros idiomas secundários (que caem no inglês para as dicas
de provedores), o pt.json do fork traduz TODAS as chaves do en.json.
"""

import json
import re
import tomllib
import unittest
from pathlib import Path

from app.models import schema
from app.utils import utils

ROOT_DIR = Path(__file__).parent.parent.parent
I18N_DIR = ROOT_DIR / "webui" / "i18n"
FORMAT_PLACEHOLDER_PATTERN = re.compile(r"(?<!\{)\{([a-zA-Z_][a-zA-Z0-9_]*)\}(?!\})")
MARKDOWN_URL_PATTERN = re.compile(r"\[[^\]]+\]\((https?://[^)]+)\)")
PRINTF_PATTERN = re.compile(r"%[sd]")


def _translation(locale):
    data = json.loads((I18N_DIR / f"{locale}.json").read_text(encoding="utf-8"))
    return data["Translation"]


class TestPortugueseLocale(unittest.TestCase):
    def test_pt_has_exactly_the_english_keys(self):
        en_keys = set(_translation("en"))
        pt_keys = set(_translation("pt"))
        self.assertEqual(sorted(en_keys - pt_keys), [])
        self.assertEqual(sorted(pt_keys - en_keys), [])

    def test_pt_preserves_placeholders_and_links(self):
        en = _translation("en")
        pt = _translation("pt")
        for key, english in en.items():
            with self.subTest(key=key):
                self.assertEqual(
                    set(FORMAT_PLACEHOLDER_PATTERN.findall(pt[key])),
                    set(FORMAT_PLACEHOLDER_PATTERN.findall(english)),
                )
                self.assertEqual(
                    set(MARKDOWN_URL_PATTERN.findall(pt[key])),
                    set(MARKDOWN_URL_PATTERN.findall(english)),
                )
                self.assertEqual(
                    sorted(PRINTF_PATTERN.findall(pt[key])),
                    sorted(PRINTF_PATTERN.findall(english)),
                )

    def test_pt_pause_examples_use_supported_syntax(self):
        examples = re.findall(r"\[[^\]]*\]", _translation("pt")["Video Script Help"])
        pause_examples = [item for item in examples if utils.has_pause_tags(item)]
        self.assertTrue(pause_examples)
        for example in pause_examples:
            self.assertEqual(utils.remove_pause_tags(example).strip(), "")

    def test_ui_defaults_to_portuguese_without_saved_or_supported_browser_language(self):
        locales = utils.load_locales(str(I18N_DIR))
        for browser_locale in ("", None, "xx-YY"):
            with self.subTest(browser_locale=browser_locale):
                self.assertEqual(
                    utils.resolve_ui_language(
                        "", browser_locale, locales, default_language="pt"
                    ),
                    "pt",
                )
        # A escolha manual salva continua valendo.
        self.assertEqual(
            utils.resolve_ui_language("en", "pt-BR", locales, default_language="pt"),
            "en",
        )
        main_source = (ROOT_DIR / "webui" / "Main.py").read_text(encoding="utf-8")
        self.assertIn('default_language="pt"', main_source)

    def test_example_config_defaults_to_brazilian_portuguese(self):
        example = tomllib.loads(
            (ROOT_DIR / "config.example.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(example["ui"]["language"], "pt")
        self.assertEqual(example["ui"]["video_language"], "pt-BR")

    def test_video_defaults_are_brazilian_portuguese(self):
        self.assertEqual(schema.VideoParams(video_subject="x").video_language, "pt-BR")
        self.assertEqual(schema.DEFAULT_REQUEST_VOICE_NAME, "pt-BR-FranciscaNeural-Female")
        voices = json.loads(
            (ROOT_DIR / "app" / "services" / "data" / "azure_voices.json").read_text(
                encoding="utf-8"
            )
        )
        names = {f"{item['name']}-{item['gender']}" for item in voices}
        self.assertIn(schema.DEFAULT_REQUEST_VOICE_NAME, names)

    def test_default_subtitle_fonts_render_portuguese_accents(self):
        from PIL import ImageFont

        for font_name in ("STHeitiMedium.ttc", "MicrosoftYaHeiBold.ttc"):
            font = ImageFont.truetype(str(Path(utils.font_dir()) / font_name), 48)
            missing_glyph = bytes(font.getmask(""))
            for char in "ãõçéêôáíúàâÃÇÉÊÔÁÍÚÕ":
                with self.subTest(font=font_name, char=char):
                    self.assertNotEqual(bytes(font.getmask(char)), missing_glyph)


if __name__ == "__main__":
    unittest.main()
