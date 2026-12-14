"""Local movie assembly: Japanese pictures (copied, never re-encoded) with the English sound."""
from fractions import Fraction
import zlib
import av
import numpy as np

RATE = 48000

def pcm(file):
    with av.open(str(file)) as source:
        track = source.streams.audio[0].codec_context
        if track.sample_rate != RATE or track.channels != 2 or track.format.name != "s16":
            raise ValueError("Expected stereo 48 kHz signed 16-bit audio")
        return np.concatenate([f.to_ndarray().reshape(-1, 2) for f in source.decode(audio=0)])

def surround(file):
    """The 5.1 track of a disc movie, without the decoder's volume compression: L R C LFE Ls Rs."""
    decoder = av.CodecContext.create("ac3", "r")
    decoder.options = {"drc_scale": "0"}
    parts = []
    with av.open(str(file)) as source:
        track = next(s for s in source.streams.audio if s.codec_context.name == "ac3")
        for packet in source.demux(track):
            if packet.size:
                parts += decoder.decode(av.Packet(bytes(packet)))
    return np.concatenate([p.to_ndarray().T for p in parts]).astype(float) * 32768

# Positions are seconds of the movie. The stereo track was mixed from the surround track with these
# offsets (samples) and levels, measured on both discs.
START, END = 21.60, 34.95
US_VOICE, JP_EFFECTS = -1264, -1194
VOICE_LEVEL = 0.75
FRONT, REAR = 0.77, (1.65, 0.95)
JP_SPEECH = ((23.75, 24.95), (26.35, 27.15), (30.55, 33.30))     # bed from the surround track here
US_SPEECH = ((23.96, 24.88), (26.40, 27.25), (30.25, 34.95))     # English voice over the bed
FADE = 0.03
ORB_ONLY, ORB_END = ((23.78, 23.95), (25.00, 26.30)), 28.0       # the US orb's hiss without a voice

def gate(times, spans):
    out = np.zeros(len(times))
    for a, b in spans:
        out = np.maximum(out, np.clip((times - a) / FADE, 0, 1) * np.clip((b - times) / FADE, 0, 1))
    return (np.sin(out * np.pi / 2) ** 2)[:, None]

def pistol_sound(us, jp, us51, jp51):
    """The Japanese effects (pistol, shell case, the gun falling) under the English voices."""
    a, b = round(START * RATE), round(END * RATE)
    times = np.arange(a, b) / RATE
    def cut(track, lag):
        return track[a - lag:b - lag]
    effects = cut(jp51, JP_EFFECTS)
    bed51 = effects[:, :2] * FRONT + effects[:, 4:6] * REAR
    speech = gate(times, JP_SPEECH)
    mix = jp[a:b] * (1 - speech) + bed51 * speech
    voice = np.zeros((len(us51), 1))
    voice[:, 0] = without_orb(us51[:, 2])
    mix = mix + cut(voice, US_VOICE) * VOICE_LEVEL * gate(times, US_SPEECH)
    edge = gate(times, ((START, END),))
    out = us.copy()
    out[a:b] = np.clip(np.rint(us[a:b] * (1 - edge) + mix * edge), -32768, 32767)
    return out

def without_orb(voice):
    """Takes the steady hiss of the US energy orb out of the English voice (a spectral gate)."""
    size, hop = 1024, 256
    window = np.hanning(size)
    def spectrum(a, b):
        return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(voice[a:b], size)[::hop] * window)
    a, b = round((START + 1) * RATE), round(ORB_END * RATE)
    noise = np.max([np.sqrt((abs(spectrum(round(t0 * RATE), round(t1 * RATE))) ** 2).mean(axis=0))
                    for t0, t1 in ORB_ONLY], axis=0)
    spec = spectrum(a, b)
    power = abs(spec) ** 2
    power = sum(np.roll(power, k, axis=0) for k in (-1, 0, 1)) / 3
    gain = np.sqrt(np.clip(1 - 3 * noise ** 2 / (power + 1), 0.01, 1))
    clean, weight = np.zeros(b - a), np.zeros(b - a)
    for n, part in enumerate(np.fft.irfft(spec * gain, size)):
        clean[n * hop:n * hop + size] += part * window
        weight[n * hop:n * hop + size] += window ** 2
    out = voice.copy()
    inner = slice(a + size, b - size)
    out[inner] = clean[size:-size] / weight[size:-size]
    return out

