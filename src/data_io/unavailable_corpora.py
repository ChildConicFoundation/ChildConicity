"""Corpora a normal TalkBank account cannot download.

TalkBank publishes these with a protected link. For Lego that link is
``Lego-protect``, and the zip answers 404. The failure is on TalkBank's
side, so these names stay out of downloads and out of the GUI selection.
"""

UNSELECTABLE_CORPORA = ("Lego",)
