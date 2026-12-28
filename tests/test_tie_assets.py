import json
import pathlib
import unittest
import numpy as np
from PIL import Image
from scripts import extract_tie_frames


class TestTieAssets(unittest.TestCase):
    def test_remove_corner_watermark_and_vignette_blends_to_slate(self):
        img = Image.new("RGB", (640, 360), (45, 45, 48))
        for x in range(555, 625):
            for y in range(280, 345):
                img.putpixel((x, y), (255, 255, 255))
        cleaned = extract_tie_frames.remove_corner_watermark_and_vignette(img)
        self.assertEqual(cleaned.size, (640, 360))
        self.assertEqual(cleaned.getpixel((0, 180)), (15, 23, 42))
        self.assertEqual(cleaned.getpixel((320, 0)), (15, 23, 42))
        self.assertLess(max(cleaned.getpixel((580, 305))), 90)
        self.assertLess(max(cleaned.getpixel((612, 338))), 90)

    def test_build_tie_sprite_sheet_arranges_frames_with_valid_metadata(self):
        frames = [Image.new("RGB", (640, 360), (i * 10, 20, 40)) for i in range(20)]
        sprite, meta = extract_tie_frames.build_tie_sprite_sheet(frames, cols=5, frame_width=560)
        self.assertEqual(meta["frame_count"], 20)
        self.assertEqual(meta["cols"], 5)
        self.assertEqual(meta["rows"], 4)
        self.assertEqual(meta["frame_width"], 560)
        self.assertEqual(meta["frame_height"], 315)
        self.assertEqual(sprite.size, (2800, 1260))

    def test_generated_tie_assets_meet_size_and_frame_budget(self):
        asset_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "tie_adjust"
        sprite_path = asset_dir / "sprite.webp"
        meta_path = asset_dir / "meta.json"
        self.assertTrue(sprite_path.exists())
        self.assertTrue(meta_path.exists())
        self.assertLessEqual(sprite_path.stat().st_size + meta_path.stat().st_size, 1_258_291)
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(meta["frame_count"], 16)
        with Image.open(sprite_path) as sprite:
            self.assertEqual(sprite.size, (meta["sprite_width"], meta["sprite_height"]))
            fw, fh = meta["frame_width"], meta["frame_height"]
            cols = meta["cols"]
            def crop_frame(idx: int) -> bytes:
                r, c = divmod(idx, cols)
                return sprite.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh)).tobytes()
            f0 = crop_frame(0)
            f_mid = crop_frame(meta["frame_count"] // 2)
            f_last = crop_frame(meta["frame_count"] - 1)
            self.assertNotEqual(f0, f_mid)
            self.assertNotEqual(f0, f_last)

    def test_final_frame_preserves_both_hands_on_tie(self):
        asset_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "tie_adjust"
        meta = json.loads((asset_dir / "meta.json").read_text(encoding="utf-8"))
        fw, fh = meta["frame_width"], meta["frame_height"]
        cols = meta["cols"]
        x0, x1 = int(fw * 0.18), int(fw * 0.45)
        y0, y1 = int(fh * 0.48), int(fh * 0.94)
        with Image.open(asset_dir / "sprite.webp") as sprite:
            skin_counts = []
            for idx in range(meta["frame_count"]):
                r, c = divmod(idx, cols)
                tile = np.asarray(
                    sprite.crop((c * fw + x0, r * fh + y0, c * fw + x1, r * fh + y1)).convert("RGB"),
                    dtype=np.int16,
                )
                mask = (tile[:, :, 0] > 105) & ((tile[:, :, 0] - tile[:, :, 1]) > 15) & ((tile[:, :, 0] - tile[:, :, 2]) > 28)
                skin_counts.append(int(mask.sum()))
        self.assertLess(skin_counts[0], 500)
        peak = max(skin_counts)
        self.assertGreater(peak, 3000)
        self.assertGreaterEqual(skin_counts[-1], int(peak * 0.60))
