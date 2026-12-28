"""Build-time video frame extractor, watermark remover, and WebP sprite builder."""

from __future__ import annotations

import argparse
import ctypes
import io
import json
import math
import pathlib
import uuid

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = REPO_ROOT / "assets" / "tie_adjust"
MAX_ASSET_BYTES = 1_258_291

_MF_VERSION = 0x00020070
_MF_SOURCE_READER_FIRST_VIDEO_STREAM = 0xFFFFFFFC
_MF_SOURCE_READERF_ENDOFSTREAM = 0x00000002


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", ctypes.c_uint32),
        ("Data2", ctypes.c_uint16),
        ("Data3", ctypes.c_uint16),
        ("Data4", ctypes.c_uint8 * 8),
    ]

    @classmethod
    def from_str(cls, text: str) -> "_GUID":
        parsed = uuid.UUID(text)
        return cls(
            parsed.fields[0],
            parsed.fields[1],
            parsed.fields[2],
            (ctypes.c_uint8 * 8)(*parsed.bytes[8:]),
        )


def _vcall(obj: ctypes.c_void_p, slot: int, restype, *argtypes):
    vtbl = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    fn = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vtbl[slot])
    return lambda *args: fn(obj, *args)


def _com_release(obj: ctypes.c_void_p | None) -> None:
    if obj and obj.value:
        _vcall(obj, 2, ctypes.c_ulong)()


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def remove_corner_watermark_and_vignette(
    image: Image.Image,
    border_rgb: tuple[int, int, int] = (15, 23, 42),
) -> Image.Image:
    """Patch bottom-right corner watermark along vertical stripes and vignette edges to border_rgb."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32).copy()
    h, w, _ = rgb.shape

    # Patch the Gemini corner sparkle (located around 85.5%..96% X, 76%..92% Y)
    # by copying clean vertical pinstripe columns from directly above so stripes align seamlessly.
    wm_x0 = max(16, int(round(w * 0.85)))
    wm_y0 = max(16, int(round(h * 0.74)))
    patch_h = h - wm_y0
    src_y0 = max(0, wm_y0 - patch_h)
    available_h = wm_y0 - src_y0
    if available_h >= 4:
        sample = rgb[src_y0:wm_y0, wm_x0:w]
        reps = math.ceil(patch_h / available_h)
        tiled = np.tile(sample, (reps, 1, 1))[:patch_h]
        feather_y = min(14, patch_h)
        feather_x = min(14, w - wm_x0)
        mask_patch = np.ones((patch_h, w - wm_x0), dtype=np.float32)
        mask_patch[:feather_y, :] *= np.linspace(0.0, 1.0, feather_y, dtype=np.float32)[:, None]
        mask_patch[:, :feather_x] *= np.linspace(0.0, 1.0, feather_x, dtype=np.float32)[None, :]
        m3 = mask_patch[:, :, None]
        rgb[wm_y0:h, wm_x0:w] = rgb[wm_y0:h, wm_x0:w] * (1.0 - m3) + tiled * m3

    # Smooth edge feathering so perimeter pixels and warm outer corners blend borderlessly into border_rgb.
    xs = np.abs((np.arange(w, dtype=np.float32) - (w - 1) / 2.0) / max((w - 1) / 2.0, 1.0))
    ys = np.abs((np.arange(h, dtype=np.float32) - (h - 1) / 2.0) / max((h - 1) / 2.0, 1.0))
    nx = xs[None, :]
    ny = ys[:, None]
    edge_blend = np.maximum(_smoothstep(0.66, 1.0, nx), _smoothstep(0.74, 1.0, ny))
    radial = np.sqrt((nx * 0.96) ** 2 + (ny * 0.88) ** 2)
    mask = np.clip(np.maximum(edge_blend, _smoothstep(0.80, 1.10, radial)), 0.0, 1.0)[:, :, None]

    target = np.array(border_rgb, dtype=np.float32)[None, None, :]
    blended = np.clip(np.rint(rgb * (1.0 - mask) + target * mask), 0, 255).astype(np.uint8)
    return Image.fromarray(blended, mode="RGB")


def build_tie_sprite_sheet(
    frames: list[Image.Image],
    cols: int = 5,
    frame_width: int = 560,
) -> tuple[Image.Image, dict]:
    """Pack resized frames row-major into a single RGB sprite sheet and metadata dict."""
    if not frames:
        raise ValueError("frames must not be empty")
    if cols <= 0 or frame_width <= 0:
        raise ValueError("cols and frame_width must be positive")

    src_w, src_h = frames[0].size
    frame_height = max(1, round(src_h * (frame_width / src_w)))
    rows = math.ceil(len(frames) / cols)
    sprite_width = cols * frame_width
    sprite_height = rows * frame_height

    sprite = Image.new("RGB", (sprite_width, sprite_height), (15, 23, 42))
    resampling = getattr(Image, "Resampling", Image).LANCZOS
    for idx, frame in enumerate(frames):
        resized = frame.convert("RGB").resize((frame_width, frame_height), resampling)
        row, col = divmod(idx, cols)
        sprite.paste(resized, (col * frame_width, row * frame_height))

    meta = {
        "frame_count": len(frames),
        "cols": cols,
        "rows": rows,
        "frame_width": frame_width,
        "frame_height": frame_height,
        "sprite_width": sprite_width,
        "sprite_height": sprite_height,
    }
    return sprite, meta


def sample_video_frames_via_mf(
    video_path: pathlib.Path,
    timestamps: list[float],
    max_width: int = 720,
) -> tuple[float, list[Image.Image]]:
    """Decode sequential RGB32 frames via Windows Media Foundation and sample closest timestamps."""
    if not timestamps:
        raise ValueError("timestamps must not be empty")

    mfplat = ctypes.WinDLL("mfplat")
    mfreadwrite = ctypes.WinDLL("mfreadwrite")
    hr = mfplat.MFStartup(_MF_VERSION, 0)
    if hr != 0:
        raise RuntimeError(f"MFStartup failed: {hex(hr & 0xFFFFFFFF)}")

    k_enable_vp = _GUID.from_str("fb394f3d-ccf1-42ee-bbb3-f9b845d5681d")
    k_major_type = _GUID.from_str("48eba18e-f8c9-4687-bf11-0a74c9f96a8f")
    k_video = _GUID.from_str("73646976-0000-0010-8000-00aa00389b71")
    k_subtype = _GUID.from_str("f7e34c9a-42e8-4714-b74b-cb29d72c35e5")
    k_rgb32 = _GUID.from_str("00000016-0000-0010-8000-00aa00389b71")
    k_frame_size = _GUID.from_str("1652c33d-d6b2-4012-b834-72030849a37d")

    attrs = ctypes.c_void_p()
    reader = ctypes.c_void_p()
    req_type = ctypes.c_void_p()
    cur_type = ctypes.c_void_p()
    resampling = getattr(Image, "Resampling", Image).LANCZOS

    try:
        assert mfplat.MFCreateAttributes(ctypes.byref(attrs), 1) == 0
        assert (
            _vcall(attrs, 21, ctypes.c_long, ctypes.POINTER(_GUID), ctypes.c_uint32)(
                ctypes.byref(k_enable_vp), 1
            )
            == 0
        )

        hr = mfreadwrite.MFCreateSourceReaderFromURL(
            str(pathlib.Path(video_path).resolve()),
            attrs,
            ctypes.byref(reader),
        )
        if hr != 0:
            raise RuntimeError(f"MFCreateSourceReaderFromURL failed: {hex(hr & 0xFFFFFFFF)}")

        assert mfplat.MFCreateMediaType(ctypes.byref(req_type)) == 0
        assert (
            _vcall(req_type, 24, ctypes.c_long, ctypes.POINTER(_GUID), ctypes.POINTER(_GUID))(
                ctypes.byref(k_major_type), ctypes.byref(k_video)
            )
            == 0
        )
        assert (
            _vcall(req_type, 24, ctypes.c_long, ctypes.POINTER(_GUID), ctypes.POINTER(_GUID))(
                ctypes.byref(k_subtype), ctypes.byref(k_rgb32)
            )
            == 0
        )
        hr = _vcall(
            reader, 7, ctypes.c_long, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p
        )(_MF_SOURCE_READER_FIRST_VIDEO_STREAM, None, req_type)
        if hr != 0:
            raise RuntimeError(f"SetCurrentMediaType failed: {hex(hr & 0xFFFFFFFF)}")

        assert (
            _vcall(reader, 6, ctypes.c_long, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p))(
                _MF_SOURCE_READER_FIRST_VIDEO_STREAM, ctypes.byref(cur_type)
            )
            == 0
        )
        packed_size = ctypes.c_uint64()
        assert (
            _vcall(cur_type, 8, ctypes.c_long, ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_uint64))(
                ctypes.byref(k_frame_size), ctypes.byref(packed_size)
            )
            == 0
        )
        src_w = packed_size.value >> 32
        src_h = packed_size.value & 0xFFFFFFFF

        decoded_frames: list[tuple[float, Image.Image]] = []
        max_ts = max(timestamps)
        read_sample = _vcall(
            reader,
            9,
            ctypes.c_long,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_int64),
            ctypes.POINTER(ctypes.c_void_p),
        )

        last_t = 0.0
        while True:
            actual_idx = ctypes.c_uint32()
            flags = ctypes.c_uint32()
            pts_100ns = ctypes.c_int64()
            sample = ctypes.c_void_p()
            hr = read_sample(
                _MF_SOURCE_READER_FIRST_VIDEO_STREAM,
                0,
                ctypes.byref(actual_idx),
                ctypes.byref(flags),
                ctypes.byref(pts_100ns),
                ctypes.byref(sample),
            )
            if hr != 0:
                raise RuntimeError(f"ReadSample failed: {hex(hr & 0xFFFFFFFF)}")

            try:
                if sample.value:
                    t_sec = pts_100ns.value / 10_000_000.0
                    last_t = t_sec
                    buf = ctypes.c_void_p()
                    assert _vcall(sample, 41, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(ctypes.byref(buf)) == 0
                    try:
                        data_ptr = ctypes.POINTER(ctypes.c_ubyte)()
                        max_len = ctypes.c_uint32()
                        cur_len = ctypes.c_uint32()
                        assert (
                            _vcall(
                                buf,
                                3,
                                ctypes.c_long,
                                ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)),
                                ctypes.POINTER(ctypes.c_uint32),
                                ctypes.POINTER(ctypes.c_uint32),
                            )(ctypes.byref(data_ptr), ctypes.byref(max_len), ctypes.byref(cur_len))
                            == 0
                        )
                        try:
                            raw = ctypes.string_at(data_ptr, cur_len.value)
                        finally:
                            _vcall(buf, 4, ctypes.c_long)()
                    finally:
                        _com_release(buf)

                    expected_bytes = src_w * src_h * 4
                    if len(raw) >= expected_bytes:
                        bgra = np.frombuffer(raw[:expected_bytes], dtype=np.uint8).reshape((src_h, src_w, 4))
                        rgb = bgra[:, :, [2, 1, 0]]
                        img = Image.fromarray(rgb, mode="RGB")
                        if src_w > max_width:
                            scaled_h = max(1, round(src_h * (max_width / src_w)))
                            img = img.resize((max_width, scaled_h), resampling)
                        decoded_frames.append((t_sec, img))
            finally:
                _com_release(sample)

            if (flags.value & _MF_SOURCE_READERF_ENDOFSTREAM) != 0:
                break
            if last_t > max_ts + 0.25 and len(decoded_frames) >= len(timestamps):
                break

        if not decoded_frames:
            raise RuntimeError("No video frames decoded from source MP4")

        picked: list[Image.Image] = []
        for target_t in timestamps:
            closest = min(decoded_frames, key=lambda pair: abs(pair[0] - target_t))
            picked.append(closest[1].copy())
        return max(last_t, decoded_frames[-1][0]), picked
    finally:
        _com_release(cur_type)
        _com_release(req_type)
        _com_release(reader)
        _com_release(attrs)
        mfplat.MFShutdown()


def save_contact_sheet(
    frames: list[Image.Image],
    timestamps: list[float],
    output_path: pathlib.Path,
    cols: int = 5,
    thumb_width: int = 320,
) -> pathlib.Path:
    """Save a labeled contact sheet to output_path for visual inspection."""
    sheet, meta = build_tie_sprite_sheet(frames, cols=cols, frame_width=thumb_width)
    draw = ImageDraw.Draw(sheet)
    fw, fh = meta["frame_width"], meta["frame_height"]
    for idx, ts in enumerate(timestamps):
        row, col = divmod(idx, cols)
        x, y = col * fw + 8, row * fh + 8
        label = f"#{idx} {ts:.2f}s"
        draw.rectangle([x - 3, y - 2, x + len(label) * 7 + 4, y + 14], fill=(15, 23, 42))
        draw.text((x, y), label, fill=(249, 115, 22))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_path, format="PNG")
    return output_path


def build_tie_action_timestamps(
    frame_count: int = 20,
    start_sec: float = 0.56,
    end_sec: float = 3.15,
) -> list[float]:
    """Build eased timestamps spanning dense hand rise through peak two-hand knot adjust."""
    if frame_count < 4 or end_sec - start_sec <= 0.6:
        return np.linspace(start_sec, end_sec, frame_count).tolist()
    rise_end = min(start_sec + 0.50, start_sec + (end_sec - start_sec) * 0.4)
    rise_count = max(2, round(frame_count * 0.5))
    adjust_count = frame_count - rise_count
    rise = np.linspace(start_sec, rise_end, rise_count, endpoint=False)
    adjust = np.linspace(rise_end + 0.06, end_sec, adjust_count)
    return np.concatenate([rise, adjust]).tolist()


def extract_and_build_assets(
    video_path: pathlib.Path,
    output_dir: pathlib.Path = DEFAULT_OUTPUT_DIR,
    start_sec: float = 0.56,
    end_sec: float = 3.15,
    frame_count: int = 20,
    cols: int = 5,
    frame_width: int = 560,
    contact_sheet_path: pathlib.Path | None = None,
) -> dict:
    """Sample, clean, vignette, and save runtime sprite.webp + meta.json under output_dir."""
    timestamps = build_tie_action_timestamps(frame_count, start_sec=start_sec, end_sec=end_sec)
    duration, raw_frames = sample_video_frames_via_mf(video_path, timestamps)
    cleaned_frames = [remove_corner_watermark_and_vignette(frame) for frame in raw_frames]

    if contact_sheet_path is not None:
        save_contact_sheet(cleaned_frames, timestamps, contact_sheet_path, cols=cols)

    output_dir.mkdir(parents=True, exist_ok=True)
    sprite_path = output_dir / "sprite.webp"
    meta_path = output_dir / "meta.json"

    for width in (frame_width, 500, 440):
        sprite, meta = build_tie_sprite_sheet(cleaned_frames, cols=cols, frame_width=width)
        for quality in (78, 72, 66, 60):
            buf = io.BytesIO()
            sprite.save(buf, format="WEBP", quality=quality, method=6)
            if buf.tell() <= MAX_ASSET_BYTES - 512:
                sprite_path.write_bytes(buf.getvalue())
                meta["duration_sec"] = round(duration, 2)
                meta["start_sec"] = round(timestamps[0], 2)
                meta["end_sec"] = round(timestamps[-1], 2)
                meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
                return meta

    raise RuntimeError("Could not compress tie sprite sheet within size budget")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract scroll-scrubbed tie sprite assets.")
    parser.add_argument("video", type=pathlib.Path)
    parser.add_argument("--out-dir", type=pathlib.Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--start", type=float, default=0.56)
    parser.add_argument("--end", type=float, default=3.15)
    parser.add_argument("--frames", type=int, default=20)
    parser.add_argument("--contact-sheet", type=pathlib.Path, default=None)
    args = parser.parse_args()
    meta = extract_and_build_assets(
        video_path=args.video,
        output_dir=args.out_dir,
        start_sec=args.start,
        end_sec=args.end,
        frame_count=args.frames,
        contact_sheet_path=args.contact_sheet,
    )
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
