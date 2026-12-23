import os

name = os.listdir('/input')[0]
data = open('/input/' + name, 'rb').read().rstrip(b'\r\n')
n = len(data)

# Sample the run density: the fastest method depends on average run
# length, and the hidden shapes range from all-singletons to one run.
sample = data[:16384]
runs = 1 + sum(a != b for a, b in zip(sample, sample[1:]))
avg = len(sample) / runs

if avg < 1.35:
    # Almost every run is a singleton: interleave the default count
    # '1' at C speed, then let two regex passes fix the rare longer
    # runs (>=3 by callback, exactly 2 by backreference).
    import re
    out = bytearray(2 * n)
    out[::2] = data
    out[1::2] = b'1' * n
    out = re.sub(rb'(?P<c>[a-z])1(?:(?P=c)1){2,}',
                 lambda m: m.group(1) + str(len(m.group()) // 2).encode(),
                 bytes(out))
    out = re.sub(rb'(?P<c>[a-z])1(?P=c)1', rb'\g<1>2', out)
elif avg < 2.6:
    # Short runs: a tight byte loop with precomputed count bytes.
    counts = [str(i).encode() for i in range(64)]
    buf = bytearray()
    append, extend = buf.append, buf.extend
    prev, count = data[0], 1
    for x in data[1:]:
        if x == prev:
            count += 1
        else:
            append(prev)
            extend(counts[count] if count < 64 else str(count).encode())
            prev, count = x, 1
    append(prev)
    extend(counts[count] if count < 64 else str(count).encode())
    out = bytes(buf)
else:
    # Long runs: groupby's C iterator beats a per-byte Python loop.
    from itertools import groupby
    out = ''.join(chr(k) + str(len(list(g))) for k, g in groupby(data)).encode()

open('/output/' + name[:-3] + '.out', 'wb').write(out + b'\n')