def picture_packets(file):
    with av.open(str(file)) as source:
        return [bytes(p) for p in source.demux(video=0) if p.size]

# The video section of the track list (512 x 448) with the bytes after it, before and after. The
# section grows by the 8 bytes of the display size, which come out of the padding behind it.
UNKNOWN_SHAPE = bytes.fromhex("e08c b0820200 ba8201c0 54b28104 55ee8100 ec0100000000000002 0000")
FOUR_BY_THREE = bytes.fromhex("e094 b0820200 ba8201c0 54b08104 54ba8103 54b28103 ec85 0000000000")

def show_four_by_three(file):
    """Writes the picture's shape into the Matroska header. The game's movies fill 4:3, the picture
    stream names another shape, and the writer leaves it unknown: the display size 4 by 3 as a ratio
    takes the place of those bytes, and the checksum of the track list is made again."""
    with open(file, "r+b") as f:
        head = bytearray(f.read(4096))
        tracks = bytes.fromhex("1654ae6b")
        start = head.index(tracks, head.index(tracks) + 4) + 4     # the first one is the index's entry
        length = int.from_bytes(head[start:start + 2], "big") - 0x4000
        crc, body = start + 4, slice(start + 8, start + 2 + length)
        def checksum():
            return zlib.crc32(head[body]).to_bytes(4, "little")
        if head[start + 2:crc] != b"\xbf\x84" or head[crc:crc + 4] != checksum() or head[body].count(UNKNOWN_SHAPE) != 1:
            raise ValueError("Unexpected movie header")
        head[body] = head[body].replace(UNKNOWN_SHAPE, FOUR_BY_THREE)
        head[crc:crc + 4] = checksum()
        f.seek(0)
        f.write(head)

def assemble(jp_movie, audio, dest, frames):
    """Copies the Japanese picture stream and writes `audio` beside it, then checks both."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with av.open(str(jp_movie)) as jp, av.open(str(dest), "w") as out:
        video = jp.streams.video[0]
        vo = out.add_stream("mpeg1video", rate=video.average_rate)
        size = vo.codec_context
        size.width, size.height, size.pix_fmt = video.codec_context.width, video.codec_context.height, "yuv420p"
        ao = out.add_stream("flac", rate=RATE)
        ao.codec_context.layout = "stereo"
        pos = 0
        def sound(until):
            nonlocal pos
            while pos < len(audio) and pos <= until:
                frame = av.AudioFrame.from_ndarray(audio[pos:pos + 4608].reshape(1, -1), format="s16", layout="stereo")
                frame.sample_rate, frame.time_base, frame.pts = RATE, Fraction(1, RATE), pos
                out.mux(ao.encode(frame))
                pos += frame.samples
        for packet in jp.demux(video):
            if packet.size:
                stamp = packet.dts if packet.dts is not None else packet.pts
                if stamp is not None:
                    sound(int(stamp * packet.time_base * RATE))
                packet.stream = vo
                out.mux(packet)
        sound(len(audio))
        out.mux(ao.encode())
    show_four_by_three(dest)
    if picture_packets(dest) != picture_packets(jp_movie):
        raise ValueError("The picture stream changed while it was copied")
    if not np.array_equal(pcm(dest), audio):
        raise ValueError("Audio verification failed")
    with av.open(str(dest)) as check:
        if check.streams.video[0].display_aspect_ratio != Fraction(4, 3):
            raise ValueError("The picture lost its 4:3 shape")
        count = sum(1 for _ in check.decode(video=0))
    if count != frames:
        raise ValueError(f"Expected {frames} pictures, found {count}")
