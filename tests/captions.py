"""Shared Caption test data for F3 (long Captions), measured against the font Anton."""

# 150 characters; on 400 × 400 px it fits only wrapped and shrunk.
TEXT_150 = (
    "When the coffee machine breaks on Monday morning and the whole office pretends that "
    "everything is fine while the deadline is still due today for sure!"
)

# One word with 60 characters. At the lower limit of 14 px it is 400+ px wide: on 400 × 400 px
# (line at most 360 px) it does not fit; on 800 × 600 px (line at most 720 px) it fits shrunk.
WORD_60 = "Donaudampfschifffahrtsgesellschaftskapitaenskajuetenschluess"

# Two lines at the initial font size on 1000 × 1000 px, one line would be too wide.
TWO_LINES_AT_START = "One does not simply walk into the office"

assert len(TEXT_150) == 150
assert len(WORD_60) == 60
