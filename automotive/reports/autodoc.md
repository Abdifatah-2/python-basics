# AutoDoc • Technical note

A technician needs to find a passage in a manual and verify the source instead of relying on an unsupported answer.

[Source](../projects/autodoc.py) · [Test cases](../tests/test_upgrades.py) · [Setup](../README.md) · [Video at 00:30](https://github.com/Abdifatah-2/python-basics/raw/main/automotive/walkthrough.mp4#t=30)

## Method

Index blank-line-separated passages up to 900 characters per chunk. Use English words and overlapping Chinese character pairs, then rank by cosine similarity of normalized TF-IDF vectors. Return at most five passages, matched terms and original starting lines.

## Reproducible result

Run the dashboard, choose AutoDoc and use Reset demo. The input is synthetic. Run the test suite from the main setup guide for the additional checks.

The service-history question ranked line 7 first. The Chinese query 屏幕亮度 ranked the display section on line 11 first. An absent search term returned zero passages.

## Limitations

Retrieval is lexical. It does not translate between languages or verify technical instructions. Plain text and Markdown only. Check the original manual.
