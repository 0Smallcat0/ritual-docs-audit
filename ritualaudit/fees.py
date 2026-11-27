"""Fee formulas exactly as written in the docs (RITUAL units unless noted)."""
from .params import v


def text_fee(fresh_in, out, cached_in=0):
    """Inference Pricing, Text (llms-full:225-229)."""
    in_rate = v("text.input_per_m") / 1e6
    out_rate = v("text.output_per_m") / 1e6
    return (v("text.base_fee")
            + fresh_in * in_rate
            + cached_in * in_rate * v("text.cached_fraction")
            + out * out_rate)


def image_metered(pixels, steps):
    return max(pixels * v("image.px_rate"), v("image.floor")) * (steps / v("image.base_steps"))


def audio_metered(seconds):
    return max(seconds * v("audio.rate"), v("audio.floor"))


def video_metered(pixels, seconds, steps, fps):
    return (v("video.base") + pixels * seconds * v("video.rate")) \
        * (steps / v("video.base_steps")) * (fps / v("video.base_fps"))


def http_fee(in_bytes, out_bytes):
    """llms-full:484. 1 gwei = 1e-9 RITUAL (18 decimals, llms-full:43)."""
    return v("http.base_fee") + (in_bytes + out_bytes) * v("http.gwei_per_byte") * 1e-9


def scheduler_expiry_offset(num_calls, frequency, ttl):
    """Blocks from the first due block to the call's expiry: frequency*(numCalls-1)+ttl (llms-full:1403)."""
    return frequency * (num_calls - 1) + ttl


def residency_fee(blocks):
    """llms-full:1354: 1e13 wei per block, 1 RITUAL = 1e18 wei."""
    return blocks * v("sched.residency_wei_per_block") / 1e18
